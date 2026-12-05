/*
 * Aegis 700 (Configuration B-R / B-R2) — ESP32 Real-Time Control Firmware (1 kHz)
 * Hardware targets: PCB-C_Controller + PCB-B_MotorDriver (via 74HCT245)
 *
 * Verified Pinout (matches /home/piyush/aegis_ws/build_documentation/kicad_rebuild_verified.py):
 *   - PITCH_PWM    : GPIO 16  (moved off strapping GPIO5)
 *   - PITCH_DIR    : GPIO 18
 *   - WHEEL_PWM    : GPIO 19
 *   - WHEEL_DIR    : GPIO 23
 *   - DRV_EN       : GPIO 33  (10k pull-down on PCB-B keeps BTS7960 disabled at reset)
 *   - PITCH_IS_ADC : GPIO 34  (1k sense + BAT54S clamp, ~0.12 V/A -> ~27.5 A FS)
 *   - WHEEL_IS_ADC : GPIO 35  (1k sense + BAT54S clamp)
 *   - VBAT_ADC     : GPIO 32  (100k/10k divider = 1/11)
 *   - ESTOP_RC     : GPIO 27  (LOW or heartbeat missing -> cut DRV_EN immediately)
 *   - I2C IMU      : GPIO 21 (SDA), GPIO 22 (SCL) -> MPU6050 (0x68)
 *   - UART to RPi  : Serial (GPIO 1 TXD0, GPIO 3 RXD0 @ 115200 bps via 100R)
 *   - ENC_PITCH    : GPIO 25 (A), GPIO 26 (B) via ESP32 Hardware PCNT_UNIT_0
 *   - ENC_WHEEL    : GPIO 13 (A), GPIO 14 (B) via ESP32 Hardware PCNT_UNIT_1
 */

#include <Arduino.h>
#include <Wire.h>
#include <driver/pcnt.h>
#include <math.h>

// ---------------- Pin Definitions (PCB-C Rev2 Verified) ----------------
static constexpr int PIN_PITCH_PWM    = 16;
static constexpr int PIN_PITCH_DIR    = 18;
static constexpr int PIN_WHEEL_PWM    = 19;
static constexpr int PIN_WHEEL_DIR    = 23;
static constexpr int PIN_DRV_EN       = 33;
static constexpr int PIN_PITCH_IS_ADC = 34;
static constexpr int PIN_WHEEL_IS_ADC = 35;
static constexpr int PIN_VBAT_ADC     = 32;
static constexpr int PIN_ESTOP_RC     = 27;
static constexpr int PIN_I2C_SDA      = 21;
static constexpr int PIN_I2C_SCL      = 22;
static constexpr int PIN_ENC_PITCH_A  = 25;
static constexpr int PIN_ENC_PITCH_B  = 26;
static constexpr int PIN_ENC_WHEEL_A  = 13;
static constexpr int PIN_ENC_WHEEL_B  = 14;

// ---------------- Mechanical & Control Constants ----------------
static constexpr float LOOP_DT_S           = 0.001f;     // 1 kHz deterministic loop
static constexpr int   ENC_CPR             = 1440;       // 360 PPR * 4x quadrature
static constexpr float PITCH_GEAR_RATIO    = 4.2f;       // 4.2:1 upgraded steel gearset (2.5f if baseline brass)
static constexpr float WHEEL_STEPUP_RATIO  = 3.0f;       // 3:1 (36T:12T or GT2 60T:20T)
static constexpr float R_SPHERE_M          = 0.3525f;    // 705 mm OD (6.5mm gyroid shell)
static constexpr float M_INTERNAL_KG       = 15.70f;     // Config B-R2 internal mass
static constexpr float L_CG_INTERNAL_M     = 0.114f;     // m_i * L_i = 1.790 kg*m
static constexpr float PHI_MAX_RAD         = 80.0f * (float)M_PI / 180.0f; // +-80 deg stop

// Pitch PID / PD Gains (Machining Summary §10)
static constexpr float KP_PITCH            = 120.0f;     // N*m / rad
static constexpr float KD_PITCH            = 25.0f;      // N*m*s / rad
static constexpr float KV_SPEED            = 0.9f;       // rad*s / m
static constexpr float KI_SPEED            = 0.3f;       // rad / m
static constexpr float TAU_RATE_LIMIT_NM_S = 500.0f;     // 0.5 N*m per ms -> 500 Nm/s
static constexpr float CURRENT_CLAMP_A     = 22.0f;      // 100% safe for steel gears; set 15.0f (85%) if brass!

