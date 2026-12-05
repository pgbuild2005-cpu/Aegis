/*
 * Aegis 700 — Pitch Motor Current Limit Firmware Implementation
 * Configuration B-R Correction: Gear Contact Protection
 * 
 * Integrates current limiting into the 1 kHz torque loop.
 * 
 * Source: Aegis700_Design_Report.pdf §5.4, §7.2
 * Location: /home/piyush/aegis_ws/corrections/firmware/
 */

#include "pitch_motor_current_limit.h"
#include <math.h>

// ============================================================================
// TORQUE LOOP INTEGRATION (called at 1 kHz from ESP32)
// ============================================================================

/**
 * Compute pitch torque with current limiting applied.
 * 
 * This replaces the raw torque computation in the control loop.
 * The current limit ensures the brass 14T/20T mesh never exceeds
 * FOS = 1.15 at the 85% stall current limit.
 * 
 * @param torque_cmd_nm Raw torque command from PD controller (N·m)
 * @return Limited torque command (N·m)
 */
float compute_pitch_torque_with_limit(float torque_cmd_nm) {
    // Read current from ADC (GPIO34)
    // ADC config: 12-bit, 3.3V ref, shunt = 0.01Ω, gain = 100
    const uint16_t adc_raw = adc_read_channel(PITCH_CURRENT_ADC_CHANNEL);
    const float adc_vref = 3.3f;
    const float shunt_ohm = 0.01f;
    const float gain = 100.0f;
    
    float measured_a = current_limit_read_and_apply(adc_raw, adc_vref, 
                                                     shunt_ohm, gain);
    pitch_current_limit.measured_current_a = measured_a;
    
    // Apply current limit to torque command
    float limited_torque = current_limit_apply_to_torque(torque_cmd_nm,
                                                          &pitch_current_limit);
    
    // Log limit events for diagnostics
    if (pitch_current_limit.limit_active && 
        (get_system_ms() - pitch_current_limit.last_engage_ms > 1000)) {
        pitch_current_limit.last_engage_ms = get_system_ms();
        log_diagnostic("PITCH_CURRENT_LIMIT_ACTIVE", 
                       (uint32_t)(measured_a * 1000), // mA
                       (uint32_t)(limited_torque * 1000)); // mN·m
    }
    
    return limited_torque;
}

/**
 * Compute wheel torque with current limiting applied.
 * 
 * @param torque_cmd_nm Raw torque command from yaw controller (N·m)
 * @return Limited torque command (N·m)
 */
float compute_wheel_torque_with_limit(float torque_cmd_nm) {
    const uint16_t adc_raw = adc_read_channel(WHEEL_CURRENT_ADC_CHANNEL);
    const float adc_vref = 3.3f;
    const float shunt_ohm = 0.01f;
    const float gain = 100.0f;
    
    float measured_a = current_limit_read_and_apply(adc_raw, adc_vref, 
                                                     shunt_ohm, gain);
    wheel_current_limit.measured_current_a = measured_a;
    
    // Wheel motor uses different KT/ratio but same limiting approach
    float current_required = torque_cmd_nm / 
                            (0.15f * WHEEL_GEAR_RATIO * 0.90f); // wheel Kt=0.15, ratio=3, eta=0.9
    
    if (current_required > wheel_current_limit.current_limit_a) {
        wheel_current_limit.limit_active = true;
        wheel_current_limit.limit_engage_count++;
        return wheel_current_limit.current_limit_a * 
               0.15f * WHEEL_GEAR_RATIO * 0.90f;
    }
    
    wheel_current_limit.limit_active = false;
    return torque_cmd_nm;
}

// ============================================================================
// MAIN CONTROL LOOP INTEGRATION EXAMPLE
// ============================================================================

/*
 * Example integration into the existing 1 kHz torque loop:
 * 
 *   void torque_loop_1kHz(void) {
 *       // Read sensors
 *       float angle_error = compute_angle_error();
 *       float speed_error = compute_speed_error();
 *       
 *       // Compute raw torque command (PD + gravity feedforward)
 *       float torque_cmd = Kp * angle_error + Kd * angular_vel + 
 *                          M_PEND * G * Li * sin(angle_ref);
 *       
 *       // APPLY CURRENT LIMIT (CORRECTION)
 *       torque_cmd = compute_pitch_torque_with_limit(torque_cmd);
 *       
 *       // Apply torque rate limit (existing: 0.5 N·m per ms)
 *       torque_cmd = apply_rate_limit(torque_cmd, prev_torque, 0.5f);
 *       
 *       // Send to H-bridge
 *       set_motor_torque(torque_cmd);
 *       
 *       prev_torque = torque_cmd;
 *   }
 */
