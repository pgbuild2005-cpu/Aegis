#!/usr/bin/env python3
"""Generate Aegis-Sphere (700mm) Config B-R Component BOM & Mechanism Architecture PDF."""

from pathlib import Path
from weasyprint import HTML

OUT_PDF = Path("/home/piyush/aegis_ws/Aegis_Sphere_Complete_Components_And_Mechanisms.pdf")

HTML_CONTENT = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<title>Aegis-Sphere 700mm (Config B-R) — Master Component BOM &amp; System Mechanisms</title>
<style>
  @page {
    size: A4 portrait;
    margin: 14mm 13mm 15mm 13mm;
    @top-left {
      content: "PROJECT AEGIS-SPHERE (Ø700 mm) · CONFIG B-R";
      font-family: 'Liberation Sans', 'DejaVu Sans', Arial, sans-serif;
      font-size: 7.5pt;
      color: #64748b;
      letter-spacing: 0.4px;
    }
    @top-right {
      content: "MASTER BOM, ENERGY & CONTROL ARCHITECTURE";
      font-family: 'Liberation Sans', 'DejaVu Sans', Arial, sans-serif;
      font-size: 7.5pt;
      color: #64748b;
      letter-spacing: 0.4px;
    }
    @bottom-left {
      content: "Ref CAD: Aegis_Pendulum_700mm_Assembly_ConfigB-R(1).step (66 Objects / 59 Solids)";
      font-family: 'Liberation Sans', 'DejaVu Sans', Arial, sans-serif;
      font-size: 7.5pt;
      color: #64748b;
    }
    @bottom-right {
      content: "Page " counter(page) " of " counter(pages);
      font-family: 'Liberation Sans', 'DejaVu Sans', Arial, sans-serif;
      font-size: 7.5pt;
      font-weight: bold;
      color: #334155;
    }
  }
  @page :first {
    @top-left { content: none; }
    @top-right { content: none; }
  }

  * { box-sizing: border-box; }
  body {
    font-family: 'Liberation Sans', 'DejaVu Sans', Arial, sans-serif;
    font-size: 8.6pt;
    line-height: 1.38;
    color: #0f172a;
    margin: 0;
  }

  .banner {
    background: linear-gradient(135deg, #0f172a 0%, #1e3a5f 100%);
    color: #f8fafc;
    padding: 14px 18px;
    border-radius: 6px;
    margin-bottom: 12px;
  }
  .banner h1 {
    font-size: 16pt;
    margin: 0 0 4px 0;
    letter-spacing: 0.2px;
  }
  .banner .sub {
    font-size: 8.8pt;
    color: #cbd5e1;
    margin: 0 0 8px 0;
  }
  .kpi-row {
    display: flex;
    gap: 8px;
    margin-top: 6px;
  }
  .kpi {
    flex: 1;
    background: rgba(255,255,255,0.09);
    border: 1px solid rgba(148,163,184,0.3);
    border-radius: 4px;
    padding: 5px 8px;
  }
  .kpi .k-lbl { font-size: 6.8pt; text-transform: uppercase; color: #93c5fd; font-weight: bold; }
  .kpi .k-val { font-size: 9.2pt; font-weight: bold; color: #ffffff; margin-top: 1px; }

  h2 {
    font-size: 12pt;
    color: #0f172a;
    border-bottom: 2px solid #1d4ed8;
    padding-bottom: 3px;
    margin: 14px 0 8px 0;
    page-break-after: avoid;
  }
  h3 {
    font-size: 9.6pt;
    color: #1e3a8a;
    margin: 10px 0 5px 0;
    padding-left: 7px;
    border-left: 3px solid #2563eb;
    page-break-after: avoid;
  }
  p { margin: 4px 0 6px 0; }
  ul, ol { margin: 4px 0 7px 0; padding-left: 18px; }
  li { margin-bottom: 2.5px; }

  table {
    width: 100%;
    border-collapse: collapse;
    margin-bottom: 9px;
    font-size: 7.8pt;
  }
  thead { display: table-header-group; }
  tr { page-break-inside: avoid; }
  th {
    background: #1e293b;
    color: #f8fafc;
    font-weight: bold;
    text-align: left;
    padding: 4.5px 5.5px;
    border: 1px solid #334155;
  }
  td {
    padding: 4px 5.5px;
    border: 1px solid #cbd5e1;
    vertical-align: top;
  }
  tbody tr:nth-child(even) { background: #f8fafc; }

  .code {
    font-family: 'Liberation Mono', 'DejaVu Sans Mono', monospace;
    font-size: 7.4pt;
    background: #f1f5f9;
    padding: 0.5px 3px;
    border-radius: 2px;
    color: #0f172a;
  }
  .badge-crit {
    display: inline-block;
    background: #fee2e2;
    color: #991b1b;
    border: 1px solid #fca5a5;
    padding: 0.5px 4px;
    border-radius: 3px;
    font-size: 7pt;
    font-weight: bold;
  }
  .badge-ok {
    display: inline-block;
    background: #dcfce7;
    color: #166534;
    border: 1px solid #86efac;
    padding: 0.5px 4px;
    border-radius: 3px;
    font-size: 7pt;
    font-weight: bold;
  }
  .callout {
    background: #eff6ff;
    border: 1px solid #bfdbfe;
    border-left: 4px solid #2563eb;
    border-radius: 4px;
    padding: 7px 10px;
    margin: 7px 0 10px 0;
    font-size: 8.1pt;
    page-break-inside: avoid;
  }
  .callout-warn {
    background: #fef2f2;
    border: 1px solid #fecaca;
    border-left: 4px solid #dc2626;
    border-radius: 4px;
    padding: 7px 10px;
    margin: 7px 0 10px 0;
    font-size: 8.1pt;
    page-break-inside: avoid;
  }
  .callout strong, .callout-warn strong { color: #0f172a; }

  .diagram-box {
    border: 1px solid #cbd5e1;
    background: #ffffff;
    border-radius: 5px;
    padding: 6px;
    margin: 6px 0 10px 0;
    text-align: center;
    page-break-inside: avoid;
  }
  .diagram-caption {
    font-size: 7.6pt;
    color: #475569;
    margin-top: 3px;
    font-style: italic;
  }
  .page-break { page-break-before: always; }
</style>
</head>
<body>

<div class="banner">
  <h1>Project Aegis-Sphere (Ø700 mm) — Complete Component BOM &amp; System Architecture</h1>
  <p class="sub">Mechanical &amp; Electrical Specifications · Energy Transmission · RPi 3B+ Vision Loop · Rule 9 RF Kill Switch</p>
  <div class="kpi-row">
    <div class="kpi"><div class="k-lbl">Master STEP Model</div><div class="k-val">Config B-R (59 Solids)</div></div>
    <div class="kpi"><div class="k-lbl">Outer Shell</div><div class="k-val">Ø700 × 4 mm PC</div></div>
    <div class="kpi"><div class="k-lbl">Pitch / Yaw Drives</div><div class="k-val">2.5:1 Coaxial / 3:1 Wheel</div></div>
    <div class="kpi"><div class="k-lbl">Control Stack</div><div class="k-val">Cam → Pi (20Hz) → ESP32 (1kHz)</div></div>
    <div class="kpi"><div class="k-lbl">E-Stop Hardware</div><div class="k-val">Rule 9 RF · 16.8 ms Cut</div></div>
  </div>
</div>

<div class="callout">
  <strong>Authoritative CAD Basis:</strong> All mechanical dimensions, coordinates, and solid volumes below are verified against
  <span class="code">Aegis_Pendulum_700mm_Assembly_ConfigB-R(1).step</span> (66 STEP objects / 59 solids, origin <em>O</em> at sphere center,
  <strong>X = forward roll axis</strong>, <strong>Y = polar axle</strong>, <strong>Z = vertical up</strong>), paired with the P-15 Forged Conrod
  pendulum (290 mm OAL, Z = −323.5..−33.5 mm), lowered Config B-R battery cradle, and 4-PCB electronics stack.
</div>

<h2>Part I — Mechanical Components (Different Tabular Sections)</h2>

<h3>Table 1 — Outer Shell, Equatorial Joiner Ring &amp; Polar Bosses</h3>
<table>
  <thead>
    <tr>
      <th style="width:16%;">STEP Solid / ID</th>
      <th style="width:17%;">Component</th>
      <th style="width:6%;">Qty</th>
      <th style="width:27%;">Dimensions &amp; CAD Coordinates (mm)</th>
      <th style="width:16%;">Material &amp; Mass</th>
      <th style="width:18%;">Function &amp; Audit Notes</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><span class="code">Aegis_Shell_Upper_Hemisphere</span></td>
      <td><strong>Upper Hemisphere Shell</strong></td>
      <td>1</td>
      <td>Ø700 OD × 4 wall; <span class="code">R_in=346</span>; <span class="code">Z=−0.1..+350</span>; stepped outer slip groove (<span class="code">Vol=3,038.0 cm³</span>)</td>
      <td>Polycarbonate ASTM D3935 (Lexan 144R) · ~3.65 kg</td>
      <td>Clear rolling impact dome (<span class="code">Sy=62 MPa</span>) &amp; optical camera window</td>
    </tr>
    <tr>
      <td><span class="code">Aegis_Shell_Lower_Hemisphere</span></td>
      <td><strong>Lower Hemisphere Shell</strong></td>
      <td>1</td>
      <td>Ø700 OD × 4 wall; <span class="code">Z=−350..+8.0</span> incl. integral tongue <span class="code">R=340..346</span> (<span class="code">Vol=3,146.2 cm³</span>)</td>
      <td>Polycarbonate ASTM D3935 (Lexan 144R) · ~3.78 kg</td>
      <td>Sealed ground-contact traction bowl mating upward into Joiner Ring</td>
    </tr>
    <tr>
      <td><span class="code">Aegis_Shell_Joiner_Ring</span></td>
      <td><strong>Equatorial Joiner Ring</strong></td>
      <td>1</td>
      <td><span class="code">R=340–346</span> (6 mm radial × 16 mm high, <span class="code">Z=−8..+8</span>; <span class="code">Vol=205.6 cm³</span>)</td>
      <td>Al 6061-T6 (ASTM B209) · 0.555 kg</td>
      <td>Structural equator clamp; 12× M4 threads at <span class="code">Z=+4.0 mm</span> (30° pitch)</td>
    </tr>
    <tr>
      <td><span class="code">Pole_Bearing_Boss_PosY / NegY</span></td>
      <td><strong>±Y Pole Bearing Bosses</strong></td>
      <td>2</td>
      <td><span class="code">48×48 mm</span> pad at <span class="code">±Y=319..339</span>, <span class="code">X,Z∈[−24,+24]</span>; pocket <span class="code">Ø28×7 mm</span> (<span class="code">Vol=21.9 cm³</span> ea)</td>
      <td>Al 6061-T6 (ASTM B209/B221) · 0.045 kg ea</td>
      <td>NEW Config B-R: Houses 61902-2RS1 pole bearings; +Y boss anchors 35T bull gear</td>
    </tr>
  </tbody>
</table>

<h3>Table 2 — Internal Structural Frame, Trunnions &amp; 360° Freewheel System</h3>
<table>
  <thead>
    <tr>
      <th style="width:16%;">STEP Solid / ID</th>
      <th style="width:17%;">Component</th>
      <th style="width:6%;">Qty</th>
      <th style="width:27%;">Dimensions &amp; CAD Coordinates (mm)</th>
      <th style="width:16%;">Material &amp; Mass</th>
      <th style="width:18%;">Function &amp; Audit Notes</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><span class="code">Main_Mounting_Plate</span></td>
      <td><strong>Main Deck / Avionics Plate</strong></td>
      <td>1</td>
      <td>Ø570 mm (<span class="code">R=285</span>) × 8 mm thick at <span class="code">Z=+40..+48</span> (<span class="code">Vol=1,252.6 cm³</span>)</td>
      <td>G-10 Glass-Epoxy (ASTM D709) or Al 6061 · 2.32 kg</td>
      <td>35% lightening pockets (20 mm hole land); supports flywheel &amp; 4 PCBs</td>
    </tr>
    <tr>
      <td><span class="code">Support_Rod_1..4</span></td>
      <td><strong>Vertical X-Brace Support Rods</strong></td>
      <td>4</td>
      <td>Ø14 shaft + Ø28 collar at <span class="code">r=240 mm</span> (<span class="code">45°,135°,225°,315°</span>), <span class="code">Z=−195.9..+52</span> (<span class="code">Vol=41.5 cm³</span> ea)</td>
      <td>Al 6061-T6 · 0.112 kg ea (0.448 kg)</td>
      <td>Euler buckling FOS 16.7; suspends tie-frame &amp; omni ball-transfers</td>
    </tr>
    <tr>
      <td><span class="code">Ball_Transfer_Housing_1..4</span></td>
      <td><strong>Ball-Transfer Cup Housings</strong></td>
      <td>4</td>
      <td><span class="code">44×44×38 mm</span> cup at <span class="code">X,Y=±169.7</span>, <span class="code">Z=−227.9..−189.9</span> (<span class="code">Vol=24.6 cm³</span> ea)</td>
      <td>Al 6061-T6 / Steel · 0.066 kg ea</td>
      <td>Holds Ø28 mm spheres aligned radially inside lower shell wall</td>
    </tr>
    <tr>
      <td><span class="code">Freewheel_360_Ball_1..4</span></td>
      <td><strong>360° Freewheel Balls (Ø28)</strong></td>
      <td>4</td>
      <td>Ø28 mm sphere, centers at <span class="code">328.2 mm</span> from <em>O</em>, <span class="code">Z=−237.9..−209.9</span> (<span class="code">Vol=11.5 cm³</span> ea)</td>
      <td>AISI 52100 Bearing Steel · 0.090 kg ea</td>
      <td>3.8 mm running clearance to R 346 inner shell; takes lateral drop shock</td>
    </tr>
    <tr>
      <td><span class="code">Support_Rod_Tie_Frame</span></td>
      <td><strong>Support Rod Tie Frame Ring</strong></td>
      <td>1</td>
      <td><span class="code">R=230–250 mm</span> ring + radial Y tie-rods, <span class="code">Z=−63..−47</span> (<span class="code">Vol=420.9 cm³</span>)*</td>
      <td>Al 6061-T6 · 1.136 kg</td>
      <td>Rigidly ties 4× support rods, drive hangers &amp; pivot hub</td>
    </tr>
    <tr>
      <td><span class="code">Polar_Pitch_Trunnion_1, 2</span></td>
      <td><strong>Polar Pitch Trunnion Arms</strong></td>
      <td>2</td>
      <td>Span <span class="code">±Y=228..338.5 mm</span>, <span class="code">X∈[−14,14]</span>, <span class="code">Z∈[−14,40]</span> (<span class="code">Vol=53.9 cm³</span> ea)</td>
      <td>Al 6061-T6 · 0.154 kg ea</td>
      <td>Tip turned to Ø15 mm to mate 61902-2RS1 pole bearings on Y-axis</td>
    </tr>
    <tr>
      <td><span class="code">Drive_Hanger_Bracket_1, 2</span></td>
      <td><strong>Central Drive Hanger Plates</strong></td>
      <td>2</td>
      <td><span class="code">142×18×111 mm</span> plates at <span class="code">Y=−52..−34</span> &amp; <span class="code">+52..+70</span>, <span class="code">Z=−71..+40</span></td>
      <td>Al 6061-T6 · 0.178 kg ea</td>
      <td>Captures pivot shaft, lock pin &amp; anchors internal pendulum frame</td>
    </tr>
    <tr>
      <td><span class="code">Pivot_Spherical_Hub</span></td>
      <td><strong>Pivot Spherical Hub</strong></td>
      <td>1</td>
      <td><span class="code">46.6×80×46.6 mm</span> collared sphere at <span class="code">Z=−78.3..−31.7</span> (<span class="code">Vol=37.6 cm³</span>)</td>
      <td>Al 6061-T6 · 0.102 kg</td>
      <td>Central fork holding P-15 small-end eye + Ø12 pivot shaft + Ø8 lock pin</td>
    </tr>
  </tbody>
</table>
<p style="font-size:7.3pt;color:#475569;margin:-4px 0 8px 0;"><em>*Note: In ConfigB-R(1).step the tie ring sits at Z=−55 mm aligned with the pivot hub; in our alternate equatorial CAD variant it sits at Z=0.0 mm directly below the mounting plate.</em></p>

<h3>Table 3 — Coaxial 2.5:1 Pitch Drive Train, P-15 Conrod Pendulum &amp; Ballast Cradle</h3>
<table>
  <thead>
    <tr>
      <th style="width:16%;">STEP Solid / ID</th>
      <th style="width:17%;">Component</th>
      <th style="width:6%;">Qty</th>
      <th style="width:27%;">Dimensions &amp; CAD Coordinates (mm)</th>
      <th style="width:16%;">Material &amp; Mass</th>
      <th style="width:18%;">Function &amp; Audit Notes</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><span class="code">Pitch_Drive_Mount_Plate</span></td>
      <td><strong>Pitch Motor Stator Plate</strong></td>
      <td>1</td>
      <td><span class="code">106×6×50 mm</span> plate at <span class="code">X∈[−118,−12]</span>, <span class="code">Y=300..306</span>, <span class="code">Z∈[−28,+22]</span></td>
      <td>Al 6061-T6 · ~0.08 kg</td>
      <td>Mounts pitch motor &amp; idler shaft coaxially beside +Y Pole Boss</td>
    </tr>
    <tr>
      <td><span class="code">Spur_Gear_Brass_14T</span></td>
      <td><strong>Pitch Motor Pinion (14T)</strong></td>
      <td>1</td>
      <td><span class="code">m=2.0 mm</span>, 20° PA, Ø32 tip at <span class="code">(−88, +313, 0)</span>; specify <strong>b = 12 mm</strong></td>
      <td>C36000 Brass (ASTM B16) · 0.045 kg</td>
      <td>CRITICAL: Order 12 mm face width + 85% current cap (FOS 0.97 → 1.15)</td>
    </tr>
    <tr>
      <td><span class="code">Spur_Gear_Idler_20T</span></td>
      <td><strong>Pitch Idler Gear (20T)</strong></td>
      <td>1</td>
      <td><span class="code">m=2.0 mm</span>, Ø44 tip at <span class="code">(−54.6, +313, −6.6)</span>; specify <strong>b = 12 mm</strong></td>
      <td>C36000 Brass · 0.099 kg</td>
      <td>Bridges C₁₂ = 34 mm &amp; C₂₃ = 55 mm; reverses direction cleanly</td>
    </tr>
    <tr>
      <td><span class="code">Idler_Shaft_D12_1045</span></td>
      <td><strong>Upgraded Ø12 Idler Shaft</strong></td>
      <td>1</td>
      <td>Ø12 × 22 mm cantilevered stud at <span class="code">X=−54.6, Y=306..328, Z=−6.6</span></td>
      <td>1045 CD Carbon Steel (ASTM A108) · 0.043 kg</td>
      <td>CRITICAL: Upgraded from Ø8 to Ø12 (ASME B106.1M min 10.5 mm, FOS 3.0)</td>
    </tr>
    <tr>
      <td><span class="code">Spur_Gear_Pendulum_35T</span></td>
      <td><strong>Output Bull Gear (35T)</strong></td>
      <td>1</td>
      <td><span class="code">m=2.0 mm</span>, Ø74 tip, b=12 mm at <span class="code">(0, +313, 0)</span> on polar axis</td>
      <td>C36000 Brass · 0.370 kg</td>
      <td><strong>CRITICAL: Must bolt rigidly to +Y Pole Bearing Boss</strong> (torque path to shell)</td>
    </tr>
    <tr>
      <td><span class="code">Pendulum_Pivot_Shaft</span></td>
      <td><strong>Pendulum Pivot Shaft</strong></td>
      <td>1</td>
      <td>Ø12 × 116 mm spanning <span class="code">Y=−50..+66 mm</span> at <span class="code">Z=−55 mm</span></td>
      <td>1045 CD Steel · 0.103 kg</td>
      <td>Rotates/anchors through hanger brackets &amp; spherical hub</td>
    </tr>
    <tr>
      <td><span class="code">Pendulum_Lock_Pin_D8</span></td>
      <td><strong>Pendulum Frame Lock Pin</strong></td>
      <td>1</td>
      <td>Ø8 × 130 mm pin spanning <span class="code">Y=−56..+74 mm</span> at <span class="code">Z=−42 mm</span></td>
      <td>Alloy / 1045 Steel · ~0.05 kg</td>
      <td>Locks pendulum hub solidly to Drive Hanger Brackets (prevents free flop)</td>
    </tr>
    <tr>
      <td><span class="code">Pendulum_Arm_And_Bob</span> (2 solids)</td>
      <td><strong>P-15 Forged Conrod + Plug</strong></td>
      <td>1 set</td>
      <td>290 mm OAL (<span class="code">Z=−323.5..−33.5</span>); Small eye Ø31 ID×27; Big eye Ø55.14 ID / Ø72 OD (<span class="code">L_cc=229.5</span>) + Al insert plug</td>
      <td>Forged Steel Conrod (1.50 kg) + Al 6061 Plug + Reducer Bushing</td>
      <td>Drops effective ballast CoM low inside shell; big-end plug stiffens lower mounting</td>
    </tr>
    <tr>
      <td><span class="code">Battery_Cradle_BR</span> (5 solids)</td>
      <td><strong>Lowered Dual-SLA Cradle</strong></td>
      <td>1 assy</td>
      <td><span class="code">236 × 160 mm</span> base plate (t=6 mm at <span class="code">Z=−305..−299</span>) + 4 side/clamping gussets (<span class="code">Z=−299..−200</span>)</td>
      <td>Al 6061-T6 · 0.634 kg</td>
      <td>Config B-R lowers batteries 60 mm (CoM L_i = 79.6 mm below O; +38% torque margin)</td>
    </tr>
  </tbody>
</table>

<h3>Table 4 — Inverted Yaw Reaction Wheel &amp; 3:1 Step-Up Drive Assembly</h3>
<table>
  <thead>
    <tr>
      <th style="width:16%;">STEP Solid / ID</th>
      <th style="width:17%;">Component</th>
      <th style="width:6%;">Qty</th>
      <th style="width:27%;">Dimensions &amp; CAD Coordinates (mm)</th>
      <th style="width:16%;">Material &amp; Mass</th>
      <th style="width:18%;">Function &amp; Audit Notes</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><span class="code">Flywheel_StepUp_Mount</span></td>
      <td><strong>Flywheel Pedestal &amp; Hub</strong></td>
      <td>1</td>
      <td><span class="code">90×48×102 mm</span> bridge/pedestal on deck at <span class="code">X∈[−72,+18]</span>, <span class="code">Z=+48..+150</span></td>
      <td>Al 6061-T6 · 0.339 kg</td>
      <td>Holds wheel motor (<span class="code">X=−48</span>) &amp; spindle bearings (6001-2RSH) 50 mm apart</td>
    </tr>
    <tr>
      <td><span class="code">Flywheel_Gear_36T</span></td>
      <td><strong>Step-Up Input Gear (36T)</strong></td>
      <td>1</td>
      <td><span class="code">m=2.0 mm</span>, Ø76 tip, b=10 mm, Ø8 bore at <span class="code">(−48, 0, +166)</span></td>
      <td>PA66 Nylon (ASTM D4066) / Brass · 0.045 kg</td>
      <td>36T driver on 300 RPM motor producing 3:1 speed multiplication</td>
    </tr>
    <tr>
      <td><span class="code">Flywheel_Pinion_12T</span></td>
      <td><strong>Step-Up Pinion (12T)</strong></td>
      <td>1</td>
      <td><span class="code">m=2.0 mm</span>, Ø27.6 tip, b=10 mm, Ø12 bore at <span class="code">(0, 0, +166)</span></td>
      <td>1045 CD Steel · 0.024 kg</td>
      <td>Drives vertical flywheel spindle up to <strong>900 RPM</strong> (94.2 rad/s)</td>
    </tr>
    <tr>
      <td><span class="code">Flywheel_Spindle_Shaft</span></td>
      <td><strong>Vertical Wheel Spindle</strong></td>
      <td>1</td>
      <td>Ø12 × 132 mm spanning <span class="code">Z=+80..+212 mm</span> (<span class="code">45 mm</span> upper overhang)</td>
      <td>1045 CD Steel · 0.117 kg</td>
      <td>ASME B106.1M required min 8.1 mm; Ø12 gives large bending/torsion margin</td>
    </tr>
    <tr>
      <td><span class="code">Inverted_Flywheel_Drum</span></td>
      <td><strong>Inverted Flywheel Rotor</strong></td>
      <td>1</td>
      <td>Ø240 × 42 mm drum at <span class="code">Z=+178..+220 mm</span>, 20 mm rim, 6× Ø36 vents</td>
      <td>Al 6061-T6 / Mild Steel · 2.42 kg</td>
      <td><span class="code">I_w = 0.0227–0.0259 kg·m²</span>; stores angular momentum <span class="code">H ≈ 2.14–2.44 N·m·s</span></td>
    </tr>
  </tbody>
</table>

<h3>Table 5 — Precision Bearings, Fasteners &amp; Assembly Hardware</h3>
<table>
  <thead>
    <tr>
      <th style="width:20%;">Item / STEP Ref</th>
      <th style="width:7%;">Qty</th>
      <th style="width:35%;">Exact Engineering Specification</th>
      <th style="width:38%;">Mechanical Purpose &amp; Critical Requirement</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>Pole Bearings (<span class="code">61902-2RS1</span>)</strong></td>
      <td>2</td>
      <td><span class="code">15 × 28 × 7 mm</span> sealed deep-groove ball (SKF; <span class="code">C=4.36 kN</span>, <span class="code">C₀=2.24 kN</span>, static FOS 1.79 on 0.8 ft drop)</td>
      <td>Pressed into ±Y Pole Bearing Bosses; supports entire internal pendulum chassis &amp; ±Y polar trunnion pins</td>
    </tr>
    <tr>
      <td><strong>Spindle Bearings (<span class="code">6001-2RSH</span>)</strong></td>
      <td>2</td>
      <td><span class="code">12 × 28 × 8 mm</span> sealed deep-groove ball (SKF; <span class="code">C=5.40 kN</span>, <span class="code">C₀=2.36 kN</span>, static FOS 9.3)</td>
      <td>Spaced 50 mm inside Flywheel Step-Up Mount; carries gyroscopic &amp; radial mesh loads at 900 RPM</td>
    </tr>
    <tr>
      <td><strong>Equatorial CSK Screws</strong></td>
      <td>12</td>
      <td><strong>M4 × 10/12 mm DIN 7991</strong> flat countersunk, <strong>Property Class 8.8</strong> (<span class="code">Su=800 MPa</span>, <span class="code">Sy=640 MPa</span>)</td>
      <td>Clamps Upper &amp; Lower Hemispheres to Joiner Ring (shear FOS 10.4 across 4 effective pole screws)</td>
    </tr>
    <tr>
      <td><strong>M4 Load-Spreading Washers / Inserts</strong></td>
      <td>12</td>
      <td>SS/Al washers (<span class="code">OD ≥ 9 mm, t ≥ 1.0 mm</span>) or heat-set/bonded brass inserts</td>
      <td><strong>Mandatory:</strong> Prevents 4 mm polycarbonate creep under bolt preload (lifts PC bearing FOS <span class="code">3.2 → 9.5</span>)</td>
    </tr>
    <tr>
      <td><strong>Deck, Hanger &amp; Motor Bolts</strong></td>
      <td>1 set</td>
      <td>4× M8 SHCS (Support Rods to Deck), 4× M5 (BCD 68 Flywheel), M4/M3 motor &amp; PCB nylon standoffs</td>
      <td>Vibration-locked assembly; medium-strength threadlocker (Loctite 243) on all gear grub screws</td>
    </tr>
    <tr>
      <td><strong>Structural Epoxy &amp; MPU Isolation</strong></td>
      <td>1 set</td>
      <td>2-part Al-to-PC structural epoxy + elastomeric grommets (Shore 40–50A) for IMU PCB</td>
      <td>Bonds ±Y Pole Bosses to ring; isolates MPU6050 from gear mesh vibration harmonics</td>
    </tr>
  </tbody>
</table>

<h2>Part II — Electrical, Actuation, Vision &amp; Safety Components</h2>

<h3>Table 6 — Power Storage, Protection, Regulation &amp; Rule 9 Kill-Switch Hardware</h3>
<table>
  <thead>
    <tr>
      <th style="width:17%;">Part / RefDes</th>
      <th style="width:19%;">Component</th>
      <th style="width:6%;">Qty</th>
      <th style="width:28%;">Electrical &amp; Dimensional Specification</th>
      <th style="width:30%;">Circuit Placement &amp; Role</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><span class="code">BATT1, BATT2</span> (<span class="code">Pendulum_SLA_Battery</span>)</td>
      <td><strong>SLA Batteries (12V 7.2Ah)</strong></td>
      <td>2</td>
      <td><span class="code">151 × 65 × 94 mm</span>, ~2.35 kg ea (WP7.2-12 / FP1272 class); Parallel = <strong>12.4 V / 14.4 Ah (172.8 Wh)</strong> or Series 24 V*</td>
      <td>Seated symmetrically inside <span class="code">Battery_Cradle_BR</span> at <span class="code">X=±46.5..±111.5</span>, <span class="code">Z=−299..−197</span>; dual role as power + ballast</td>
    </tr>
    <tr>
      <td><span class="code">K1</span> (<span class="code">Rule9_RF_EStop_Module</span>)</td>
      <td><strong>Rule 9 RF E-Stop Relay &amp; 433 MHz RX/TX</strong></td>
      <td>1 set</td>
      <td><span class="code">80 × 70 × 3 mm</span> PCB + <span class="code">48 mm</span> whip antenna; 30 A SPDT power relay; <strong>16.8 ms cut time</strong>; handheld RF TX</td>
      <td>High-side wired in series on <span class="code">12.4V_SW</span> between <span class="code">F1</span> fuse &amp; both BTS7960 <span class="code">VCC</span> rails (<span class="code">X=−155, Z=+54</span>)</td>
    </tr>
    <tr>
      <td><span class="code">F1</span> (PCB-A)</td>
      <td><strong>Main Inline Blade Fuse</strong></td>
      <td>1</td>
      <td><span class="code">20 A</span> (12 V parallel) or <span class="code">30 A</span> (24 V series), automotive ATO/ATC fuse + heavy holder</td>
      <td>Primary short-circuit protection directly off combined battery positive bus (17.8 A peak load)</td>
    </tr>
    <tr>
      <td><span class="code">U1</span> (PCB-A)</td>
      <td><strong>5 V Step-Down Buck Converter</strong></td>
      <td>1</td>
      <td><span class="code">MP1584</span> (12 V bus) / <span class="code">LM2596HV</span> (if 24 V bus) → regulated <strong>5.0 V / 3.0 A</strong> (&gt;6.5 W continuous)</td>
      <td>Wired <em>upstream</em> of E-Stop relay so logic MCU &amp; RPi stay alive to log telemetry during E-Stop cut</td>
    </tr>
    <tr>
      <td><span class="code">C1–C3, D1</span> (PCB-A)</td>
      <td><strong>Bus Bulk Caps &amp; Flyback Diode</strong></td>
      <td>4</td>
      <td>2× <span class="code">470 µF 25V</span> (input), 1× <span class="code">100 µF 10V</span> (5V out), 1× <span class="code">1N5402</span> relay coil suppression diode</td>
      <td>Absorbs SLA sag transients &amp; relay turn-off inductive spikes</td>
    </tr>
  </tbody>
</table>

<h3>Table 7 — Geared Motors &amp; H-Bridge Power Drivers</h3>
<table>
  <thead>
    <tr>
      <th style="width:17%;">Part / RefDes</th>
      <th style="width:19%;">Component</th>
      <th style="width:6%;">Qty</th>
      <th style="width:28%;">Electrical &amp; Torque Specification</th>
      <th style="width:30%;">Location &amp; Firmware Limits</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><span class="code">Johnson_DC_Motor</span> (Pitch)</td>
      <td><strong>Johnson 12V Geared Motor (Pitch)</strong></td>
      <td>1</td>
      <td>Ø37 × 102 mm, Ø8×26 shaft; <strong>100 RPM class</strong>, rated ~1.03 N·m, stall ~6.0 N·m (<span class="code">9.0 A</span> stall, <span class="code">Kt≈0.667 N·m/A</span>)</td>
      <td>Horizontal on <span class="code">Pitch_Drive_Mount_Plate</span> (<span class="code">Y=197..325, Z=0</span>); <strong>bench-test Ts ≥ 5.5 N·m</strong> before locking</td>
    </tr>
    <tr>
      <td><span class="code">Flywheel_Johnson_DC_Motor</span></td>
      <td><strong>Johnson 12V Geared Motor (Wheel)</strong></td>
      <td>1</td>
      <td>Ø37 × 102 mm, Ø8×26 shaft; <strong>300 RPM class</strong>, rated ~0.5–0.7 N·m, stall ~1.8 N·m (<span class="code">12.0 A</span> stall)</td>
      <td>Vertical inside <span class="code">Flywheel_StepUp_Mount</span> at <span class="code">(−48, 0, +50..178)</span></td>
    </tr>
    <tr>
      <td><span class="code">BTS7960_Motor_Driver_1, 2</span></td>
      <td><strong>BTS7960 43A H-Bridge Modules</strong></td>
      <td>2</td>
      <td>Dual Infineon BTN7960 half-bridges per unit (43 A peak, 6–27 V/45 V, <span class="code">50×50×32 mm</span> heatsink, PWM/DIR + IS + FB)</td>
      <td>Mounted on deck (<span class="code">−125,−120</span>) &amp; (<span class="code">+140,−120</span>); fed by <span class="code">12.4V_SW</span> via E-Stop relay</td>
    </tr>
    <tr>
      <td><span class="code">R1–R2, C1–C8</span> (PCB-B)</td>
      <td><strong>Current-Sense &amp; Driver Filters</strong></td>
      <td>10</td>
      <td>2× <span class="code">1 mΩ 1%</span> shunts (<span class="code">IS</span>), 4× <span class="code">100 nF 25V</span> ceramic, 4× <span class="code">220 µF 25V</span> bulk caps (+ optional 4700 µF)</td>
      <td>Feeds ESP32 ADC (<span class="code">GPIO34/35</span>) to enforce <strong>85% pitch current cap (7.65 A)</strong></td>
    </tr>
  </tbody>
</table>

<h3>Table 8 — Vision Camera, Edge Computer, MCU Controller &amp; Sensors</h3>
<table>
  <thead>
    <tr>
      <th style="width:17%;">Part / RefDes</th>
      <th style="width:19%;">Component</th>
      <th style="width:6%;">Qty</th>
      <th style="width:28%;">Specification &amp; Interfaces</th>
      <th style="width:30%;">Role in Autonomous Control Stack</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><span class="code">USB_WideAngle_Camera</span></td>
      <td><strong>USB Wide-Angle Webcamera</strong></td>
      <td>1</td>
      <td><span class="code">36×18×32 mm</span> + Ø24×16 lens, UVC USB 2.0 Type-A, ≥110° FOV, 30 fps (deck <span class="code">Z=+52..+84</span>)*</td>
      <td>Captures track boundaries, cones, ramps &amp; pendulum-gate timing directly through clear shell</td>
    </tr>
    <tr>
      <td><span class="code">Raspberry_Pi_3B_Plus</span></td>
      <td><strong>Raspberry Pi 3B+ SBC</strong></td>
      <td>1</td>
      <td><span class="code">85×56×18 mm</span>, 1.4 GHz ARMv8, 1 GB RAM, 5 V powered, USB-A cam + UART (<span class="code">GPIO14/15</span>)</td>
      <td>Runs <strong>20 Hz vision &amp; path planner</strong> (computes <span class="code">u_cmd</span> &amp; heading <span class="code">Δψ</span>, predicts gate 7 s ahead)</td>
    </tr>
    <tr>
      <td><span class="code">ESP32_MPU6050_PCB</span></td>
      <td><strong>ESP32-WROOM-32 + MPU6050 IMU</strong></td>
      <td>1</td>
      <td><span class="code">85×70×3 mm</span> PCB (<span class="code">+157.5, 0, +54</span>); 3.3 V MCU + I2C IMU (<span class="code">0x68</span>, GPIO21/22) + ADC/PWM</td>
      <td>Executes <strong>1 kHz inner pitch PD + speed PI + yaw PID</strong>, IMU fusion, and current limits</td>
    </tr>
    <tr>
      <td><span class="code">U3, R1–R7, C1–C7</span> (PCB-C/D)</td>
      <td><strong>Level Shifter &amp; Signal Passives</strong></td>
      <td>1 set</td>
      <td>1× <span class="code">TXS0108E</span> (3.3V↔5V UART), 4× <span class="code">4.7 kΩ</span> I2C, 1× <span class="code">10 kΩ</span> EN, <span class="code">100k:10k</span> V_bat divider, USB ESD array</td>
      <td>Protects 3.3 V ESP32 GPIOs from Pi 5 V UART &amp; scales battery pack voltage to ADC (<span class="code">GPIO32</span>)</td>
    </tr>
  </tbody>
</table>
<p style="font-size:7.3pt;color:#991b1b;margin:-4px 0 8px 0;"><em>*Camera Mounting Alignment Note: ConfigB-R(1).step currently places the USB camera body at Y=+185..+219 oriented along +Y (the polar axle). On assembly, rotate/mount the camera bracket on the deck facing +X (rolling travel direction) with unobstructed view past the vertical flywheel mount!</em></p>

<h3>Table 9 — Wiring Harness &amp; Interconnects</h3>
<table>
  <thead>
    <tr>
      <th style="width:16%;">Cable ID</th>
      <th style="width:24%;">Route (From → To)</th>
      <th style="width:16%;">Conductors &amp; Gauge</th>
      <th style="width:20%;">Connector Type</th>
      <th style="width:24%;">Signals Carried</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><span class="code">BAT-MAIN / CA1</span></td>
      <td>SLA Pack → PCB-A (Fuse+Relay) → PCB-B (J4)</td>
      <td>2–4 wires · <strong>10 AWG</strong> silicone</td>
      <td>Amass XT60 / 4-pin JST-VH</td>
      <td>Unfused Bat ±; Switched <span class="code">12.4V_SW</span> (max 17.8 A) &amp; Star GND</td>
    </tr>
    <tr>
      <td><span class="code">CA8 / CA9</span></td>
      <td>PCB-B (J1, J2) → Pitch &amp; Wheel Motors</td>
      <td>2× 2 wires · <strong>10 AWG</strong> silicone</td>
      <td>2-pin JST-VH / Fork lugs</td>
      <td>Bidirectional PWM <span class="code">M+ / M−</span> (service loop clears pendulum)</td>
    </tr>
    <tr>
      <td><span class="code">CA2</span></td>
      <td>PCB-A Buck (J4) → RPi 3B+ &amp; PCB-C</td>
      <td>2 wires · <strong>14 AWG</strong></td>
      <td>2-pin header / Pi pins 2,4,6</td>
      <td>Regulated <span class="code">5.0 V</span> Logic Rail (≤ 3 A) &amp; Common GND</td>
    </tr>
    <tr>
      <td><span class="code">CA3–CA7</span></td>
      <td>ESP32 ↔ BTS7960, IMU, Pi UART, RF, V_bat</td>
      <td>2–9 wires · <strong>22 AWG</strong> stranded</td>
      <td>2.54 mm headers, JST-PH, USB-A</td>
      <td>PWM×2, DIR×2, IS×2, FB×2, I2C, UART, E-Stop (<span class="code">GPIO27</span>), Cam USB</td>
    </tr>
  </tbody>
</table>

<h2>Part III — Exact Energy Transmission, Vision Control &amp; Kill-Switch Mechanisms</h2>

<div class="diagram-box">
  <svg width="100%" viewBox="0 0 740 250" xmlns="http://www.w3.org/2000/svg" style="font-family:Arial,sans-serif;">
    <defs>
      <marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
        <path d="M 0 1 L 10 5 L 0 9 z" fill="#1e40af"/>
      </marker>
      <marker id="arrRed" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
        <path d="M 0 1 L 10 5 L 0 9 z" fill="#dc2626"/>
      </marker>
      <marker id="arrGrn" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
        <path d="M 0 1 L 10 5 L 0 9 z" fill="#15803d"/>
      </marker>
    </defs>

    <!-- Background Zone Headers -->
    <rect x="6" y="6" width="728" height="108" rx="6" fill="#eff6ff" stroke="#bfdbfe"/>
    <text x="16" y="21" font-size="10" font-weight="bold" fill="#1e3a8a">A. ELECTRICAL &amp; MECHANICAL ENERGY TRANSMISSION CHAIN</text>

    <rect x="6" y="122" width="728" height="122" rx="6" fill="#f0fdf4" stroke="#bbf7d0"/>
    <text x="16" y="137" font-size="10" font-weight="bold" fill="#166534">B. AUTONOMOUS VISION CONTROL LOOP &amp; HARDWARE RULE-9 KILL SWITCH PATH</text>

    <!-- Energy Row Boxes -->
    <rect x="16" y="32" width="110" height="70" rx="5" fill="#1e293b" stroke="#0f172a"/>
    <text x="71" y="51" text-anchor="middle" font-size="9.5" font-weight="bold" fill="#f8fafc">2× 12V 7.2Ah SLA</text>
    <text x="71" y="64" text-anchor="middle" font-size="8" fill="#cbd5e1">12.4V / 172.8 Wh</text>
    <text x="71" y="76" text-anchor="middle" font-size="8" fill="#93c5fd">In Lowered Cradle</text>
    <text x="71" y="88" text-anchor="middle" font-size="7.5" fill="#94a3b8">(Also Gravity Ballast)</text>

    <rect x="148" y="32" width="108" height="70" rx="5" fill="#fef2f2" stroke="#dc2626" stroke-width="1.8"/>
    <text x="202" y="50" text-anchor="middle" font-size="9" font-weight="bold" fill="#991b1b">Fuse F1 + Rule 9</text>
    <text x="202" y="63" text-anchor="middle" font-size="8" font-weight="bold" fill="#dc2626">RF E-STOP RELAY</text>
    <text x="202" y="76" text-anchor="middle" font-size="8" fill="#450a0a">16.8 ms High-Side</text>
    <text x="202" y="88" text-anchor="middle" font-size="7.5" fill="#7f1d1d">Cuts 12.4V_SW Bus</text>

    <rect x="278" y="32" width="106" height="70" rx="5" fill="#ffffff" stroke="#2563eb"/>
    <text x="331" y="50" text-anchor="middle" font-size="9" font-weight="bold" fill="#1e3a8a">Dual BTS7960</text>
    <text x="331" y="63" text-anchor="middle" font-size="8" fill="#334155">43A H-Bridges</text>
    <text x="331" y="76" text-anchor="middle" font-size="8" fill="#1d4ed8">85% I-Limit (7.65A)</text>
    <text x="331" y="88" text-anchor="middle" font-size="7.5" fill="#475569">PWM/DIR + IS Sense</text>

    <!-- Pitch Path -->
    <rect x="408" y="26" width="152" height="36" rx="4" fill="#ffffff" stroke="#0284c7"/>
    <text x="484" y="41" text-anchor="middle" font-size="8.5" font-weight="bold" fill="#0369a1">Pitch: Motor → 14T–20T–35T</text>
    <text x="484" y="53" text-anchor="middle" font-size="7.8" fill="#334155">2.5:1 @ +Y Boss → Tilts Pendulum</text>

    <!-- Yaw Path -->
    <rect x="408" y="68" width="152" height="36" rx="4" fill="#ffffff" stroke="#0284c7"/>
    <text x="484" y="83" text-anchor="middle" font-size="8.5" font-weight="bold" fill="#0369a1">Yaw: Motor → 36T/12T (3:1)</text>
    <text x="484" y="95" text-anchor="middle" font-size="7.8" fill="#334155">Ø240mm Drum @ 900 RPM (τ_z)</text>

    <rect x="582" y="32" width="140" height="70" rx="5" fill="#0f172a" stroke="#1e40af"/>
    <text x="652" y="51" text-anchor="middle" font-size="9.5" font-weight="bold" fill="#38bdf8">Ø700 mm PC Shell</text>
    <text x="652" y="65" text-anchor="middle" font-size="8" fill="#e2e8f0">Rolling: m_i·g·L_i·sinθ</text>
    <text x="652" y="78" text-anchor="middle" font-size="8" fill="#e2e8f0">Steering: −I_w·α_w Yaw</text>
    <text x="652" y="90" text-anchor="middle" font-size="7.5" fill="#94a3b8">Floor Traction Patch</text>

    <!-- Energy Arrows -->
    <line x1="126" y1="67" x2="146" y2="67" stroke="#dc2626" stroke-width="2" marker-end="url(#arrRed)"/>
    <line x1="256" y1="67" x2="276" y2="67" stroke="#dc2626" stroke-width="2" marker-end="url(#arrRed)"/>
    <line x1="384" y1="50" x2="406" y2="44" stroke="#1e40af" stroke-width="1.8" marker-end="url(#arr)"/>
    <line x1="384" y1="80" x2="406" y2="86" stroke="#1e40af" stroke-width="1.8" marker-end="url(#arr)"/>
    <line x1="560" y1="44" x2="580" y2="54" stroke="#1e40af" stroke-width="1.8" marker-end="url(#arr)"/>
    <line x1="560" y1="86" x2="580" y2="76" stroke="#1e40af" stroke-width="1.8" marker-end="url(#arr)"/>

    <!-- Control Row Boxes -->
    <rect x="16" y="148" width="114" height="58" rx="5" fill="#ffffff" stroke="#15803d"/>
    <text x="73" y="166" text-anchor="middle" font-size="9" font-weight="bold" fill="#166534">USB Wide-Angle Cam</text>
    <text x="73" y="179" text-anchor="middle" font-size="8" fill="#334155">Through Clear Shell</text>
    <text x="73" y="191" text-anchor="middle" font-size="7.5" fill="#475569">30 fps USB 2.0 UVC</text>

    <rect x="150" y="148" width="148" height="58" rx="5" fill="#ffffff" stroke="#15803d"/>
    <text x="224" y="166" text-anchor="middle" font-size="9" font-weight="bold" fill="#166534">Raspberry Pi 3B+ (20 Hz)</text>
    <text x="224" y="179" text-anchor="middle" font-size="8" fill="#334155">Cones, Ramps, Gate 7s Pred.</text>
    <text x="224" y="191" text-anchor="middle" font-size="7.5" fill="#158034">Outputs u_cmd &amp; Δψ (UART)</text>

    <rect x="318" y="148" width="116" height="58" rx="5" fill="#fefce8" stroke="#ca8a04"/>
    <text x="376" y="165" text-anchor="middle" font-size="8.5" font-weight="bold" fill="#854d0e">TXS0108E + 5V Buck</text>
    <text x="376" y="178" text-anchor="middle" font-size="7.8" fill="#334155">5V ↔ 3.3V Level Shift</text>
    <text x="376" y="191" text-anchor="middle" font-size="7.5" fill="#713f12">Pre-Relay 5.0V Rail</text>

    <rect x="454" y="148" width="150" height="58" rx="5" fill="#ffffff" stroke="#15803d" stroke-width="1.6"/>
    <text x="529" y="165" text-anchor="middle" font-size="9" font-weight="bold" fill="#166534">ESP32 + MPU6050 (1 kHz)</text>
    <text x="529" y="178" text-anchor="middle" font-size="8" fill="#334155">Speed PI + Pitch PD + Yaw</text>
    <text x="529" y="191" text-anchor="middle" font-size="7.5" fill="#b91c1c">GPIO27 E-Stop + IS ADC</text>

    <rect x="622" y="148" width="100" height="58" rx="5" fill="#fee2e2" stroke="#dc2626"/>
    <text x="672" y="166" text-anchor="middle" font-size="8.5" font-weight="bold" fill="#991b1b">433 MHz Handheld</text>
    <text x="672" y="179" text-anchor="middle" font-size="8" fill="#7f1d1d">Judge RF Kill TX</text>
    <text x="672" y="191" text-anchor="middle" font-size="7.5" fill="#991b1b">Drops K1 in 16.8ms</text>

    <!-- Control Arrows -->
    <line x1="130" y1="177" x2="148" y2="177" stroke="#15803d" stroke-width="1.8" marker-end="url(#arrGrn)"/>
    <line x1="298" y1="177" x2="316" y2="177" stroke="#15803d" stroke-width="1.8" marker-end="url(#arrGrn)"/>
    <line x1="434" y1="177" x2="452" y2="177" stroke="#15803d" stroke-width="1.8" marker-end="url(#arrGrn)"/>
    <path d="M 529 148 L 529 116 L 331 116 L 331 104" fill="none" stroke="#15803d" stroke-width="1.6" marker-end="url(#arrGrn)"/>
    <!-- Clean corridor routing for RF TX -> ESP32 GPIO27 & -> K1 Relay without crossing any boxes -->
    <path d="M 672 206 L 672 222 L 535 222 L 535 208" fill="none" stroke="#dc2626" stroke-width="1.5" stroke-dasharray="3,2" marker-end="url(#arrRed)"/>
    <path d="M 613 222 L 613 118 L 202 118 L 202 104" fill="none" stroke="#dc2626" stroke-width="1.7" stroke-dasharray="4,2" marker-end="url(#arrRed)"/>
    <text x="370" y="238" text-anchor="middle" font-size="7.5" font-weight="bold" fill="#991b1b">Dual Safety Action: RF TX Opens K1 High-Side Relay (16.8 ms) AND Signals ESP32 GPIO27 Low to Zero PWM</text>
  </svg>
  <div class="diagram-caption">Figure 1 — Integrated Energy Transmission Path (Config B-R Coaxial Pitch + Reaction Wheel) and Dual-Rate Vision Control / Kill-Switch Topology.</div>
</div>

<h3>1. How Mechanical &amp; Electrical Energy Transmits Through the Robot</h3>
<ol>
  <li><strong>Electrical Bus &amp; Dual-Role Ballast:</strong> Two <span class="code">12 V 7.2 Ah SLA</span> batteries bolted inside <span class="code">Battery_Cradle_BR</span> (<span class="code">Z = −299..−197 mm</span>) supply the <span class="code">12.4 V / 172.8 Wh</span> bus through the <span class="code">20 A</span> fuse and <span class="code">Rule 9</span> E-Stop contactor into both <span class="code">BTS7960</span> H-bridges. Simultaneously, their 4.70 kg mass plus the 1.50 kg P-15 forged conrod lowers the internal assembly CoM to <strong>79.6 mm below sphere center <em>O</em></strong>.</li>
  <li><strong>Forward Rolling Energy Path (Pitch Mechanism):</strong>
    <ul>
      <li>The internal pendulum assembly (<span class="code">Pendulum_Arm_And_Bob</span> + <span class="code">Battery_Cradle_BR</span> + <span class="code">Main_Mounting_Plate</span> + drive hangers) is <strong>locked into one rigid unit</strong> around <span class="code">Pendulum_Pivot_Shaft</span> by <span class="code">Pendulum_Lock_Pin_D8</span>, and suspended concentrically inside the shell on <span class="code">±Y Polar_Pitch_Trunnions</span> riding in <span class="code">61902-2RS1</span> pole bearings (<span class="code">Y = ±334 mm</span>).</li>
      <li><span class="code">BTS7960 #1</span> modulates voltage to the pitch <span class="code">Johnson 12V motor</span>. Motor shaft torque enters the <strong>coaxial 2.5:1 gear train</strong> (<span class="code">14T → 20T → 35T</span>, <span class="code">m = 2.0 mm</span>, <span class="code">η = 0.92</span>) anchored at <span class="code">Y = +313 mm</span>.</li>
      <li>Because the <strong>35T output gear is bolted rigidly to <span class="code">Pole_Bearing_Boss_PosY</span> (shell equator)</strong> while the motor stator reacts against the internal frame, energizing the motor forces the heavy internal pendulum forward by tilt angle <em>θ</em>. Displacing the internal CoM ahead of the vertical line applies gravitational forward rolling torque <strong>τ = m<sub>i</sub>·g·L<sub>i</sub>·sin(θ)</strong> (up to 13.3 N·m max, limited to <strong>11.73 N·m</strong> at the 85% current cap) directly to the polycarbonate shell's floor traction patch, climbing 0.4 ft steps, 0.8 ft (6.96°) ramps, and 7.35° seesaws.</li>
    </ul>
  </li>
  <li><strong>Yaw Steering Energy Path (Inverted Reaction Flywheel):</strong>
    <ul>
      <li><span class="code">BTS7960 #2</span> energizes the vertical wheel motor (<span class="code">X = −48 mm</span>), stepping speed up <strong>3:1</strong> (<span class="code">36T → 12T</span>) into <span class="code">Flywheel_Spindle_Shaft</span> (supported by <span class="code">2× 6001-2RSH</span> bearings) to spin the <span class="code">Ø240 × 42 mm</span> flywheel up to <strong>900 RPM</strong> (94.2 rad/s).</li>
      <li>Accelerating or braking the rotor creates an equal-and-opposite <strong>yaw reaction torque τ<sub>z</sub> = −I<sub>w</sub>·α<sub>w</sub></strong> (0.552 N·m available vs 0.16 N·m drilling friction breakaway), pivoting the sphere around vertical Z to negotiate slalom cones and recenter at gates.</li>
    </ul>
  </li>
</ol>

<h3>2. USB Webcamera Vision Pipeline &amp; Dual-Rate Microcontroller Control</h3>
<ul>
  <li><strong>Visual Perception (30 fps USB → RPi 3B+ @ 20 Hz):</strong> Mounted forward-looking through the optically clear polycarbonate shell, the <span class="code">USB_WideAngle_Camera</span> streams UVC frames to <span class="code">Raspberry Pi 3B+</span>. Every 50 ms (20 Hz), the Pi runs lane/cone detection, ramp/drop identification, and swings-ahead timing for the wrecking-ball pendulum gate (predicting gate crossing ~7 s ahead), generating speed-adaptive look-ahead setpoints (<span class="code">La = 0.6 + 0.6·u</span> m): desired forward speed <span class="code">u_cmd</span> and heading error <span class="code">Δψ</span>.</li>
  <li><strong>Isolated Logic Link (TXS0108E):</strong> The Pi transmits UART packets (<span class="code">GPIO14/15</span>, 5 V) across the <span class="code">TXS0108E</span> level shifter to <span class="code">ESP32-WROOM-32</span> (<span class="code">GPIO1/3</span>, 3.3 V) so ESP32 pins never see &gt;3.6 V.</li>
  <li><strong>Real-Time Inner Control (ESP32 + MPU6050 @ 1 kHz):</strong> Every 1 ms, ESP32 fuses <span class="code">MPU6050</span> I2C pitch/roll/yaw rates, executes the <strong>outer speed PI loop</strong> (<span class="code">K_v = 0.9 rad·s/m, K_i = 0.3 rad/m</span> + slope feedforward), <strong>inner pitch PD loop</strong> (<span class="code">K_p = 120 N·m/rad, K_d = 25 N·m·s/rad</span> + gravity comp + <span class="code">0.5 N·m/ms</span> rate cap), and <strong>heading/yaw loop</strong> (<span class="code">K_h = 2.0 s⁻¹</span>, <span class="code">K_r = 5 s⁻¹</span>), while clamping motor PWM via <span class="code">1 mΩ</span> current sense (<span class="code">7.65 A</span> cap) before outputting <span class="code">PWM/DIR</span> to both BTS7960s.</li>
</ul>

<h3>3. Rule 9 Kill-Switch Embedding &amp; Complete Trigger Matrix</h3>
<p><strong>Physical &amp; Electrical Embedding:</strong> The <span class="code">Rule9_RF_EStop_Module</span> (<span class="code">K1</span>, 30 A SPDT power relay + 433 MHz RF receiver) sits directly on the high-current motor power trunk (<strong>PCB-A net <span class="code">N$3 → K1(30/87) → N$4</span></strong>) immediately after the <span class="code">20 A</span> fuse and <em>before</em> both <span class="code">BTS7960 VCC</span> terminals. Crucially, the <span class="code">5 V</span> buck converter (<span class="code">U1</span>) taps battery power <em>upstream</em> of <span class="code">K1</span> so opening the kill switch physically removes all drive energy from the motors within <strong>16.8 ms</strong> while keeping Pi + ESP32 alive to zero PWM via <span class="code">GPIO27</span> feedback.</p>

<h3>Table 10 — Rule 9 Kill-Switch Trigger &amp; Fault Protection Matrix</h3>
<table>
  <thead>
    <tr>
      <th style="width:20%;">Kill-Switch Layer</th>
      <th style="width:26%;">Trigger Condition / Basis</th>
      <th style="width:28%;">Action Executed</th>
      <th style="width:26%;">Response Time &amp; Safe State</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>1. Hardware RF Manual E-Stop (Rule 9 Mandatory)</strong></td>
      <td>Operator / competition judge presses handheld <span class="code">433 MHz</span> RF kill button</td>
      <td>Receiver drops relay coil <span class="code">K1</span> (clamped by <span class="code">1N5402</span>); physically opens <span class="code">12.4V_SW</span> + pulls <span class="code">GPIO27 LOW</span></td>
      <td><strong>16.8 ms</strong> hardware cut (&lt;20 ms limit); motors open-circuit coast; sphere coasts smoothly via <span class="code">C_rr = 0.025</span></td>
    </tr>
    <tr>
      <td><strong>2. Hardware Failsafe / Link Loss</strong></td>
      <td>Loss of 433 MHz enable carrier, RF module wire disconnect, or <span class="code">F1</span> (&gt;20 A) fuse trip</td>
      <td>Active-held relay de-energizes to Normally-Open break; fuse blows on dead short</td>
      <td><strong>&lt;20 ms</strong> passive drop; zero possibility of runaway motor drive if MCU locks up</td>
    </tr>
    <tr>
      <td><strong>3. Driver Over-Current / Thermal Fault</strong></td>
      <td><span class="code">BTS7960 FB</span> pin (<span class="code">GPIO25/26</span>) goes LOW or <span class="code">IS</span> exceeds <span class="code">7.65 A</span> (85% pitch) / <span class="code">10.8 A</span> (wheel)</td>
      <td>ESP32 clamps PWM torque command to protect brass gear teeth (FOS 1.15) or zeroes both bridges</td>
      <td><strong>1 ms</strong> (1 kHz loop); prevents brass tooth fatigue &amp; BTS7960 thermal shutdown</td>
    </tr>
    <tr>
      <td><strong>4. Comms, Voltage &amp; Over-Tilt Watchdog</strong></td>
      <td>Pi↔ESP32 UART timeout (&gt;250 ms), <span class="code">V_bat</span> sag below 10.8 V (<span class="code">GPIO32</span>), or pendulum <span class="code">|θ| &gt; 80°</span></td>
      <td>Firmware enters latched Safe-Coast (<span class="code">RP_IN=LP_IN=LOW</span>) until fault clears / power-cycled</td>
      <td><strong>1–250 ms</strong>; prevents SLA deep-discharge damage &amp; internal harness wind-up</td>
    </tr>
  </tbody>
</table>

</body>
</html>
"""

HTML(string=HTML_CONTENT).write_pdf(str(OUT_PDF))
print("Wrote PDF:", OUT_PDF)