// Reaction Wheel Yaw Loop
static constexpr float KR_YAW              = 5.0f;       // s^-1
static constexpr float MS_DESAT_NM         = 0.12f;      // < 0.16 Nm breakaway threshold

// Hardware PWM Channels
static constexpr int PWM_CH_PITCH = 0;
static constexpr int PWM_CH_WHEEL = 1;
static constexpr int PWM_FREQ_HZ  = 20000;
static constexpr int PWM_RES_BITS = 10;                  // 0..1023

// ---------------- Binary Pi -> ESP32 Protocol (20 Hz) ----------------
// Frame: [0xAA][0x55][v_ref_cms: int16][yaw_rate_mrads: int16][slope_mdeg: int16][flags: uint8][crc8: uint8]
struct __attribute__((packed)) PiCmdPacket {
    uint8_t  sync0;
    uint8_t  sync1;
    int16_t  v_ref_cms;      // target forward speed (cm/s)
    int16_t  yaw_rate_mrads; // target yaw rate (mrad/s)
    int16_t  slope_mdeg;     // estimated track slope (mdeg)
    uint8_t  flags;          // bit0: arm motors
    uint8_t  crc8;
};

struct __attribute__((packed)) EspTelemPacket {
    uint8_t  sync0;
    uint8_t  sync1;
    int16_t  pitch_mdeg;
    int16_t  speed_cms;
    int16_t  wheel_rpm;
    uint16_t vbat_mv;
    uint8_t  fault_flags;
    uint8_t  crc8;
};

static inline uint8_t calc_crc8(const uint8_t *data, size_t len) {
    uint8_t crc = 0x00;
    for (size_t i = 0; i < len; ++i) {
        crc ^= data[i];
        for (int b = 0; b < 8; ++b)
            crc = (crc & 0x80) ? (uint8_t)((crc << 1) ^ 0x07) : (uint8_t)(crc << 1);
    }
    return crc;
}

// ---------------- Hardware PCNT Quadrature Setup ----------------
static void setup_pcnt_quad(pcnt_unit_t unit, int pin_a, int pin_b) {
    pcnt_config_t cfg_a = {};
    cfg_a.pulse_gpio_num = pin_a;
    cfg_a.ctrl_gpio_num  = pin_b;
    cfg_a.channel        = PCNT_CHANNEL_0;
    cfg_a.unit           = unit;
    cfg_a.pos_mode       = PCNT_COUNT_INC;
    cfg_a.neg_mode       = PCNT_COUNT_DEC;
    cfg_a.lctrl_mode     = PCNT_MODE_REVERSE;
    cfg_a.hctrl_mode     = PCNT_MODE_KEEP;
    cfg_a.counter_h_lim  = 30000;
    cfg_a.counter_l_lim  = -30000;
    pcnt_unit_config(&cfg_a);

    pcnt_config_t cfg_b = cfg_a;
    cfg_b.pulse_gpio_num = pin_b;
    cfg_b.ctrl_gpio_num  = pin_a;
    cfg_b.channel        = PCNT_CHANNEL_1;
    cfg_b.pos_mode       = PCNT_COUNT_DEC;
    cfg_b.neg_mode       = PCNT_COUNT_INC;
    pcnt_unit_config(&cfg_b);

    pcnt_set_filter_value(unit, 100); // ~1.25 us glitch filter
    pcnt_filter_enable(unit);
    pcnt_counter_pause(unit);
    pcnt_counter_clear(unit);
    pcnt_counter_resume(unit);
}

static int16_t read_and_clear_pcnt(pcnt_unit_t unit) {
    int16_t cnt = 0;
    pcnt_get_counter_value(unit, &cnt);
    pcnt_counter_clear(unit);
    return cnt;
}

// ---------------- Minimal MPU6050 Complementary Filter ----------------
static float g_pitch_rad = 0.0f;
static float g_pitch_rate = 0.0f;
static float g_yaw_rate = 0.0f;
static float g_gyro_y_bias = 0.0f;
static float g_gyro_z_bias = 0.0f;

