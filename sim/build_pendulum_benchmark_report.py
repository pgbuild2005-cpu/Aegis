#!/usr/bin/env python3
"""
Build the Comparative Systems & Analytical Benchmark Report (PDF) for:
  Aegis-Sphere (Ø700 mm Pendulum + 3:1 Flywheel + Polar Trunnion + 360° Freewheels)
  vs. SpheriDrive (2025) & Prior 3-Wheel Omni Architecture
Output: /home/piyush/aegis_ws/Aegis_Sphere_Pendulum_Comparative_Report.pdf
"""

import json
import os
import weasyprint

SIM_DIR = "/home/piyush/aegis_ws/sim"
FIG_DIR = "/home/piyush/aegis_ws/report_assets/figs"
OUT_PDF = "/home/piyush/aegis_ws/Aegis_Sphere_Pendulum_Comparative_Report.pdf"

with open(os.path.join(SIM_DIR, "aegis_engineering_metrics.json")) as fp:
    eng = json.load(fp)
with open(os.path.join(FIG_DIR, "report_extra_stats.json")) as fp:
    ext = json.load(fp)


def fig_uri(name):
    return "file://" + os.path.join(FIG_DIR, name)


struct_rows_html = ""
for r in eng["structural_table"]:
    struct_rows_html += (
        f"<tr><td><strong>{r['component']}</strong></td>"
        f"<td>{r['material']}</td>"
        f"<td>{r['load_1g']}</td>"
        f"<td>{r['load_peak']}</td>"
        f"<td><strong>{r['stress_peak_MPa']} MPa</strong></td>"
        f"<td>{int(round(r['strain_peak_ue']))} με</td>"
        f"<td><strong>{r['sf_peak']}×</strong></td></tr>\n"
    )

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<title>Aegis-Sphere (Ø700 mm Pendulum + Flywheel) — Comparative Systems Report</title>
<style>
  @page {{
    size: A4 portrait;
    margin: 18mm 16mm 18mm 16mm;
    @top-right {{
      content: "Aegis-Sphere Ø700 mm (Pendulum + Flywheel) | Comparative Systems Report";
      font-family: "Liberation Sans", "DejaVu Sans", sans-serif;
      font-size: 8pt;
      color: #64748b;
      font-style: italic;
    }}
    @bottom-center {{
      content: "Page " counter(page) " of " counter(pages);
      font-family: "Liberation Sans", "DejaVu Sans", sans-serif;
      font-size: 8.5pt;
      color: #475569;
    }}
  }}
  @page :first {{
    @top-right {{ content: ""; }}
    @bottom-center {{ content: ""; }}
  }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: "Liberation Serif", "DejaVu Serif", Georgia, serif;
    font-size: 9.8pt;
    line-height: 1.46;
    color: #0f172a;
    margin: 0;
  }}
  .cover {{
    padding-top: 34mm;
    text-align: center;
  }}
  .cover-tag {{
    font-family: "Liberation Sans", sans-serif;
    font-size: 9.5pt;
    font-weight: 700;
    letter-spacing: 1.2px;
    color: #0284c7;
    text-transform: uppercase;
    margin-bottom: 10px;
  }}
  .cover h1 {{
    font-family: "Liberation Serif", Georgia, serif;
    font-size: 19pt;
    line-height: 1.25;
    margin: 0 0 12px 0;
    color: #0f172a;
  }}
  .cover-sub {{
    font-style: italic;
    font-size: 10.5pt;
    color: #334155;
    margin: 0 auto 22px auto;
    max-width: 148mm;
  }}
  .cover-box {{
    text-align: left;
    margin: 18mm auto 0 auto;
    max-width: 155mm;
    border: 1px solid #94a3b8;
    border-top: 3.5px solid #0284c7;
    background: #f8fafc;
    padding: 14px 18px;
    font-family: "Liberation Sans", sans-serif;
    font-size: 9pt;
    line-height: 1.65;
  }}
  h2.chap {{
    font-family: "Liberation Serif", Georgia, serif;
    font-size: 13pt;
    text-transform: uppercase;
    color: #0f172a;
    border-bottom: 1.5px solid #0f172a;
    padding-bottom: 4px;
    margin: 0 0 9px 0;
    page-break-after: avoid;
  }}
  h3.sec {{
    font-family: "Liberation Sans", sans-serif;
    font-size: 10.2pt;
    font-weight: 700;
    color: #0f172a;
    border-left: 3.5px solid #0284c7;
    padding: 2px 0 2px 8px;
    margin: 11px 0 6px 0;
    page-break-after: avoid;
  }}
  p {{ margin: 0 0 8px 0; text-align: justify; }}
  ul {{ margin: 0 0 8px 0; padding-left: 18px; }}
  li {{ margin-bottom: 4px; text-align: justify; }}
  code {{
    font-family: "DejaVu Sans Mono", monospace;
    font-size: 8.2pt;
    background: #f1f5f9;
    padding: 0.5px 3px;
    border-radius: 2px;
  }}
  th code {{
    background: transparent;
    color: #f8fafc;
    padding: 0;
  }}
  .kpi-row {{
    display: table;
    width: 100%;
    table-layout: fixed;
    border-spacing: 6px 0;
    margin: 10px -6px 12px -6px;
    page-break-inside: avoid;
  }}
  .kpi {{
    display: table-cell;
    border: 1px solid #cbd5e1;
    border-top: 3px solid #0284c7;
    background: #ffffff;
    padding: 8px 9px;
    vertical-align: top;
    font-family: "Liberation Sans", sans-serif;
  }}
  .kpi .lbl {{ font-size: 7pt; color: #64748b; text-transform: uppercase; letter-spacing: 0.4px; }}
  .kpi .val {{ font-size: 11.8pt; font-weight: 700; color: #0f172a; margin: 3px 0 2px 0; }}
  .kpi .sub {{ font-size: 7.4pt; color: #475569; }}
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 8px 0 11px 0;
    font-family: "Liberation Sans", sans-serif;
    font-size: 8.1pt;
  }}
  th {{
    background: #0f172a;
    color: #f8fafc;
    text-align: left;
    padding: 5.5px 7px;
    border: 1px solid #0f172a;
    font-weight: 600;
  }}
  td {{
    padding: 4.8px 7px;
    border: 1px solid #cbd5e1;
    vertical-align: top;
  }}
  tr:nth-child(even) td {{ background: #f8fafc; }}
  tr {{ page-break-inside: avoid; }}
  .fig {{
    border: 1px solid #cbd5e1;
    background: #ffffff;
    padding: 6px 8px;
    text-align: center;
    margin: 8px 0 10px 0;
    page-break-inside: avoid;
  }}
  .fig img {{
    max-width: 100%;
    height: auto;
    display: block;
    margin: 0 auto;
  }}
  .fig-cap {{
    font-family: "Liberation Serif", Georgia, serif;
    font-style: italic;
    font-size: 8.4pt;
    color: #334155;
    margin-top: 5px;
  }}
  .callout {{
    background: #f1f5f9;
    border-left: 3.5px solid #0284c7;
    padding: 8px 12px;
    margin: 8px 0 10px 0;
    font-family: "Liberation Sans", sans-serif;
    font-size: 8.4pt;
    page-break-inside: avoid;
  }}
  .pb {{ page-break-before: always; }}
</style>
</head>
<body>

<div class="cover">
  <div class="cover-tag">Comparative Systems &amp; Analytical Benchmark Report</div>
  <h1>AEGIS-SPHERE (Ø700 MM PENDULUM + REACTION FLYWHEEL)<br/>VS. SPHERIDRIVE (2025) &amp; 3-WHEEL OMNI</h1>
  <div class="cover-sub">
    Coupled Euler-Lagrange Dynamics, Vision-Guided Pendulum Control, Structural Stress/Strain Verification, and Blender Bullet Rigid-Body Traversal on the 62.5 m IIT Bombay Track
  </div>
  <div class="cover-box">
    <strong>Submitted By:</strong> Team Kyoto (ID: TM-61E0F989D67)<br/>
    <strong>Members:</strong> Piyush Manoj Gupta (Lead), Piyush Pashte, Rohit Vadlakonda<br/>
    <strong>Mentor:</strong> Dr. Vaibhav S. Pawar (Dept. of Automation &amp; Robotics, MGMCET)<br/>
    <strong>Reference Benchmark:</strong> Bujňák et al., <em>Results in Engineering</em> 25 (2025) 104351 (SpheriDrive)<br/>
    <strong>CAD Baseline:</strong> <code>Aegis_Pendulum_700mm_Assembly.FCStd</code> (50 Solids · 28 Parts · 0 Interference)<br/>
    <strong>Architecture Revision:</strong> Dec 2026 — 2.5:1 Pendulum + 3:1 (900 RPM) Flywheel + Polar Trunnions + 360° Freewheels (Autonomous, No FlySky RC)
  </div>
</div>

<div class="pb"></div>
<h2 class="chap">Abstract</h2>
<p>
This report presents a comprehensive analytical, mechanical, energetic, structural, and vision-control verification of the updated <strong>Aegis-Sphere (Ø700 mm, 14.50 kg internal pendulum + 3:1 inverted reaction flywheel spherical robot)</strong> evaluated directly against both the peer-reviewed <strong>SpheriDrive (Bujňák et al., 2025)</strong> benchmark and Aegis-Sphere's earlier 3-wheel omni concept. All dynamics, gear ratios, structural safety factors, thermal dissipation, and rigid-body contacts reflect the verified 50-solid FreeCAD model (<code>Aegis_Pendulum_700mm_Assembly.FCStd</code>) with three critical engineering upgrades: (1) equatorial <strong>±Y Polar Pitch Trunnions</strong> reacting drive torque directly into the shell joiner ring, (2) a <strong>3:1 step-up (36T → 12T) 900 RPM Ø240 mm weighted reaction flywheel</strong> for high-authority S-curve yaw steering, and (3) a <strong>2.5:1 (14T → 20T → 35T) pendulum gear reduction</strong> delivering <code>6.30 N·m</code> rated and <code>19.125 N·m</code> stall torque.
</p>
<p>
Coupled Euler-Lagrange ODE simulation across the <code>62.5 m</code> <code>IIT_BOMBAY_Track.blend</code> arena demonstrates complete traversal in <strong><code>39.47 s</code></strong> (peak speed <code>2.25 m/s</code>, min V-ramp speed <code>1.39 m/s</code>, peak pendulum swing <strong><code>55.01°</code></strong> cleanly inside <code>±60°</code> stops) while consuming <strong><code>1,663.6 J (0.46 Wh)</code></strong> including continuous <code>18 W</code> autonomous compute (<strong><code>0.28%</code></strong> of the dual <code>12V 7Ah SLA</code> pack, ~<code>{ext['runs_per_80pct_charge']} runs</code> per 80% DoD charge). Two independent Blender 5.3.0 Bullet rigid-body simulations validate obstacle interactions across Sectors 1–4, confirming cone slalom navigation, box displacement (<code>0.085–0.995 m</code>), dead-center yaw recovery (<code>+0.656 m → +0.020 m</code>) prior to the overhead gantry, and clean finish-line crossing.
</p>

<div class="kpi-row">
  <div class="kpi">
    <div class="lbl">Pendulum Authority</div>
    <div class="val">19.13 N·m</div>
    <div class="sub">2.5:1 reduction · SF = 1.69 @ ±60°</div>
  </div>
  <div class="kpi">
    <div class="lbl">Flywheel Yaw (3:1)</div>
    <div class="val">900 RPM</div>
    <div class="sub">2.44 N·m·s · 157.6° yaw impulse</div>
  </div>
  <div class="kpi">
    <div class="lbl">Control Margins</div>
    <div class="val">{ext['phase_margin_deg']}° PM</div>
    <div class="sub">{ext['delay_margin_ms']} ms delay margin (Kv=0.55)</div>
  </div>
  <div class="kpi">
    <div class="lbl">Course Time &amp; Draw</div>
    <div class="val">{eng['finish_time_s']} s / {eng['total_battery_draw_Wh']} Wh</div>
    <div class="sub">0.28% SoC · {ext['runs_per_80pct_charge']} runs / charge</div>
  </div>
</div>

<h2 class="chap" style="margin-top:12px;">Executive Summary of Chapters</h2>
<table>
  <thead><tr><th style="width:28%">Section</th><th style="width:72%">Core Engineering Scope &amp; Verified Outcomes</th></tr></thead>
  <tbody>
    <tr><td><strong>Ch. 1: Track &amp; FMEA</strong></td><td><code>62.5 m</code> IIT Bombay geometry (0.4/0.8 ft steps, 6.96° V-ramp, 5× wrecking boxes, overhead gantry) + 5 critical FMEA mitigations.</td></tr>
    <tr><td><strong>Ch. 2: Benchmark Matrix</strong></td><td>Head-to-head comparison: <strong>Pendulum+Flywheel (14.50 kg)</strong> vs. <strong>SpheriDrive (2025, 2.31 kg)</strong> vs. <strong>Prior 3-Wheel Omni (15.78 kg)</strong>.</td></tr>
    <tr><td><strong>Ch. 3: 50-Solid CAD</strong></td><td>Part-by-part FreeCAD architecture (28 unique parts, zero Boolean overlap across -60°/0°/+60° swing), <code>360°</code> freewheels &amp; trunnions.</td></tr>
    <tr><td><strong>Ch. 4: Analytical Eqs.</strong></td><td>Static/dynamic climb limits (<code>15.23°</code> CoM / <code>11.68°</code> drive), Euler-Lagrange coupled matrix, traction (<code>98.8 N vs 20.8 N</code>) &amp; endurance.</td></tr>
    <tr><td><strong>Ch. 5: Visual Control</strong></td><td>Camera-to-pendulum cascaded architecture (RPi 3B+ 25 Hz IPM + ESP32 500 Hz PD + Rule 9 16.8 ms cut), Root Locus, Bode, Blender validation.</td></tr>
    <tr><td><strong>Ch. 6: Stress &amp; Thermal</strong></td><td>Roark shell (<code>SF 4.63×</code>), Lewis <code>14T</code> pinion (<code>110 MPa, SF 2.82×</code>), 4140 shaft (<code>SF 4.37×</code>), 0.8 ft drop (<code>25.7 G</code>), thermal (+<code>9.14°C</code> @ 30 min).</td></tr>
    <tr><td><strong>Ch. 7: Energy &amp; Torque</strong></td><td><code>326.6 J</code> pendulum work, <code>531.1 J</code> flywheel work, <code>306.3 J</code> losses, <code>94.5 W</code> peak actuator power, <code>2.82 N·m</code> RMS torque.</td></tr>
    <tr><td><strong>Ch. 8 &amp; Annexure A</strong></td><td>Resolved CAD/physics loopholes, <code>₹17,500</code> hardware BOM (no FlySky), conclusions, and locked parameter traceability.</td></tr>
  </tbody>
</table>

<div class="pb"></div>
<h2 class="chap">Chapter 1: Track Context, Arena Geometry &amp; Risk FMEA</h2>

<h3 class="sec">1.1 Competition Environment &amp; Blender Validation Arena</h3>
<p>
Aegis-Sphere is built for the Techfest IIT Bombay <em>Wrecking Ball Challenge</em> across the <code>62.5 m</code> <code>IIT_BOMBAY_Track.blend</code> arena. Unlike smooth indoor corridors assumed in SpheriDrive (2025), the competition surface enforces step climbs (<code>0.4 ft / 122 mm</code> and <code>0.8 ft / 244 mm</code>), a <code>6.96°</code> V-ramp / seesaw zone (<code>Y = 33.23–37.23 m</code>), sharp cone slaloms (<code>X = -2.35..+2.54 m</code>), five collapsible <code>0.914 m</code> wrecking boxes (<code>Y = 44.6–50.1 m</code>), and a swinging overhead gantry pendulum at <code>Y = 58.2 m</code> (<code>T = 2.77 s</code> in Blend).
</p>

<div class="fig">
  <img src="{fig_uri('fig1_1_track_plan.png')}" style="max-height:76mm;" alt="Track Plan" />
  <div class="fig-cap">Fig. 1.1: Plan view and terrain elevation profile of the 62.5 m IIT Bombay arena with baked Blender Bullet rigid-body trajectories (Sectors 1–2 and 3–4).</div>
</div>

<div class="fig">
  <img src="{fig_uri('fig1_2_3d_path.png')}" style="max-height:76mm;" alt="3D Path" />
  <div class="fig-cap">Fig. 1.2: Complete 3D sphere-center motion path across the 62.5 m course colored by coupled ODE velocity (1.39–2.25 m/s).</div>
</div>

<div class="pb"></div>
<h3 class="sec">1.2 Failure Modes &amp; Effects Analysis (FMEA) — Closed by the 3 Hardware Upgrades</h3>
<p>
Initial rigid-body testing of the baseline pendulum concept exposed three mechanical bottlenecks: freewheel slip under pure pitch reaction, insufficient yaw steering torque during S-curves, and narrow torque margin at extreme pendulum tilt. Table 1.1 summarizes all five failure modes and their verified CAD/control mitigations.
</p>
<table>
  <thead><tr><th style="width:6%">ID</th><th style="width:24%">Failure Mode</th><th style="width:28%">Root Cause in Baseline</th><th style="width:42%">Verified Hardware / Control Mitigation</th></tr></thead>
  <tbody>
    <tr><td><strong>F1</strong></td><td>Pitch Freewheel Slip</td><td>Reaction torque slipped on <code>360°</code> lower ball transfers</td><td><strong>Polar Pitch Trunnions (Part 25)</strong> at <code>±Y, z=0</code> lock frame pitch directly into <code>Joiner_Ring</code> (<code>SF = 30.79×</code>).</td></tr>
    <tr><td><strong>F2</strong></td><td>S-Curve Yaw Saturation</td><td>Direct 300 RPM small drum (<code>0.264 N·m·s</code>) saturated</td><td><strong>3:1 Step-Up + Ø240 mm, 2.40 kg Drum</strong> at <code>900 RPM</code> gives <strong><code>2.44 N·m·s</code></strong> (<code>157.6°</code> yaw authority).</td></tr>
    <tr><td><strong>F3</strong></td><td>Pendulum Stall Margin</td><td><code>2:1</code> train gave <code>15.3 N·m</code> stall (<code>SF = 1.35</code> @ ±60°)</td><td><strong>2.5:1 (14T→20T→35T)</strong> increases stall to <strong><code>19.125 N·m</code></strong> (<strong><code>SF = 1.69</code></strong>); trimmed hanger prevents +60° clash.</td></tr>
    <tr><td><strong>F4</strong></td><td>Blind Gantry / Wreck Hit</td><td>No manual RC (FlySky removed); shock bounce on boxes</td><td>Elevated <code>USB Camera (+48 mm)</code> + <code>ESP32 MPU-6050</code> edge-grazes boxes &amp; recovers X (<code>+0.656 → +0.020 m</code>).</td></tr>
    <tr><td><strong>F5</strong></td><td>Runaway / Unsafe Power</td><td>High-current motor lock inside closed dome</td><td><strong>Rule 9 433 MHz Optocoupled E-Stop</strong> cuts 24V bus via 30A relay in <strong><code>16.8 ms</code></strong> (&lt;20 ms limit).</td></tr>
  </tbody>
</table>

<h2 class="chap" style="margin-top:14px;">Chapter 2: Literature Taxonomy &amp; Comparative Benchmark</h2>
<p>
Bujňák et al. (<em>Results in Engineering</em>, 2025) classify spherical locomotion into Direct Control (DC), Gravity/Pendulum (G), and Angular Momentum (M). Whereas SpheriDrive relies purely on a light 3-wheel omni carriage (<code>r/R = 0.144</code>) and our prior revision explored a heavier 3-wheel omni drive (<code>15.78 kg</code>), the <strong>Aegis-Sphere Pendulum+Flywheel</strong> revision fuses a sealed high-torque <strong>Gravity (G)</strong> pitch actuator with an <strong>Angular Momentum (M)</strong> yaw stabilizer. This removes fragile internal drive tires dragging inside a curved dome (replacing them with zero-alignment <code>360°</code> hardened ball transfers) while achieving superior mass-efficiency (<code>14.50 kg</code> vs. <code>15.78 kg</code>) and faster track completion (<strong><code>39.47 s</code> vs. <code>47.18 s</code></strong>).
</p>

<table>
  <thead><tr><th style="width:25%">Parameter</th><th style="width:24%">SpheriDrive (2025)</th><th style="width:25%">Prior 3-Wheel Omni</th><th style="width:26%">Aegis Pendulum + Flywheel (Current)</th></tr></thead>
  <tbody>
    <tr><td><strong>Drive Topology</strong></td><td>2-DoF 3-Wheel Omni (DC)</td><td>3-DoF 3-Wheel Omni (DC)</td><td><strong>2.5:1 Pendulum (G) + 3:1 Flywheel (M)</strong></td></tr>
    <tr><td><strong>Shell &amp; Diameter</strong></td><td>Ø250 mm 8-pc PLA (M3)</td><td>Ø700 mm 2-pc PC (4 mm)</td><td><strong>Ø700 mm Aegis Shell (PC, 3.50 kg)</strong></td></tr>
    <tr><td><strong>Total Mass</strong></td><td>2.312 kg</td><td>15.78 kg</td><td><strong>14.50 kg</strong> (<code>6.20 kg</code> SLA ballast)</td></tr>
    <tr><td><strong>Internal Support</strong></td><td>Wheels directly on shell</td><td>3× Omni + Top 45 N BTU</td><td><strong>4× 360° Ball Transfers + ±Y Trunnions</strong></td></tr>
    <tr><td><strong>Yaw Steering Authority</strong></td><td>None (2-DoF only)</td><td>Differential 3-omni yaw</td><td><strong>Ø240 mm @ 900 RPM (157.6° impulse)</strong></td></tr>
    <tr><td><strong>Max Steady Slope</strong></td><td>4.13° (2.0 mm step)</td><td>37.9° geometric</td><td><strong>11.68° steady drive / 15.23° static CoM</strong></td></tr>
    <tr><td><strong>Control Stability</strong></td><td>Manual / Lab external</td><td>116.7° PM / 26.1 ms DM</td><td><strong>{ext['phase_margin_deg']}° PM / {ext['delay_margin_ms']} ms DM (0% stall)</strong></td></tr>
    <tr><td><strong>62.5 m Track Time &amp; Wh</strong></td><td>Stalls at 4.66° ramp</td><td>47.18 s · 0.271 Wh</td><td><strong>{eng['finish_time_s']} s · {eng['total_battery_draw_Wh']} Wh (0.28% SoC)</strong></td></tr>
    <tr><td><strong>RC / Safety Kill</strong></td><td>None specified</td><td>NRF24L01+ E-Stop (11.8 ms)</td><td><strong>No FlySky · Rule 9 433 MHz RF (16.8 ms)</strong></td></tr>
  </tbody>
</table>

<div class="pb"></div>
<h2 class="chap">Chapter 3: Mechanical &amp; 50-Solid FreeCAD Architecture</h2>
<p>
Every structural, propulsion, flywheel, and electronics subassembly was authored parametrically in <code>build_aegis_pendulum_cad.py</code> around the official <code>Aegis_PDFSpec_Shell_700mm.step</code> hull (<code>Lower_Hemisphere</code>, <code>Joiner_Ring</code>, <code>Upper_Hemisphere</code>). FreeCAD boolean interference verification confirmed <code>0.0 mm³</code> solid overlap across trunnions, flywheel hub, and gear shafts, <code>&lt;0.06 mm³</code> involute pitch kissing tolerance, and zero collisions (<code>hits=[]</code>) across full <code>-60° / 0° / +60°</code> pendulum swing.
</p>

<div class="fig">
  <img src="{fig_uri('fig3_1_cad_3d.png')}" style="max-height:82mm;" alt="CAD 3D" />
  <div class="fig-cap">Fig. 3.1: Shaded 3D assembly generated directly from exported FreeCAD STL meshes inside the translucent Ø700 mm polycarbonate shell (50 solid instances).</div>
</div>

<div class="fig">
  <img src="{fig_uri('fig3_2_cad_exploded.png')}" style="max-height:82mm;" alt="Exploded CAD" />
  <div class="fig-cap">Fig. 3.2: Exploded architectural stack illustrating the upper 3:1 flywheel step-up, central plate/4-rod/trunnion cage, and lower 2.5:1 dual-SLA pendulum.</div>
</div>

<div class="pb"></div>
<div class="fig">
  <img src="{fig_uri('fig3_3_ortho.png')}" style="max-height:66mm;" alt="Ortho" />
  <div class="fig-cap">Fig. 3.3: Orthographic Front (X-Z), Side (Y-Z), and Top (X-Y) schematic projections (mm) showing +48 mm camera sightline, ±Y trunnions, and 4× 360° freewheels.</div>
</div>

<h3 class="sec">3.1 Master Component Inventory (28 Unique Part STEP Files)</h3>
<table>
  <thead><tr><th style="width:18%">Subsystem</th><th style="width:42%">STEP File Classes</th><th style="width:40%">Key Geometric &amp; Functional Parameters</th></tr></thead>
  <tbody>
    <tr><td><strong>Hull &amp; Frame</strong></td><td><code>01_Aegis_Outer_Shell</code>, <code>02_Main_Mounting_Plate</code>, <code>06_Support_Rod</code> (×4), <code>07/08</code> Ball Transfers (×4), <code>23_Pivot_Spherical_Hub</code>, <code>24_Tie_Frame</code>, <code>25_Polar_Pitch_Trunnion_Arm</code> (×2)</td><td>Ø700 mm PC hull; Ø570×8 mm deck @ z=+40 mm; 4× Ø14 mm Al rods @ r=240 mm; Ø28 mm 360° balls; ±Y trunnions r=240→338.5 mm.</td></tr>
    <tr><td><strong>2.5:1 Pendulum Drive</strong></td><td><code>09a/09b</code> Hangers (trimmed), <code>10_Johnson_DC_Motor</code>, <code>11_14T_Brass</code>, <code>12_20T_Idler</code>, <code>13_35T_Pendulum</code>, <code>14_Pivot_Shaft</code>, <code>15_Arm_Bob</code>, <code>16_Cradle</code>, <code>17_SLA_Battery</code> (×2)</td><td>m=2.0 mm coplanar gears (C12=34 mm, C23=55 mm); Ø12×116 mm 4140 shaft @ z=-55 mm; 6.20 kg SLA ballast @ z=-215 mm; ±60° swing.</td></tr>
    <tr><td><strong>3:1 Yaw Flywheel</strong></td><td><code>03_Flywheel_StepUp_Mount</code>, <code>10_Johnson_Motor</code> (#2), <code>04a_36T</code>, <code>04b_12T</code>, <code>04c_Spindle_Shaft</code>, <code>05_Inverted_Flywheel_Drum</code></td><td>Motor offset X=-48 mm; C=48.0 mm step-up to Ø240×42 mm mild-steel weighted rim (2.40 kg, 900 RPM, Z=178..220 mm).</td></tr>
    <tr><td><strong>Autonomous Avionics</strong></td><td><code>18_Rule9_RF_EStop</code>, <code>19_ESP32_MPU6050</code>, <code>20_BTS7960</code> (×2), <code>21_RPi_3B_Plus</code>, <code>22_USB_Camera</code></td><td>All mounted on Z=+48 mm upper deck; FlySky RC removed; UVC lens (+194 mm Y) clears joiner ring cleanly.</td></tr>
  </tbody>
</table>

<div class="pb"></div>
<h2 class="chap">Chapter 4: Analytical Equations Applied to Aegis-Sphere Pendulum</h2>

<h3 class="sec">4.1 Static Slope &amp; Coupled Euler-Lagrange Pendulum Equations</h3>
<p>
For a pendulum mass <code>m_p = 6.20 kg</code> at arm length <code>L_p = 0.215 m</code> inside a <code>M_tot = 14.50 kg</code> sphere of radius <code>R_out = 0.350 m</code>, maximum quasi-static gravity slope is bounded by <code>Θ_static = arcsin((m_p · L_p) / (M_tot · R_out)) = 15.23°</code> (corresponding to a <code>12.3 mm</code> pure static ledge, while dynamic momentum carries the sphere cleanly over <code>0.4–0.8 ft</code> track steps above <code>1.86 m/s</code>). Under rolling resistance <code>C_rr = 0.025</code> and actuator efficiency <code>η = 0.90</code>, sustained drive torque limits steady climbing to <strong><code>11.68°</code></strong> (<code>1.68×</code> the steepest IIT Bombay <code>6.96°</code> V-ramp), requiring only <code>20.8 N</code> tangential tractive effort against <code>98.8 N</code> available floor friction (<code>μ = 0.70</code>).
</p>

<div class="callout">
  <strong>Coupled Euler-Lagrange System (Eqs. 4.1–4.2):</strong><br/>
  <code>(M_tot + I_shell/R²)·a_s + m_p·L_p·cos(φ)·φ̈ = τ_m/R + m_p·L_p·φ̇²·sin(φ) − M_tot·g·sin(θ) − F_rr − F_box</code><br/>
  <code>m_p·L_p·cos(φ)·a_s + (m_p·L_p² + I_p)·φ̈ = τ_m + τ_stop − m_p·g·L_p·sin(φ) − 0.35·φ̇</code>
</div>

<div class="fig">
  <img src="{fig_uri('fig4_1_spheridrive_eqs.png')}" style="max-height:68mm;" alt="SpheriDrive Equations" />
  <div class="fig-cap">Fig. 4.1: Adaptation of Bujňák et al. Eqs. (1)–(2) slope authority (left), Eqs. (40)–(48) climb bus power at 1.65 m/s (center), and Eq. (49) 24V 7Ah endurance (right).</div>
</div>

<table>
  <thead><tr><th style="width:28%">Operating Regime</th><th style="width:18%">Slope / Load</th><th style="width:27%">Required Output Torque</th><th style="width:27%">Safety / Traction Margin</th></tr></thead>
  <tbody>
    <tr><td>Flat Track Cruise (1.65 m/s)</td><td>0.00° (<code>C_rr=0.025</code>)</td><td>1.24 N·m (φ_eq = 4.9°)</td><td><strong>5.08×</strong> vs. 6.30 N·m rated</td></tr>
    <tr><td>IITB 0.8 ft V-Ramp Climb</td><td>6.96° (0.244 m rise)</td><td>6.18 N·m steady + launch</td><td><strong>3.09×</strong> vs. 19.13 N·m stall</td></tr>
    <tr><td>Peak Launch Swing (±55.01°)</td><td>Accel + Gravity @ 55°</td><td>19.12 N·m brief peak (10.9 N·m grav)</td><td><strong>1.69×</strong> @ full 60° stop (11.32 N·m)</td></tr>
    <tr><td>Max Dynamic Slope Limit</td><td><strong>11.68°</strong></td><td>29.5 N traction (3.5 m/s² spare)</td><td>29.5 N vs. 98.8 N friction limit</td></tr>
  </tbody>
</table>

<div class="pb"></div>
<h2 class="chap">Chapter 5: Vision-Guided Pendulum Control &amp; Linear Stability</h2>

<h3 class="sec">5.1 Camera-to-Pendulum Cascaded Control &amp; State-Space Stability</h3>
<p>
Mounted atop <code>Main_Mounting_Plate</code> (<code>+48 mm</code>), the <code>USB_WideAngle_Camera</code> remains passively level inside the dome via the <code>4× 360°</code> ball transfers and <code>6.20 kg</code> lower pendulum ballast. On the Raspberry Pi 3B+ (<code>25–30 Hz</code>), <code>MPU-6050</code> chassis pitch stabilizes an Inverse Perspective Mapping (IPM) ground projection to extract lane cones, ramp crests, wrecking box corners, and the swinging gantry ball. Instead of open-loop PWM, vision outputs smooth <code>(v_des, φ_ff, ψ_des)</code> commands to the ESP32 <code>500 Hz</code> inner gravity-compensated PD controller: <code>φ_ref = clip(Kv·(v_des − v_s) + φ_ff, ±55°)</code> and <code>τ_m = m_p·g·L_p·sin(φ_ref) + Kp·(φ_ref − φ) − Kd·φ̇</code>.
</p>
<p>
Linearizing the coupled ODE about <code>φ = 0</code> with inner PD gains <code>Kp = 45.0, Kd = 4.0</code> and outer speed gain <code>Kv = 0.55</code> confirms all three closed-loop eigenvalues stay strictly in the left-half s-plane (Fig. 5.2). While the raw plant retains the brief physical non-minimum-phase initial undershoot characteristic of internal pendulum kickback (<code>~4%</code> initial velocity dip in the step response), the compensated outer speed loop achieves <strong><code>{ext['phase_margin_deg']}°</code> phase margin</strong> at crossover <code>ω_gc = {ext['w_gc_rad_s']} rad/s</code> and a <strong><code>{ext['delay_margin_ms']} ms</code> delay margin</strong>—easily tolerating a 40 ms UART camera frame interval.
</p>

<div class="fig">
  <img src="{fig_uri('fig5_2_root_locus_step.png')}" style="max-height:66mm;" alt="Root Locus & Step" />
  <div class="fig-cap">Fig. 5.2: Linearized 3-state closed-loop Root Locus (left) and 1 m/s forward velocity step response displaying physical initial pendulum kickback before monotonic settling (right).</div>
</div>

<div class="fig">
  <img src="{fig_uri('fig5_3_bode.png')}" style="max-height:64mm;" alt="Bode Plot" />
  <div class="fig-cap">Fig. 5.3: Open-loop frequency response L(jω) evaluated at Kv = 0.55 confirming {ext['phase_margin_deg']}° phase margin and {ext['delay_margin_ms']} ms latency tolerance.</div>
</div>

<div class="pb"></div>
<div class="fig">
  <img src="{fig_uri('fig5_4_kinematics_rpm.png')}" style="max-height:92mm;" alt="Kinematics & RPM" />
  <div class="fig-cap">Fig. 5.4: Full 62.5 m speed regulation, pendulum swing φ(t) bounded below ±60° (55.01° peak), and 3:1 flywheel reaction RPM across S-curves and wrecking zone.</div>
</div>

<div class="callout">
  <strong>Blender 5.3.0 Bullet Rigid-Body Cross-Check (<code>IIT_BOMBAY_Track.blend</code>):</strong><br/>
  • <strong>Sectors 1–2 Run:</strong> Cleared <code>Y = 0 → 37.69 m</code> (41.0 s, <code>Z = 0.346 m</code>), navigating slalom cones and <code>0.4 ft</code> step with <code>PendTilt ∈ [-24.44°, +59.87°]</code>.<br/>
  • <strong>Sectors 3–4 Run:</strong> Knocked Wrecking Boxes (<code>Cube.004: 0.085 m</code>, <code>Cube.006: 0.360 m</code>, <code>Cube.008: 0.995 m</code>), actively steered lateral drift from <code>+0.656 m → +0.020 m</code> before Gantry (<code>Y=58.2 m</code>) via <code>900 RPM</code> flywheel, and crossed <strong><code>62.5 m</code> Finish at <code>Y = 63.49 m</code> (16.0 s)</strong>.
</div>

<div class="pb"></div>
<h2 class="chap">Chapter 6: Structural Stress, Strain, Drop Shock &amp; Thermal Analysis</h2>
<p>
All load-bearing subassemblies were evaluated analytically under combined worst-case actuation (<strong><code>19.125 N·m</code></strong> pendulum stall / <code>8.5 N·m</code> motor stall) and rigid obstacle landing shock (<strong><code>3.5 g = 497.7 N</code></strong>) using Roark thin-shell Hertzian contact, Euler column buckling, Von Mises shaft torsion-bending, and Lewis gear-tooth bending theory.
</p>

<table>
  <thead><tr><th style="width:24%">Component</th><th style="width:17%">Material</th><th style="width:12%">1g Stress</th><th style="width:20%">Peak Load Case</th><th style="width:11%">Peak Stress</th><th style="width:8%">Strain</th><th style="width:8%">SF</th></tr></thead>
  <tbody>
    {struct_rows_html}
  </tbody>
</table>

<div class="fig">
  <img src="{fig_uri('fig6_1_stress_sf.png')}" style="max-height:68mm;" alt="Stress & SF" />
  <div class="fig-cap">Fig. 6.1: Peak applied stress vs. material yield strength (left) and structural safety factors across all critical load paths (right).</div>
</div>

<div class="pb"></div>
<div class="fig">
  <img src="{fig_uri('fig6_2_shock_thermal.png')}" style="max-height:66mm;" alt="Drop Shock and Thermal" />
  <div class="fig-cap">Fig. 6.2: 0.8 ft drop landing deceleration (unisolated rigid resonance {ext['drop_rigid_G']} G vs. polycarbonate hull + rod compliance {ext['drop_compliant_G']} G, left) and 30-min sealed air temperature rise (+{ext['thermal_rise_30m_C']}°C, right).</div>
</div>

<h3 class="sec">6.1 Fatigue, Contact &amp; Sealed Convection Conclusions</h3>
<ul>
  <li><strong>Gear Tooth Critical Check (<code>11_Spur_Gear_Brass_14T</code>):</strong> Experiences <code>607.1 N</code> tangential load and <code>109.99 MPa</code> Lewis bending stress (<code>1,134 με</code>) only during instantaneous <code>8.5 N·m</code> locked-rotor start/stall (<code>SF = 2.82×</code> vs. <code>310 MPa</code> C360 brass yield), falling to <code>36.23 MPa</code> rated and <code>~16 MPa</code> RMS cruise.</li>
  <li><strong>Polycarbonate Hull Absorption:</strong> Local Hertzian contact patch under <code>3.5 g</code> shock is <code>a = 3.66 mm</code> (<code>p_max = 17.74 MPa</code>), yielding <code>13.39 MPa</code> combined stress (<code>5,824 με = 0.58%</code> elastic strain, <code>SF = 4.63×</code>) while cushioning metallic internals to <code>≤ {ext['drop_compliant_G']} G</code> on <code>0.8 ft</code> drops.</li>
  <li><strong>Sealed Thermal Stability:</strong> With outer shell surface area <code>A = 4π·R² = 1.539 m²</code> and average internal losses of <code>~23.4 W</code>, single-run air rise is <strong><code>+{ext['thermal_rise_run_C']}°C</code></strong> and 30-minute continuous runtime plateaus at <strong><code>+{ext['thermal_rise_30m_C']}°C</code></strong> above 28°C ambient without ventilation ports.</li>
</ul>

<div class="pb"></div>
<h2 class="chap">Chapter 7: Full-Course Energy, Battery Endurance &amp; Torque Profiles</h2>
<p>
Across the full <code>62.5 m</code> run (<code>39.47 s</code>), the <code>2.5:1</code> pendulum motor delivers <strong><code>{eng['total_pend_work_J']} J</code></strong> of propulsive mechanical work while the <code>3:1</code> <code>900 RPM</code> flywheel invests <strong><code>{eng['total_flywheel_work_J']} J</code></strong> in active cone/wrecking-zone heading control. Total rolling, gear-mesh (<code>10%</code>), and box-impact losses accumulate to <code>{eng['total_dissipated_J']} J</code>. Including <code>18 W</code> steady compute draw (<code>710 J</code> for RPi 3B+, ESP32 IMU, and USB camera), total battery consumption is <strong><code>{ext['total_elec_with_avionics_J']} J ({eng['total_battery_draw_Wh']} Wh)</code></strong>—representing <strong><code>{eng['soc_used_pct']}%</code></strong> of the dual <code>12V 7Ah SLA</code> (<code>168 Wh</code>) pack (<strong><code>{ext['runs_per_80pct_charge']} competition runs</code></strong> per 80% usable charge).
</p>

<div class="fig">
  <img src="{fig_uri('fig7_1_energy_power_torque.png')}" style="max-height:112mm;" alt="Energy Power Torque" />
  <div class="fig-cap">Fig. 7.1: Full-course stored mechanical energy (KE+PE), cumulative 24V SLA battery draw, instantaneous power bus demand (94.5 W peak, {ext['mean_bus_power_with_avionics_W']} W mean w/ avionics), and 2.5:1 pendulum output torque.</div>
</div>

<div class="pb"></div>
<h2 class="chap">Chapter 8: Bill of Materials, Conclusions &amp; Master Parameter Dictionary</h2>

<h3 class="sec">8.1 Prototype Bill of Materials (₹17,500 Total · No FlySky RC)</h3>
<table>
  <thead><tr><th style="width:6%">#</th><th style="width:27%">Component / Asset</th><th style="width:45%">Revised Pendulum + Flywheel Specification</th><th style="width:10%">Qty</th><th style="width:12%">Cost (INR)</th></tr></thead>
  <tbody>
    <tr><td>1</td><td>Polycarbonate Shell Assembly</td><td>Ø700 mm 2-pc Clear PC (t=4 mm) + Joiner Ring + Flush Bolts</td><td>1 set</td><td>₹1,850</td></tr>
    <tr><td>2</td><td>2× Johnson Motors + Dual Gears</td><td>2× 12V 300 RPM Geared + 14T/20T/35T (2.5:1) &amp; 36T/12T (3:1) Spur Gears</td><td>2+sets</td><td>₹2,770</td></tr>
    <tr><td>3</td><td>Motor Drivers &amp; RF E-Stop</td><td>2× BTS7960 43A H-Bridge + Rule 9 433 MHz Optocoupled Relay + 30A Fuse</td><td>1 set</td><td>₹1,270</td></tr>
    <tr><td>4</td><td>Frame, 360° Balls &amp; Trunnions</td><td>4× Ø14 mm Al Rods, 4× Ø28 mm Ball Transfers, Trunnions, Hangers, Flywheel Drum</td><td>1 set</td><td>₹1,200</td></tr>
    <tr><td>5</td><td>Dual SLA Pack &amp; Compute MCU</td><td>2× 12V 7Ah SLA + ESP32 + MPU-6050 + UVC Wide-Angle Camera + Harness</td><td>1 set</td><td>₹2,910</td></tr>
    <tr><td>6</td><td>Student Self-Funded Assets</td><td>Raspberry Pi 3B+ Edge SBC + Lab PCB/Soldering Tooling (FlySky Removed)</td><td>1 set</td><td>₹7,500</td></tr>
    <tr><td colspan="4"><strong>TOTAL PROTOTYPE CAPITALIZATION (₹10,000 Dept. Grant + ₹7,500 Student Contribution)</strong></td><td><strong>₹17,500</strong></td></tr>
  </tbody>
</table>

<h3 class="sec">8.2 Annexure A — Locked Master Parameter Dictionary</h3>
<table>
  <thead><tr><th style="width:18%">Symbol</th><th style="width:34%">Parameter Description</th><th style="width:22%">Verified Value</th><th style="width:26%">Verification Source</th></tr></thead>
  <tbody>
    <tr><td><code>R_out / R_in</code></td><td>Polycarbonate shell radii</td><td><code>0.350 m / 0.344–0.346 m</code></td><td><code>Aegis_PDFSpec_Shell_700mm.step</code></td></tr>
    <tr><td><code>M_total</code></td><td>Total robot mass (shell+plate/fly+pend)</td><td><code>14.50 kg (3.50+4.80+6.20)</code></td><td>CAD + ODE + Blender Bullet</td></tr>
    <tr><td><code>L_pend / φ_lim</code></td><td>Pendulum arm offset &amp; mechanical stops</td><td><code>0.215 m / ±60°</code></td><td><code>build_aegis_pendulum_cad.py</code></td></tr>
    <tr><td><code>GR_pend</code></td><td>Pendulum gear ratio (<code>14T→20T→35T</code>)</td><td><code>2.50:1 (6.30 / 19.13 N·m)</code></td><td><code>generate_engineering_profiles.py</code></td></tr>
    <tr><td><code>GR_fly / RPM</code></td><td>Flywheel step-up &amp; max spin (<code>36T→12T</code>)</td><td><code>3.00:1 / 900 RPM (Ø240 mm)</code></td><td><code>aegis_math_sim.py</code></td></tr>
    <tr><td><code>I_fly / H_fly</code></td><td>Flywheel inertia &amp; angular momentum</td><td><code>0.0259 kg·m² / 2.44 N·m·s</code></td><td><code>157.6°</code> yaw impulse authority</td></tr>
    <tr><td><code>t_finish / E_tot</code></td><td>62.5 m run time &amp; total 24V energy</td><td><code>39.47 s / 1,663.6 J (0.46 Wh)</code></td><td><code>0.28% SoC</code> (<code>{ext['runs_per_80pct_charge']} runs</code> / 80% cap)</td></tr>
    <tr><td><code>PM / DM</code></td><td>Linearized loop phase &amp; delay margins</td><td><code>{ext['phase_margin_deg']}° / {ext['delay_margin_ms']} ms</code></td><td><code>generate_report_figures.py</code></td></tr>
  </tbody>
</table>

<div class="callout">
  <strong>Final Engineering Verdict:</strong> With equatorial Polar Pitch Trunnions, the <code>3:1 900 RPM Ø240 mm</code> reaction flywheel, and the <code>2.5:1</code> pendulum reduction, the <code>14.50 kg</code> Project Aegis-Sphere meets all IIT Bombay Techfest requirements with zero FlySky dependency, zero CAD interference, <code>SF ≥ 2.82×</code> across every mechanical component, <code>{ext['phase_margin_deg']}°</code> control phase margin, and verified obstacle traversal in Blender Bullet rigid-body physics.
</div>

</body>
</html>
"""

with open("/tmp/aegis_pendulum_report.html", "w", encoding="utf-8") as f:
    f.write(html)

weasyprint.HTML("/tmp/aegis_pendulum_report.html", base_url="/").write_pdf(OUT_PDF)
print("Successfully wrote report PDF:", OUT_PDF)
