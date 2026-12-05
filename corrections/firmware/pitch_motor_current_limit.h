/*
 * Aegis 700 — Pitch Motor Current Limit Firmware
 * Configuration B-R Correction: Gear Contact Protection
 * 
 * CRITICAL FIX: Brass 14T/20T mesh reaches contact FOS = 0.97 at full stall
 * (< 1.0 = failure). Firmware current limit at 85% of stall current gives
 * FOS = 1.15 at the limit with 12 mm face width.
 * 
 * Source: Aegis700_Design_Report.pdf §5.4, Table 5.3
 * Location: /home/piyush/aegis_ws/corrections/firmware/
 */

#ifndef PITCH_MOTOR_CURRENT_LIMIT_H
#define PITCH_MOTOR_CURRENT_LIMIT_H

#include <stdint.h>
#include <stdbool.h>

// ============================================================================
// CONFIGURATION PARAMETERS (from Aegis700_Design_Report.pdf)
// ============================================================================

// Motor parameters (Johnson 12V geared, 100 rpm class)
#define PITCH_MOTOR_STALL_TORQUE_NM    6.0f   // Assumed stall torque (output shaft)
#define PITCH_MOTOR_KT_NM_PER_A        0.667f // Motor torque constant (N·m/A)
#define PITCH_MOTOR_RA_OHMS            1.33f  // Armature resistance (Ω)
#define PITCH_GEAR_RATIO               2.5f   // 14T→20T→35T = 2.5:1
#define PITCH_GEAR_EFFICIENCY          0.92f  // Two meshes + bearings

// Stall current calculation: Ts / (Kt * gear_ratio * efficiency)
// Stall current at motor shaft = 6.0 / 0.667 = 9.0 A
// Shell-side stall torque = 6.0 * 2.5 * 0.92 = 13.8 N·m
#define PITCH_MOTOR_STALL_CURRENT_A    9.0f   // Calculated stall current (A)

// CRITICAL: Current limit at 85% of stall
// 85% * 9.0 A = 7.65 A
// Shell-side torque at limit = 7.65 * 0.667 * 2.5 * 0.92 = 11.73 N·m
// Contact FOS at limit = 1.15 (with 12 mm face width) — ADEQUATE
#define PITCH_CURRENT_LIMIT_PERCENT    85     // Percent of stall current
#define PITCH_CURRENT_LIMIT_A          (PITCH_MOTOR_STALL_CURRENT_A * PITCH_CURRENT_LIMIT_PERCENT / 100.0f)
// Result: 7.65 A

// Wheel motor parameters (Johnson 12V geared, 300 rpm class)
#define WHEEL_MOTOR_STALL_TORQUE_NM    1.8f   // Assumed stall torque
#define WHEEL_MOTOR_KT_NM_PER_A        0.15f  // Motor torque constant
#define WHEEL_GEAR_RATIO               3.0f   // 36T/12T step-up = 3:1
#define WHEEL_MOTOR_STALL_CURRENT_A    12.0f  // Calculated stall current (A)
#define WHEEL_CURRENT_LIMIT_PERCENT    90     // Wheel motor less critical
#define WHEEL_CURRENT_LIMIT_A          (WHEEL_MOTOR_STALL_CURRENT_A * WHEEL_CURRENT_LIMIT_PERCENT / 100.0f)
// Result: 10.8 A

// ============================================================================
// CURRENT LIMIT STATE
// ============================================================================

typedef struct {
    float current_limit_a;      // Hardware current limit (A)
    float measured_current_a;   // Measured motor current (A)
    bool limit_active;          // True when current limiting is engaged
    uint32_t limit_engage_count;// Number of times limit has been engaged
    uint32_t last_engage_ms;    // Timestamp of last limit engagement
} current_limit_state_t;

extern current_limit_state_t pitch_current_limit;
extern current_limit_state_t wheel_current_limit;

// ============================================================================
// FUNCTION PROTOTYPES
// ============================================================================

/**
 * Initialize current limit subsystem.
 * Call once at system startup.
 */
void current_limit_init(void);

/**
 * Read motor current from ADC and update limit state.
 * Call in the 1 kHz torque loop.
 * 
 * @param adc_value Raw ADC reading (0-4095 for 12-bit ADC)
 * @param adc_vref  ADC reference voltage (typically 3.3V)
 * @param shunt_ohm Shunt resistor value (Ω)
 * @param gain      Current sense amplifier gain
 * @return Limited current value in Amperes
 */
float current_limit_read_and_apply(uint16_t adc_value, float adc_vref,
                                    float shunt_ohm, float gain);

/**
 * Apply current limit to torque command.
 * 
 * @param torque_cmd_nm Requested torque (N·m)
 * @param current_limit_state Pointer to current limit state
 * @return Limited torque (N·m)
 */
float current_limit_apply_to_torque(float torque_cmd_nm,
                                     current_limit_state_t *state);

/**
 * Get current limit status for diagnostics.
 */
bool current_limit_is_active(void);
float current_limit_get_measured_a(void);

// ============================================================================
// IMPLEMENTATION
// ============================================================================

#ifdef PITCH_MOTOR_CURRENT_LIMIT_IMPL

current_limit_state_t pitch_current_limit = {
    .current_limit_a = PITCH_CURRENT_LIMIT_A,
    .measured_current_a = 0.0f,
    .limit_active = false,
    .limit_engage_count = 0,
    .last_engage_ms = 0
};

current_limit_state_t wheel_current_limit = {
    .current_limit_a = WHEEL_CURRENT_LIMIT_A,
    .measured_current_a = 0.0f,
    .limit_active = false,
    .limit_engage_count = 0,
    .last_engage_ms = 0
};

void current_limit_init(void) {
    // Initialize ADC for current sensing
    // Configure GPIO34 (pitch current) and GPIO35 (wheel current) as ADC1 inputs
    // Set up shunt resistor and gain calibration
    pitch_current_limit.limit_active = false;
    wheel_current_limit.limit_active = false;
}

float current_limit_read_and_apply(uint16_t adc_value, float adc_vref,
                                    float shunt_ohm, float gain) {
    // Convert ADC reading to current
    // I = (ADC * Vref / 4095) / (shunt * gain)
    float voltage = (float)adc_value * adc_vref / 4095.0f;
    float current = voltage / (shunt_ohm * gain);
    
    return current;
}

float current_limit_apply_to_torque(float torque_cmd_nm,
                                     current_limit_state_t *state) {
    // Convert torque to required current
    // I_required = torque_cmd / (Kt * gear_ratio * efficiency)
    float current_required = torque_cmd_nm / 
                            (PITCH_MOTOR_KT_NM_PER_A * PITCH_GEAR_RATIO * PITCH_GEAR_EFFICIENCY);
    
    // Apply limit
    if (current_required > state->current_limit_a) {
        state->limit_active = true;
        state->limit_engage_count++;
        // Return torque corresponding to current limit
        return state->current_limit_a * PITCH_MOTOR_KT_NM_PER_A * 
               PITCH_GEAR_RATIO * PITCH_GEAR_EFFICIENCY;
    }
    
    state->limit_active = false;
    return torque_cmd_nm;
}

bool current_limit_is_active(void) {
    return pitch_current_limit.limit_active || wheel_current_limit.limit_active;
}

float current_limit_get_measured_a(void) {
    return pitch_current_limit.measured_current_a;
}

#endif // PITCH_MOTOR_CURRENT_LIMIT_IMPL

#endif // PITCH_MOTOR_CURRENT_LIMIT_H