static bool mpu_init_and_cal() {
    Wire.begin(PIN_I2C_SDA, PIN_I2C_SCL, 400000);
    Wire.beginTransmission(0x68);
    Wire.write(0x6B); Wire.write(0x00); // wake MPU6050
    if (Wire.endTransmission() != 0) return false;

    Wire.beginTransmission(0x68);
    Wire.write(0x1A); Wire.write(0x03); // ~44 Hz DLPF against motor vibration
    Wire.endTransmission();

    Wire.beginTransmission(0x68);
    Wire.write(0x1B); Wire.write(0x08); // +/- 500 deg/s gyro
    Wire.endTransmission();

    double sum_y = 0.0, sum_z = 0.0;
    for (int i = 0; i < 400; ++i) {
        Wire.beginTransmission(0x68);
        Wire.write(0x45); // GYRO_YOUT_H
        Wire.endTransmission(false);
        Wire.requestFrom((uint8_t)0x68, (uint8_t)4);
        if (Wire.available() == 4) {
            int16_t gy = (Wire.read() << 8) | Wire.read();
            int16_t gz = (Wire.read() << 8) | Wire.read();
            sum_y += gy;
            sum_z += gz;
        }
        delay(2);
    }
    g_gyro_y_bias = (float)(sum_y / 400.0);
    g_gyro_z_bias = (float)(sum_z / 400.0);
    return true;
}

static void mpu_update_1khz() {
    Wire.beginTransmission(0x68);
    Wire.write(0x3B);
    if (Wire.endTransmission(false) != 0) return;
    if (Wire.requestFrom((uint8_t)0x68, (uint8_t)14) != 14) return;

    int16_t ax = (Wire.read() << 8) | Wire.read();
    int16_t ay = (Wire.read() << 8) | Wire.read();
    int16_t az = (Wire.read() << 8) | Wire.read();
    (void)((Wire.read() << 8) | Wire.read()); // temp
    int16_t gx = (Wire.read() << 8) | Wire.read();
    int16_t gy = (Wire.read() << 8) | Wire.read();
    int16_t gz = (Wire.read() << 8) | Wire.read();
    (void)ay; (void)gx;

    const float deg_to_rad = (float)M_PI / 180.0f;
    g_pitch_rate = (((float)gy - g_gyro_y_bias) / 65.5f) * deg_to_rad;
    g_yaw_rate   = (((float)gz - g_gyro_z_bias) / 65.5f) * deg_to_rad;
    float accel_pitch = atan2f((float)ax, (float)az);
    g_pitch_rad = 0.985f * (g_pitch_rad + g_pitch_rate * LOOP_DT_S) + 0.015f * accel_pitch;
}

// ---------------- BTS7960 Drive Helper ----------------
static void drive_bts7960(int pwm_ch, int dir_pin, float norm_cmd) {
    float clamped = fmaxf(-1.0f, fminf(1.0f, norm_cmd));
    digitalWrite(dir_pin, (clamped >= 0.0f) ? HIGH : LOW);
    uint32_t duty = (uint32_t)(fabsf(clamped) * ((1 << PWM_RES_BITS) - 1));
    ledcWrite(pwm_ch, duty);
}

// ---------------- Control State ----------------
static float g_v_ref = 0.0f;
static float g_yaw_rate_ref = 0.0f;
static float g_slope_rad = 0.0f;
static bool  g_armed = false;
static uint32_t g_last_pi_ms = 0;

static float g_speed_integral = 0.0f;
static float g_prev_tau_cmd = 0.0f;
static float g_vel_mps_filt = 0.0f;
static float g_wheel_rpm_filt = 0.0f;
static uint8_t g_rx_buf[sizeof(PiCmdPacket)];
static size_t  g_rx_idx = 0;

static void poll_pi_uart() {
    while (Serial.available()) {
        uint8_t b = (uint8_t)Serial.read();
        if (g_rx_idx == 0 && b != 0xAA) continue;
        if (g_rx_idx == 1 && b != 0x55) { g_rx_idx = (b == 0xAA) ? 1 : 0; continue; }
        g_rx_buf[g_rx_idx++] = b;
        if (g_rx_idx == sizeof(PiCmdPacket)) {
            g_rx_idx = 0;
            const PiCmdPacket *pkt = reinterpret_cast<const PiCmdPacket *>(g_rx_buf);
            if (calc_crc8(g_rx_buf, sizeof(PiCmdPacket) - 1) == pkt->crc8) {
                g_v_ref        = pkt->v_ref_cms / 100.0f;
                g_yaw_rate_ref = pkt->yaw_rate_mrads / 1000.0f;
                g_slope_rad    = (pkt->slope_mdeg / 1000.0f) * (float)M_PI / 180.0f;
                g_armed        = (pkt->flags & 0x01) != 0;
                g_last_pi_ms   = millis();
            }
        }
    }
}

void setup() {
    pinMode(PIN_DRV_EN, OUTPUT);
    digitalWrite(PIN_DRV_EN, LOW);

    pinMode(PIN_PITCH_DIR, OUTPUT);
    pinMode(PIN_WHEEL_DIR, OUTPUT);
    pinMode(PIN_ESTOP_RC, INPUT); // External 10k pull-up + 100nF on PCB-C

    ledcSetup(PWM_CH_PITCH, PWM_FREQ_HZ, PWM_RES_BITS);
    ledcAttachPin(PIN_PITCH_PWM, PWM_CH_PITCH);
    ledcSetup(PWM_CH_WHEEL, PWM_FREQ_HZ, PWM_RES_BITS);
    ledcAttachPin(PIN_WHEEL_PWM, PWM_CH_WHEEL);
    drive_bts7960(PWM_CH_PITCH, PIN_PITCH_DIR, 0.0f);
    drive_bts7960(PWM_CH_WHEEL, PIN_WHEEL_DIR, 0.0f);

    analogReadResolution(12);
    Serial.begin(115200);

    setup_pcnt_quad(PCNT_UNIT_0, PIN_ENC_PITCH_A, PIN_ENC_PITCH_B);
    setup_pcnt_quad(PCNT_UNIT_1, PIN_ENC_WHEEL_A, PIN_ENC_WHEEL_B);
    mpu_init_and_cal();
}

void loop() {
    static uint32_t next_tick_us = micros();
    static uint32_t telem_div = 0;

    poll_pi_uart();

    uint32_t now_us = micros();
    if ((int32_t)(now_us - next_tick_us) < 1000) return;
    next_tick_us += 1000;

    // 1. Hardware safety & E-stop gate (Rule 9)
    bool estop_ok = (digitalRead(PIN_ESTOP_RC) == HIGH);
    bool pi_fresh = (millis() - g_last_pi_ms) < 250; // 250 ms link timeout
    if (!estop_ok || !g_armed || !pi_fresh) {
        digitalWrite(PIN_DRV_EN, LOW);
        drive_bts7960(PWM_CH_PITCH, PIN_PITCH_DIR, 0.0f);
        drive_bts7960(PWM_CH_WHEEL, PIN_WHEEL_DIR, 0.0f);
        g_speed_integral = 0.0f;
        g_prev_tau_cmd = 0.0f;
    } else {
        digitalWrite(PIN_DRV_EN, HIGH);
    }

    // 2. Read sensors (1 kHz)
    mpu_update_1khz();
    int16_t dp_cnt = read_and_clear_pcnt(PCNT_UNIT_0);
    int16_t dw_cnt = read_and_clear_pcnt(PCNT_UNIT_1);

    // Motor shaft angular rates (rad/s) -> Linear shell velocity & drum RPM
    float omega_pitch_motor = ((float)dp_cnt / ENC_CPR) * 2.0f * (float)M_PI / LOOP_DT_S;
    float v_shell_mps = (omega_pitch_motor / PITCH_GEAR_RATIO) * R_SPHERE_M;
    g_vel_mps_filt = 0.90f * g_vel_mps_filt + 0.10f * v_shell_mps;

    float rpm_wheel_motor = ((float)dw_cnt / ENC_CPR) * 60.0f / LOOP_DT_S;
    float rpm_drum = rpm_wheel_motor * WHEEL_STEPUP_RATIO;
    g_wheel_rpm_filt = 0.92f * g_wheel_rpm_filt + 0.08f * rpm_drum;

    // 3. Current sense scaling: 1 kOhm resistor, ~1/8500 mirror -> ~0.118 V/A
    float v_pis = (analogRead(PIN_PITCH_IS_ADC) / 4095.0f) * 3.3f;
    float i_pitch_a = v_pis / 0.118f;

    if (estop_ok && g_armed && pi_fresh) {
        // 4. Outer PI speed controller -> target pendulum tilt
        float v_err = g_v_ref - g_vel_mps_filt;
        g_speed_integral = fmaxf(-0.35f, fminf(0.35f, g_speed_integral + v_err * LOOP_DT_S));
        float phi_ff = (g_slope_rad > 0.01f) ? (1.5f * g_slope_rad) : 0.05f;
        float phi_ref = KV_SPEED * v_err + KI_SPEED * g_speed_integral + phi_ff;
        phi_ref = fmaxf(-PHI_MAX_RAD, fminf(PHI_MAX_RAD, phi_ref));

        // 5. Inner PD + Gravity Comp + 0.5 Nm/ms slew limit
        float tau_grav = M_INTERNAL_KG * 9.80665f * L_CG_INTERNAL_M * sinf(g_pitch_rad);
        float tau_cmd  = tau_grav + KP_PITCH * (phi_ref - g_pitch_rad) - KD_PITCH * g_pitch_rate;
        float max_step = TAU_RATE_LIMIT_NM_S * LOOP_DT_S;
        tau_cmd = fmaxf(g_prev_tau_cmd - max_step, fminf(g_prev_tau_cmd + max_step, tau_cmd));
        if (fabsf(g_pitch_rad) > PHI_MAX_RAD && (g_pitch_rad * tau_cmd > 0.0f)) tau_cmd = 0.0f;
        g_prev_tau_cmd = tau_cmd;

        // Current clamp (85% for brass, 100% for steel gears)
        float i_scale = (i_pitch_a > CURRENT_CLAMP_A) ? fmaxf(0.25f, 1.0f - 0.15f * (i_pitch_a - CURRENT_CLAMP_A)) : 1.0f;
        float pitch_norm = (tau_cmd / 23.2f) * i_scale; // Normalize to Config B-R2 max shell torque
        drive_bts7960(PWM_CH_PITCH, PIN_PITCH_DIR, pitch_norm);

        // 6. Reaction Wheel Yaw Stabilization + Slow Desaturation (< 0.16 Nm breakaway)
        float yaw_err = g_yaw_rate_ref - g_yaw_rate;
        float desat   = -0.0005f * g_wheel_rpm_filt; // Bleeds spin slowly below Ms = 0.16 Nm
        float wheel_norm = fmaxf(-1.0f, fminf(1.0f, (KR_YAW * yaw_err) / 15.0f + fmaxf(-MS_DESAT_NM, fminf(MS_DESAT_NM, desat))));
        drive_bts7960(PWM_CH_WHEEL, PIN_WHEEL_DIR, wheel_norm);
    }

    // 7. Send telemetry back to Pi at 20 Hz (every 50 ticks)
    if (++telem_div >= 50) {
        telem_div = 0;
        float vbat = ((analogRead(PIN_VBAT_ADC) / 4095.0f) * 3.3f) * 11.0f;
        EspTelemPacket tp;
        tp.sync0       = 0x55;
        tp.sync1       = 0xAA;
        tp.pitch_mdeg  = (int16_t)(g_pitch_rad * 180.0f / (float)M_PI * 1000.0f);
        tp.speed_cms   = (int16_t)(g_vel_mps_filt * 100.0f);
        tp.wheel_rpm   = (int16_t)g_wheel_rpm_filt;
        tp.vbat_mv     = (uint16_t)(vbat * 1000.0f);
        tp.fault_flags = (estop_ok ? 0 : 1) | (g_armed ? 2 : 0) | ((i_pitch_a > CURRENT_CLAMP_A) ? 4 : 0);
        tp.crc8        = calc_crc8(reinterpret_cast<const uint8_t *>(&tp), sizeof(tp) - 1);
        Serial.write(reinterpret_cast<const uint8_t *>(&tp), sizeof(tp));
    }
}
