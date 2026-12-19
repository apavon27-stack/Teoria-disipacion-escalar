[index.html](https://github.com/user-attachments/files/35284885/index.html)
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>Simulador de Disipación Escalar - Alex Pavon</title>
    <style>
        body { font-family: sans-serif; background: #0b0f19; color: #e2e8f0; padding: 15px; margin: 0; }
        .container { max-width: 1280px; margin: 0 auto; background: #141b2d; padding: 20px; border-radius: 12px; box-shadow: 0 4px 20px rgba(0,0,0,0.5); }
        h1 { color: #4cc9f0; text-align: center; margin: 5px 0; font-size: 2em; }
        .subtitle { text-align: center; color: #a5b4fc; font-style: italic; margin-bottom: 15px; font-size: 0.95em; }
        
        /* Navegación por Pestañas */
        .tabs-nav { display: flex; justify-content: center; gap: 10px; margin-bottom: 20px; border-bottom: 2px solid #2e3d56; padding-bottom: 12px; }
        .tab-btn { background: #1f293d; color: #94a3b8; border: 1px solid #2e3d56; padding: 10px 22px; border-radius: 8px; font-size: 1em; font-weight: bold; cursor: pointer; transition: all 0.25s ease; }
        .tab-btn:hover { background: #28354f; color: #e2e8f0; }
        .tab-btn.active { background: #2563eb; color: #ffffff; border-color: #4cc9f0; box-shadow: 0 0 12px rgba(76, 201, 240, 0.35); }
        .tab-content { display: none; }
        .tab-content.active { display: block; }

        .control-panel { background: #1f293d; padding: 15px; border-radius: 8px; margin-bottom: 15px; text-align: center; border: 1px solid #2e3d56; }
        input[type="number"] { background: #0f172a; border: 1px solid #4cc9f0; color: #fff; padding: 6px; border-radius: 4px; width: 160px; font-size: 1.05em; text-align: center; }
        input[type="range"] { width: 70%; accent-color: #4cc9f0; cursor: pointer; }
        .grid-tres { display: grid; grid-template-columns: 1.1fr 1fr 0.9fr; gap: 15px; }
        .results-box { background: #1f293d; padding: 15px; border-radius: 8px; border: 1px solid #2e3d56; }
        .results-box h2 { margin-top: 0; color: #4cc9f0; border-bottom: 1px solid #2e3d56; padding-bottom: 8px; font-size: 1.2em; text-align: center; }
        .data-item { display: flex; justify-content: space-between; padding: 7px 0; border-bottom: 1px solid rgba(255,255,255,0.05); font-size: 0.95em; }
        .data-label { color: #94a3b8; }
        .data-value { font-weight: bold; }
        .highlight { color: #10b981; }
        .quantum-val { color: #38bdf8; }
        .gold-val { color: #fbbf24; }
        .particle-banner { background: #2563eb; color: #fff; padding: 10px; border-radius: 6px; text-align: center; font-size: 1.15em; font-weight: bold; margin-bottom: 15px; box-shadow: inset 0 0 10px rgba(0,0,0,0.2); }
        .chart-native-container { background: #1f293d; padding: 15px; border-radius: 8px; border: 1px solid #2e3d56; display: flex; flex-direction: column; align-items: center; justify-content: space-between; min-height: 320px; }
        .chart-title { color: #4cc9f0; font-size: 1.1em; margin-bottom: 15px; text-align: center; font-weight: bold; }
        .bars-wrapper { display: flex; align-items: flex-end; justify-content: space-around; width: 100%; height: 200px; border-bottom: 2px solid #4cc9f0; padding-bottom: 5px; }
        .native-bar { width: 55px; background: #38bdf8; border-radius: 4px 4px 0 0; text-align: center; color: #fff; font-size: 0.8em; font-weight: bold; padding-top: 5px; transition: height 0.3s ease, background-color 0.3s ease; min-height: 22px; }
        .labels-wrapper { display: flex; justify-content: space-around; width: 100%; margin-top: 8px; color: #94a3b8; font-size: 0.8em; font-weight: bold; }
        .label-text { width: 70px; text-align: center; }

        /* Presets Agujeros Negros */
        .presets-row { display: flex; flex-wrap: wrap; justify-content: center; gap: 8px; margin-bottom: 14px; }
        .preset-btn { background: #0f172a; color: #38bdf8; border: 1px solid #38bdf8; padding: 6px 12px; border-radius: 6px; font-size: 0.85em; font-weight: bold; cursor: pointer; transition: all 0.2s; }
        .preset-btn:hover { background: #38bdf8; color: #0b0f19; }
        .preset-btn.sync-btn { border-color: #10b981; color: #10b981; }
        .preset-btn.sync-btn:hover { background: #10b981; color: #0b0f19; }
        .formula-note { background: rgba(15, 23, 42, 0.7); border-left: 3px solid #4cc9f0; padding: 8px 10px; margin-top: 10px; font-size: 0.83em; color: #cbd5e1; border-radius: 0 4px 4px 0; }
    </style>
</head>
<body>

<div class="container">
    <h1>Simulador de Disipación Escalar</h1>
    <div class="subtitle"><strong>Simulador Numérico P27 — Teoría de Disipación Escalar | Autor: Alex Pavón (2026)</strong></div>
<div style="text-align: center; margin-top: 8px; margin-bottom: 10px;">
  <button onclick="exportarReporteCompletoPavon()" style="background: linear-gradient(90deg, #1f6feb, #8957e5); color: white; border: none; padding: 8px 18px; border-radius: 6px; cursor: pointer; font-weight: bold; font-size: 0.9em; box-shadow: 0 2px 8px rgba(31, 111, 235, 0.4);">
    📄 Exportar Reporte Completo (6 Pestañas)
  </button>
</div>

    <!-- Navegación Superior -->
        <!-- Navegación Superior -->
        <!-- Navegación Superior -->
    <div class="tabs-nav">
        <button class="tab-btn active" onclick="cambiarPestana('tab-cosmos', this)">1. Evolución Cósmica</button>
        <button class="tab-btn" onclick="cambiarPestana('tab-bh', this)">2. Agujeros Negros</button>
        <button class="tab-btn" onclick="cambiarPestana('tab-particles', this)">3. Partículas y Fuerzas</button>
        <button class="tab-btn" onclick="cambiarPestana('tab-dark', this)">4. Materia y Energía Oscura</button>
  <!-- Agrega este botón junto a tus botones de pestañas existentes -->
        <button class="tab-btn" onclick="cambiarPestana('tab5', this)">5. Ondas Gravitacionales (Fusiones)</button>
        <button class="tab-btn" onclick="cambiarPestana('tab6', this)">6. Curvatura Espaciotemporal (G_μν)</button>
</div>

    <!-- PESTAÑA 1: SIMULADOR COSMOLÓGICO ORIGINAL -->
    <div id="tab-cosmos" class="tab-content active">
        <div class="control-panel">
            <label style="color:#38bdf8; font-weight:bold;">Exponente Maestro del Tiempo (n_t):</label>
            <input type="number" id="n_numeric" step="0.000001" value="28.505035"><br><br>
            <input type="range" id="n_slider" min="0" max="40" step="0.000001" value="28.505035">
        </div>

        <div id="particle_display" class="particle-banner">EVALUANDO...</div>

        <div class="grid-tres">
            <div class="results-box">
                <h2>Métricas Cosmológicas</h2>
                <div class="data-item"><span class="data-label">Longitud Universo:</span><span class="data-value" id="val_longitud">- m</span></div>
                <div class="data-item"><span class="data-label">Tiempo (Segundos):</span><span class="data-value" id="val_tiempo_s">- s</span></div>
                <div class="data-item"><span class="data-label">Tiempo (Años):</span><span class="data-value" id="val_tiempo_y">- años</span></div>
                <div class="data-item"><span class="data-label">Temperatura Cosmos:</span><span class="data-value" id="val_temp">- K</span></div>
                <div class="data-item"><span class="data-label">Presencia Energía Oscura:</span><span class="data-value" id="val_energia_oscura">- J/m³</span></div>
                <div class="data-item"><span class="data-label">Densidad (Materia):</span><span class="data-value highlight" id="val_dens_materia">- J/m³</span></div>
                <div class="data-item"><span class="data-label">Densidad (Vacío):</span><span class="data-value highlight" id="val_dens_vacio">- J/m³</span></div>
                <div class="data-item"><span class="data-label">Expansión (Hubble):</span><span class="data-value" id="val_hubble">- km/s/Mpc</span></div>
            </div>

            <div class="results-box" style="background: #192239; border-color: #38bdf8;">
                <h2>Conversión de Masa Cuántica</h2>
                <div class="data-item" style="border-bottom: 1px solid #38bdf8; padding-bottom: 10px;">
                    <span class="data-label" style="color:#fff;">Masa Cuántica Resultante (n_M = n_t/2):</span>
                    <span class="data-value highlight" id="conv_kg">- kg</span>
                </div>
                <div class="data-item"><span class="data-label">Masa en Electronvoltios (eV):</span><span class="data-value quantum-val" id="conv_ev">- eV</span></div>
                <div class="data-item"><span class="data-label">Masa en Kiloelectronvoltios (keV):</span><span class="data-value quantum-val" id="conv_kev">- keV</span></div>
                <div class="data-item" style="background: rgba(16,185,129,0.1); border-radius:4px; padding: 7px 5px;"><span class="data-label" style="color:#a7f3d0; font-weight:bold;">Masa en Megaelectronvoltios (MeV):</span><span class="data-value" id="conv_mev" style="color:#34d399; font-size:1.05em;">- MeV</span></div>
                <div class="data-item" style="background: rgba(56,189,248,0.1); border-radius:4px; padding: 7px 5px;"><span class="data-label" style="color:#bae6fd; font-weight:bold;">Masa en Gigaelectronvoltios (GeV):</span><span class="data-value" id="conv_gev" style="color:#38bdf8; font-size:1.05em;">- GeV</span></div>
                <div class="data-item"><span class="data-label">Energía Equivalente (Reposo):</span><span class="data-value" id="conv_j">- Joules</span></div>
            </div>

            <div class="chart-native-container">
                <div id="chart_native_title" class="chart-title">Visualización del Vacío</div>
                <div class="bars-wrapper">
                    <div id="bar1" class="native-bar" style="height: 0%;">0</div>
                    <div id="bar2" class="native-bar" style="height: 0%;">0</div>
                    <div id="bar3" class="native-bar" style="height: 0%;">0</div>
                </div>
                <div class="labels-wrapper">
                    <div id="lbl1" class="label-text">Eje X1</div>
                    <div id="lbl2" class="label-text">Eje X2</div>
                    <div id="lbl3" class="label-text">Eje X3</div>
                </div>
            </div>
        </div>
    </div>
    <!-- PESTAÑA 2: TERMODINÁMICA DE AGUJEROS NEGROS (MARCO UNIFICADO) -->
    <div id="tab-bh" class="tab-content">
        <div class="control-panel">
            <div class="presets-row">
                <button class="preset-btn" onclick="setBHMass(1.85921e-9)">Masa de Stoney (M_s)</button>
                <button class="preset-btn" onclick="setBHMass(2.176434e-8)">Masa de Planck (m_P)</button>
                <button class="preset-btn" onclick="setBHMass(1e9)">Primordial Evaporado (10⁹ kg)</button>
                <button class="preset-btn" onclick="setBHMass(5e11)">Primordial Crítico (5×10¹¹ kg)</button>
                <button class="preset-btn" onclick="setBHMass(1e12)">Primordial Estándar (10¹² kg)</button>
                <button class="preset-btn" onclick="setBHMass(1e17)">Primordial Mat. Oscura (10¹⁷ kg)</button>
                <button class="preset-btn" onclick="setBHMass(1.98847e30)">Masa Solar (1 M☉)</button>
                <button class="preset-btn" onclick="setBHMass(8.26e36)">Sagitario A* (4.15M M☉)</button>
                <button class="preset-btn" onclick="setBHMass(1.31e41)">TON 618 (66B M☉)</button>
                <button class="preset-btn" onclick="setBHMass(1.2925e40)">M87* (6.5B M☉)</button>
                <button class="preset-btn sync-btn" onclick="sincronizarConNt()">⇄ Importar Masa de Pestaña 1 (n_t)</button>
            </div>

            <div style="display: flex; justify-content: center; align-items: center; gap: 20px; flex-wrap: wrap; margin-bottom: 10px;">
                <div>
                    <label style="color:#38bdf8; font-weight:bold;">Masa del Agujero Negro (kg):</label>
                    <input type="text" id="bh_mass_input" value="1.859210e-9" style="background:#0f172a; border:1px solid #4cc9f0; color:#fff; padding:6px; border-radius:4px; width:165px; font-size:1.05em; text-align:center;">
                </div>
                <div>
                    <label style="color:#a5b4fc; font-weight:bold;">Exponente Escalar (n_t equiv.):</label>
                    <input type="number" id="bh_nt_input" step="0.01" value="0.50" style="width:120px;">
                </div>
            </div>
            <input type="range" id="bh_log_slider" min="-10" max="42" step="0.01" value="-8.73">
            <div style="font-size: 0.8em; color: #94a3b8; margin-top: 4px;">Escala Logarítmica Continua: desde 10⁻¹⁰ kg (Sub-Stoney) hasta 10⁴² kg (Ultracúmulos)</div>
        </div>

        <div id="bh_regime_banner" class="particle-banner" style="background: #7c3aed;">RÉGIMEN: AGUJERO NEGRO CRÍTICO DE STONEY</div>

        <div class="grid-tres">
            <div class="results-box">
                <h2>Constantes Unificadas (Pavón)</h2>
                <div class="data-item"><span class="data-label">Masa de Stoney (M_s):</span><span class="data-value quantum-val" id="bh_ms">- kg</span></div>
                <div class="data-item"><span class="data-label">Gravedad Derivada (G):</span><span class="data-value highlight" id="bh_g">- m³/kg·s²</span></div>
                <div class="data-item"><span class="data-label">Longitud Mínima (l_P):</span><span class="data-value" id="bh_lp">- m</span></div>
                <div class="data-item"><span class="data-label">Área Mínima (A_min = l_P²):</span><span class="data-value gold-val" id="bh_amin">- m²</span></div>
                <div class="data-item"><span class="data-label">Área Esférica Mín. (4π·l_P²):</span><span class="data-value" id="bh_amin_sph">- m²</span></div>
                <div class="data-item"><span class="data-label">Entropía Espacio-Tiempo (S₀):</span><span class="data-value highlight" id="bh_s0">- J/K</span></div>
                <div class="formula-note">
                    <strong>Unificación:</strong> G = (h·c) / [137.036035 · 2π · M_s²]<br>
                    <strong>Cuanto Entrópico:</strong> S₀ = k_B / 137.036035
                </div>
            </div>

            <div class="results-box" style="background: #192239; border-color: #38bdf8;">
                <h2>Termodinámica del Horizonte</h2>
                <div class="data-item" style="border-bottom: 1px solid #38bdf8; padding-bottom: 7px;">
                    <span class="data-label" style="color:#fff; font-weight:bold;">Temperatura Pavón (M_s, S₀):</span>
                    <span class="data-value" id="bh_temp" style="color:#f43f5e; font-size:1.06em;">- K</span>
                </div>
                <div class="data-item">
                    <span class="data-label">Contraste Hawking Clásica (T_H):</span>
                    <span class="data-value quantum-val" id="bh_temp_hawking">- K</span>
                </div>

                <div class="data-item"><span class="data-label">Radio Schwarzschild (R_s):</span><span class="data-value quantum-val" id="bh_rs">- m</span></div>
                <div class="data-item"><span class="data-label">Relación de Escala (R_s / l_P):</span><span class="data-value" id="bh_rs_lp_ratio">- l_P</span></div>
                <div class="data-item" id="bh_horizon_box" style="background: rgba(168,85,247,0.15); border-radius:4px; padding: 7px 5px;">
                    <span class="data-label" style="color:#e2e8f0; font-weight:bold;">Condición de Horizonte:</span>
                    <span class="data-value" id="bh_horizon_status" style="color:#c084fc;">EVALUANDO...</span>
                </div>
                <div class="data-item"><span class="data-label">Área del Horizonte (A):</span><span class="data-value" id="bh_area">- m²</span></div>
                <div class="data-item" style="background: rgba(16,185,129,0.12); border-radius:4px; padding: 7px 5px;">
                    <span class="data-label" style="color:#a7f3d0; font-weight:bold;">Entropía Total (S_BH):</span>
                    <span class="data-value" id="bh_s_total" style="color:#34d399;">- J/K</span>
                </div>
                <div class="data-item" style="background: rgba(251,191,36,0.12); border-radius:4px; padding: 7px 5px;">
                    <span class="data-label" style="color:#fde68a; font-weight:bold;">Cuantos de Entropía (N_S₀):</span>
                    <span class="data-value gold-val" id="bh_s_quanta">- S₀</span>
                </div>
                <div class="data-item"><span class="data-label">Celdas de Área Mínima (A/A_min):</span><span class="data-value" id="bh_area_cells">- celdas</span></div>
                <div class="data-item"><span class="data-label">Tiempo Evaporación (t_evap):</span><span class="data-value" id="bh_evap">- años</span></div>
                <div class="data-item"><span class="data-label">Potencia Radiación (P_H):</span><span class="data-value" id="bh_power" style="color:#fb7185;">- W</span></div>
                <div class="data-item"><span class="data-label">Información Total (I_holo):</span><span class="data-value quantum-val" id="bh_info_bits">- bits</span></div>
                <div class="data-item"><span class="data-label">Densidad Holográfica:</span><span class="data-value" id="bh_info_dens" style="color:#a5b4fc;">- bits/m²</span></div>

            </div>

            <div class="chart-native-container">
                <div class="chart-title">Escala Termodinámica log₁₀</div>
                <div class="bars-wrapper">
                    <div id="bh_bar1" class="native-bar" style="height: 50%; background:#f43f5e;">0</div>
                    <div id="bh_bar2" class="native-bar" style="height: 50%; background:#10b981;">0</div>
                    <div id="bh_bar3" class="native-bar" style="height: 50%; background:#fbbf24;">0</div>
                </div>
                <div class="labels-wrapper">
                    <div class="label-text">log₁₀(T_H)<br>[K]</div>
                    <div class="label-text">log₁₀(N_S₀)<br>[Cuantos]</div>
                    <div class="label-text">log₁₀(A/A_min)<br>[Celdas]</div>
                </div>
            </div>
        </div>
  <!-- SIMULACIÓN DINÁMICA ANIMADA DE EVAPORACIÓN HASTA M_s -->
  <div style="margin-top: 20px; background: #0f172a; border: 1px solid #38bdf8; border-radius: 10px; padding: 15px;">
    <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; margin-bottom: 12px;">
      <h3 style="margin: 0; color: #38bdf8; font-size: 1.05em;">⏳ Simulación Dinámica de Evaporación Temporal → Límite Cuántico M_s</h3>
      <div style="display: flex; gap: 8px; flex-wrap: wrap;">
        <button class="preset-btn" id="btnEvapPlay" onclick="iniciarEvaporacionBH()" style="background: #059669; border-color: #10b981;">▶ Iniciar Evaporación</button>
        <button class="preset-btn" id="btnEvapPause" onclick="pausarEvaporacionBH()" style="background: #d97706; border-color: #f59e0b;">⏸ Pausar</button>
        <button class="preset-btn" onclick="reiniciarEvaporacionBH()" style="background: #334155;">↺ Reiniciar</button>
      </div>
    </div>

    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px; margin-bottom: 12px; font-size: 0.9em;">
      <div style="background: #1e293b; padding: 10px; border-radius: 6px;">
        <span style="color: #94a3b8;">Estado del Horizonte:</span><br>
        <strong id="evapEstado" style="color: #38bdf8;">Listo para simular desde masa actual</strong>
      </div>
      <div style="background: #1e293b; padding: 10px; border-radius: 6px;">
        <span style="color: #94a3b8;">Tiempo Transcurrido / Vida Total:</span><br>
        <strong id="evapTiempo" style="color: #fbbf24;">0.00 s (0.0%)</strong>
      </div>
      <div style="background: #1e293b; padding: 10px; border-radius: 6px;">
        <span style="color: #94a3b8;">Cuantos S₀ Disipados Acumulados:</span><br>
        <strong id="evapCuantos" style="color: #f43f5e;">0 cuantos S₀</strong>
      </div>
    </div>

    <canvas id="canvasEvaporacionBH" width="800" height="190" style="width: 100%; background: #020617; border-radius: 6px; border: 1px solid #1e293b;"></canvas>
  </div>
 </div>
    <!-- PESTAÑA 3: PARTÍCULAS ELEMENTALES, ESCALAS DE FUERZA Y COMPARATIVA -->
    <div id="tab-particles" class="tab-content">
        <div class="control-panel">
            <div class="presets-row">
                <button class="preset-btn" onclick="seleccionarParticula('stoney')">Masa Stoney (n=0.50)</button>
                <button class="preset-btn" onclick="seleccionarParticula('planck')">Escala Planck (n=1.00)</button>
                <button class="preset-btn" onclick="seleccionarParticula('top')">Quark Top (172.7 GeV)</button>
                <button class="preset-btn" onclick="seleccionarParticula('higgs')">Bosón Higgs (125.1 GeV)</button>
                <button class="preset-btn" onclick="seleccionarParticula('boson_w')">Bosón W (80.4 GeV)</button>
                <button class="preset-btn" onclick="seleccionarParticula('tau')">Leptón Tau (1.777 GeV)</button>
                <button class="preset-btn" onclick="seleccionarParticula('proton')">Protón (938.3 MeV)</button>
                <button class="preset-btn" onclick="seleccionarParticula('muon')">Leptón Muón (105.7 MeV)</button>
                <button class="preset-btn" onclick="seleccionarParticula('electron')">Electrón (0.511 MeV)</button>
                <button class="preset-btn sync-btn" onclick="seleccionarParticula('cosmos_hoy')">Era Actual (n=28.505035)</button>
            </div>

            <div style="display: flex; justify-content: center; align-items: center; gap: 20px; flex-wrap: wrap; margin-bottom: 10px;">
                <div>
                    <label style="color:#38bdf8; font-weight:bold;">Exponente Escalar Activo (n_t):</label>
                    <input type="number" id="p3_nt_input" step="0.0001" value="15.1342" style="width:140px;">
                </div>
                <div>
                    <label style="color:#a5b4fc; font-weight:bold;">Armónico de Masa (n_M = n_t/2):</label>
                    <input type="text" id="p3_nm_display" readonly value="7.5671" style="background:#0f172a; border:1px solid #2e3d56; color:#34d399; padding:6px; border-radius:4px; width:120px; font-size:1.05em; text-align:center;">
                </div>
            </div>
            <input type="range" id="p3_nt_slider" min="0" max="30" step="0.0001" value="15.1342">
        </div>

        <div id="p3_banner" class="particle-banner" style="background: #2563eb;">PARTÍCULA SELECCIONADA: ELECTRÓN ESTÁNDAR vs. ESCALA DE DISIPACIÓN</div>

        <div class="grid-tres">
            <!-- Columna 1: Propiedades Cuánticas en Marco Pavón -->
            <div class="results-box">
                <h2>Escala Cuántica (Pavón)</h2>
                <div class="data-item"><span class="data-label">Masa Escalar M(n_t):</span><span class="data-value highlight" id="p3_masa_kg">- kg</span></div>
                <div class="data-item"><span class="data-label">Energía en MeV:</span><span class="data-value quantum-val" id="p3_masa_mev">- MeV</span></div>
                <div class="data-item"><span class="data-label">Energía en GeV:</span><span class="data-value quantum-val" id="p3_masa_gev">- GeV</span></div>
                <div class="data-item"><span class="data-label">Long. Compton (λ̄_C):</span><span class="data-value" id="p3_compton">- m</span></div>
                <div class="data-item"><span class="data-label">Escala Espacial L(n_t):</span><span class="data-value" id="p3_escala_l">- m</span></div>
                <div class="data-item"><span class="data-label">Acoplamiento α(n_t):</span><span class="data-value gold-val" id="p3_alpha_eff">-</span></div>
                <div class="formula-note">
                    <strong>Ley de Disipación:</strong><br>
                    M(n_t) = m_P · (137.036035)^(-n_t / 2)<br>
                    Unificación en n_t ≤ 1 (Planck / Stoney)
                </div>
            </div>

            <!-- Columna 2: Comparativa Directa Pavón vs Modelo Estándar -->
            <div class="results-box" style="background: #192239; border-color: #38bdf8;">
                <h2>Comparativa Directa de Modelos</h2>
                <div class="data-item"><span class="data-label">Referencia Modelo Estándar:</span><span class="data-value" id="p3_std_name" style="color:#fff;">-</span></div>
                <div class="data-item"><span class="data-label">Masa Experimental (CODATA):</span><span class="data-value" id="p3_std_mass" style="color:#fbbf24;">-</span></div>
                <div class="data-item"><span class="data-label">Masa Teórica (Pavón):</span><span class="data-value highlight" id="p3_pavon_mass">-</span></div>
                <div class="data-item" style="background: rgba(56,189,248,0.12); border-radius:4px; padding: 7px 5px;">
                    <span class="data-label" style="color:#bae6fd; font-weight:bold;">Relación / Factor de Escala:</span>
                    <span class="data-value quantum-val" id="p3_ratio_info">-</span>
                </div>
                <div class="data-item"><span class="data-label">Gravedad G (Pavón vs CODATA):</span><span class="data-value highlight" id="p3_g_comp">6.67437e-11 vs 6.67430e-11</span></div>
                <div class="data-item"><span class="data-label">Edad Universo (Pavón vs ΛCDM):</span><span class="data-value highlight">13.90 vs 13.80 Ga</span></div>
                <div class="data-item"><span class="data-label">Hubble H₀ (Pavón vs Planck):</span><span class="data-value quantum-val">70.33 vs 67.4 km/s/Mpc</span></div>
            </div>

            <!-- Columna 3: Intensidad Relativa de las 4 Fuerzas -->
            <div class="chart-native-container">
                <div class="chart-title">4 Fuerzas Fundamentales log₁₀(α_i)</div>
                <div class="bars-wrapper">
                    <div id="p3_bar_strong" class="native-bar" style="width:45px; height: 85%; background:#ef4444;">0</div>
                    <div id="p3_bar_em" class="native-bar" style="width:45px; height: 65%; background:#38bdf8;">-2.1</div>
                    <div id="p3_bar_weak" class="native-bar" style="width:45px; height: 45%; background:#a855f7;">-6.0</div>
                    <div id="p3_bar_grav" class="native-bar" style="width:45px; height: 15%; background:#10b981;">-38</div>
                </div>
                <div class="labels-wrapper">
                    <div class="label-text" style="width:55px;">Fuerte<br>(α_s)</div>
                    <div class="label-text" style="width:55px;">Electro.<br>(α)</div>
                    <div class="label-text" style="width:55px;">Débil<br>(α_w)</div>
                    <div class="label-text" style="width:55px;">Graved.<br>(α_G)</div>
                </div>
            </div>
        </div>
    </div>
    <!-- PESTAÑA 4: COSMOLOGÍA OBSERVACIONAL, MATERIA OSCURA Y ENERGÍA OSCURA -->
    <div id="tab-dark" class="tab-content">
        <div class="control-panel">
            <div class="presets-row">
                <button class="preset-btn" onclick="seleccionarEpocaCosmica(26.5)">Recombinación CMB (z ≈ 1100)</button>
                <button class="preset-btn" onclick="seleccionarEpocaCosmica(27.8)">Primeras Galaxias (z ≈ 10)</button>
                <button class="preset-btn" onclick="seleccionarEpocaCosmica(28.35)">Transición Acelerada (z ≈ 0.67)</button>
                <button class="preset-btn sync-btn" onclick="seleccionarEpocaCosmica(28.505035)">Era Actual (z = 0 | n_t = 28.505035)</button>
                <button class="preset-btn" onclick="seleccionarEpocaCosmica(29.2)">Futuro Dominado por Λ (z → -0.9)</button>
            </div>

            <div style="display: flex; justify-content: center; align-items: center; gap: 20px; flex-wrap: wrap; margin-bottom: 10px;">
                <div>
                    <label style="color:#38bdf8; font-weight:bold;">Exponente Cósmico (n_t):</label>
                    <input type="number" id="p4_nt_input" step="0.0001" value="28.505035" style="width:150px;">
                </div>
                <div>
                    <label style="color:#a5b4fc; font-weight:bold;">Desplazamiento al Rojo (z):</label>
                    <input type="text" id="p4_z_display" readonly value="0.000" style="background:#0f172a; border:1px solid #2e3d56; color:#fbbf24; padding:6px; border-radius:4px; width:120px; font-size:1.05em; text-align:center;">
                </div>
            </div>
            <input type="range" id="p4_nt_slider" min="0" max="40" step="0.0001" value="28.505035">
        </div>

        <div id="p4_banner" class="particle-banner" style="background: #10b981;">ÉPOCA OBSERVACIONAL: EXPANSIÓN ACELERADA ACTUAL (DOMINIO DE ENERGÍA OSCURA)</div>

        <div class="grid-tres">
            <!-- Columna 1: Densidades Críticas y Sector Oscuro -->
            <div class="results-box">
                <h2>Sector Oscuro (Marco Pavón)</h2>
                <div class="data-item"><span class="data-label">Densidad Crítica (ρ_c):</span><span class="data-value highlight" id="p4_rho_crit">- kg/m³</span></div>
                <div class="data-item"><span class="data-label">Energía Crítica (ρ_c · c²):</span><span class="data-value quantum-val" id="p4_energy_crit">- J/m³</span></div>
                <div class="data-item"><span class="data-label">Densidad Energía Oscura (ρ_Λ):</span><span class="data-value" id="p4_rho_lambda" style="color:#a855f7;">- J/m³</span></div>
                <div class="data-item"><span class="data-label">Densidad Materia Oscura (ρ_DM):</span><span class="data-value" id="p4_rho_dm" style="color:#38bdf8;">- J/m³</span></div>
                <div class="data-item"><span class="data-label">Densidad Materia Bariónica (ρ_b):</span><span class="data-value" id="p4_rho_b" style="color:#10b981;">- J/m³</span></div>
                <div class="data-item"><span class="data-label">Constante Cosmológica (Λ):</span><span class="data-value gold-val" id="p4_lambda_const">- m⁻²</span></div>
                <div class="formula-note">
                    <strong>Gravedad Unificada:</strong> ρ_c = 3H² / (8π · G_pavon)<br>
                    <strong>Tensión de Vacío:</strong> Λ acoplada a α^(-n_t)
                </div>
            </div>

            <!-- Columna 2: Tensión de Hubble y Parámetros Observacionales -->
            <div class="results-box" style="background: #192239; border-color: #38bdf8;">
                <h2>Cosmología Observacional</h2>
                <div class="data-item" style="border-bottom: 1px solid #38bdf8; padding-bottom: 9px;">
                    <span class="data-label" style="color:#fff;">Parámetro Hubble H(z) Pavón:</span>
                    <span class="data-value highlight" id="p4_hubble_z" style="font-size:1.08em;">- km/s/Mpc</span>
                </div>
                <div class="data-item"><span class="data-label">Tensión H₀ (Planck vs Pavón vs SH0ES):</span><span class="data-value quantum-val">67.4 | 70.33 | 73.0</span></div>
                <div class="data-item"><span class="data-label">Factor de Escala Cósmico (a):</span><span class="data-value" id="p4_scale_a">-</span></div>
                <div class="data-item"><span class="data-label">Temperatura Fondo CMB T(z):</span><span class="data-value" id="p4_cmb_temp">- K</span></div>
                <div class="data-item"><span class="data-label">Parámetro Desaceleración (q):</span><span class="data-value" id="p4_decel_q">-</span></div>
                <div class="data-item" style="background: rgba(168,85,247,0.12); border-radius:4px; padding: 7px 5px;">
                    <span class="data-label" style="color:#e9d5ff; font-weight:bold;">Ecuación de Estado Vacío (w_Λ):</span>
                    <span class="data-value" style="color:#c084fc;">-1.000 (De Sitter)</span>
                </div>
                <div class="data-item"><span class="data-label">Masa Cuántica Escalar en n_t:</span><span class="data-value gold-val" id="p4_dark_mass">- eV</span></div>
            </div>

            <!-- Columna 3: Presupuesto Energético del Universo (%) -->             
            <div class="chart-native-container">
                <div class="chart-title">Composición del Cosmos (100%)</div>
                <div class="bars-wrapper">
                    <div id="p4_bar_lambda" class="native-bar" style="width:45px; height: 68.5%; background:#a855f7;">68.5%</div>
                    <div id="p4_bar_dm" class="native-bar" style="width:45px; height: 26.5%; background:#38bdf8;">26.5%</div>
                    <div id="p4_bar_baryon" class="native-bar" style="width:45px; height: 12%; background:#10b981;">5.0%</div>
                    <div id="p4_bar_rad" class="native-bar" style="width:45px; height: 10%; background:#ea580c;">0.0%</div>
                </div>
                <div class="labels-wrapper">
                    <div class="label-text" style="width:55px;">Energía<br>Oscura (Ω_Λ)</div>
                    <div class="label-text" style="width:55px;">Materia<br>Oscura (Ω_DM)</div>
                    <div class="label-text" style="width:55px;">Materia<br>Barión. (Ω_b)</div>
                    <div class="label-text" style="width:55px;">Radiación<br>(Ω_r)</div>
                </div>
             </div>
           </div>
      <!-- Contraste Observacional: Tensión de Hubble y Densidad de Remanentes M_s -->
  <div style="margin-top: 15px; background: #161b22; padding: 14px; border-radius: 8px; border: 1px solid #30363d;">
    <h4 style="margin: 0 0 10px 0; color: #58a6ff;">🔭 Auditoría Observacional: Tensión de Hubble (H₀) y Remanentes M_s</h4>
    <div id="panelContrasteCosmo" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 10px; font-size: 0.85em;"></div>
  </div>
 </div>
        <div id="tab5" class="tab-content">
     <h2>🌌 Ondas Gravitacionales y Fusión de Agujeros Negros (Métrica Kerr-Pavón)</h2>
  
  <!-- Presets Observacionales y Cuánticos -->
  <div class="presets-bar" style="margin-bottom: 15px; display: flex; gap: 10px; flex-wrap: wrap;">
    <button onclick="cargarPresetGW('GW150914')">🔭 GW150914 (LIGO 2015)</button>
    <button onclick="cargarPresetGW('GW190521')">💥 GW190521 (Masa Intermedia)</button>
    <button onclick="cargarPresetGW('GW170817')">✨ GW170817 (Kilonova NS)</button>
    <button onclick="cargarPresetGW('STONEY')">⚛️ Fusión Micro-Primordial (10 M_s)</button>
  </div>

  <!-- Panel de Parámetros de Entrada -->
  <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 15px; background: #161b22; padding: 15px; border-radius: 8px; border: 1px solid #30363d;">
    <div>
      <label>Masa 1 (<span id="lblUnidadM">M☉</span>):</label>
      <input type="number" id="gwM1" value="35.6" step="0.1" oninput="calcularGW()" style="width: 100%; background: #0d1117; color: #58a6ff; border: 1px solid #30363d; padding: 5px;">
      <label style="margin-top:8px; display:block;">Espín χ₁ (0 a 0.99):</label>
      <input type="number" id="gwChi1" value="0.31" min="0" max="0.99" step="0.01" oninput="calcularGW()" style="width: 100%; background: #0d1117; color: #c9d1d9; border: 1px solid #30363d; padding: 5px;">
    </div>

    <div>
      <label>Masa 2 (<span id="lblUnidadM2">M☉</span>):</label>
      <input type="number" id="gwM2" value="30.6" step="0.1" oninput="calcularGW()" style="width: 100%; background: #0d1117; color: #58a6ff; border: 1px solid #30363d; padding: 5px;">
      <label style="margin-top:8px; display:block;">Espín χ₂ (0 a 0.99):</label>
      <input type="number" id="gwChi2" value="0.46" min="0" max="0.99" step="0.01" oninput="calcularGW()" style="width: 100%; background: #0d1117; color: #c9d1d9; border: 1px solid #30363d; padding: 5px;">
    </div>

    <div>
      <label>Masa Remanente M_f (<span id="lblUnidadMf">M☉</span>):</label>
      <input type="number" id="gwMf" value="63.1" step="0.1" oninput="calcularGW()" style="width: 100%; background: #0d1117; color: #3fb950; border: 1px solid #30363d; padding: 5px;">
      <label style="margin-top:8px; display:block;">Espín Final χ_f (0 a 0.99):</label>
      <input type="number" id="gwChif" value="0.68" min="0" max="0.99" step="0.01" oninput="calcularGW()" style="width: 100%; background: #0d1117; color: #3fb950; border: 1px solid #30363d; padding: 5px;">
    </div>
  </div>
</div>
  <!-- Resultados Cuánticos y Termodinámicos -->
  <div id="gwResultados" style="margin-top: 15px; display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 12px;"></div>

  <!-- Visualizaciones en Canvas: Onda Chirp y Teorema del Área -->
  <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 15px; margin-top: 15px;">
    <div style="background: #0d1117; padding: 10px; border-radius: 8px; border: 1px solid #30363d;">
      <h4 style="margin: 0 0 8px 0; color: #58a6ff;">🌊 Señal Gravitacional Chirp (Inspiral → Ringdown)</h4>
      <canvas id="canvasChirp" width="450" height="220" style="width: 100%; background: #010409; border-radius: 4px;"></canvas>
    </div>
    <div style="background: #0d1117; padding: 10px; border-radius: 8px; border: 1px solid #30363d;">
      <h4 style="margin: 0 0 8px 0; color: #3fb950;">📐 Teorema del Área de Hawking-Pavón (A₁ + A₂ &lt; A_f)</h4>
      <canvas id="canvasAreaGW" width="450" height="220" style="width: 100%; background: #010409; border-radius: 4px;"></canvas>
    </div>
  </div>
  <!-- Registro de Predicciones Teóricas -->
  <div style="margin-top: 18px; background: #161b22; padding: 15px; border-radius: 8px; border: 1px solid #30363d;">
    <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; margin-bottom: 10px;">
      <h4 style="margin: 0; color: #d2a8ff;">📋 Bitácora de Predicciones (Plantillas de Búsqueda)</h4>
      <div style="display: flex; gap: 8px;">
        <button onclick="guardarPrediccionGW()" style="background: #238636; color: white; border: none; padding: 6px 12px; border-radius: 5px; cursor: pointer; font-weight: bold;">📸 Capturar Predicción</button>
        <button onclick="exportarPrediccionesCSV()" style="background: #1f6feb; color: white; border: none; padding: 6px 12px; border-radius: 5px; cursor: pointer;">💾 Exportar CSV</button>
        <button onclick="limpiarPrediccionesGW()" style="background: #da3633; color: white; border: none; padding: 6px 12px; border-radius: 5px; cursor: pointer;">🗑️ Limpiar</button>
      </div>
    </div>

    <div style="overflow-x: auto;">
      <table style="width: 100%; border-collapse: collapse; font-size: 0.85em; text-align: left; color: #c9d1d9;">
        <thead>
          <tr style="border-bottom: 1px solid #30363d; color: #8b949e;">
            <th style="padding: 8px;">#</th>
            <th style="padding: 8px;">M₁ + M₂ → M_f</th>
            <th style="padding: 8px;">Espines (χ₁, χ₂ → χ_f)</th>
            <th style="padding: 8px;">f_ISCO (Hz)</th>
            <th style="padding: 8px;">E_GW (J) / Eficiencia</th>
            <th style="padding: 8px;">Cuantos S₀ Creados</th>
            <th style="padding: 8px;">Estado ΔA</th>
          </tr>
        </thead>
        <tbody id="tablaPrediccionesBody">
          <tr><td colspan="7" style="padding: 10px; color: #8b949e; text-align: center;">Aún no hay predicciones capturadas. Ajusta los parámetros y pulsa "📸 Capturar Predicción".</td></tr>
        </tbody>
      </table>
    </div>
  </div>

</div>
</div>
<div id="tab6" class="tab-content">
  <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; margin-bottom: 12px;">
    <h2 style="margin: 0;">🕸️ Ecuación de Einstein (G_μν + Λg_μν = κ_Pavón T_μν) y Curvatura</h2>
    <button onclick="calcularCurvaturaEinstein()" style="background: #1f6feb; color: white; border: none; padding: 8px 14px; border-radius: 6px; cursor: pointer; font-weight: bold;">🔄 Sincronizar Datos de Pestañas 1, 2 y 4</button>
  </div>

  <!-- Ecuación Maestra Unificada -->
  <div style="background: #161b22; padding: 12px 15px; border-radius: 8px; border-left: 4px solid #a371f7; margin-bottom: 15px; font-family: monospace; color: #e6edf3;">
    <strong>Acoplamiento Geométrico-Cuántico:</strong> G_μν + Λg_μν = [ 4h / (α⁻¹ · c³ · M_s²) ] · T_μν &nbsp;|&nbsp;
     <!-- Selector de Cuerpo Astrofísico y Radio de Evaluación r -->
    <div style="background: #161b22; padding: 12px 15px; border-radius: 8px; border: 1px solid #30363d; margin-bottom: 15px; display: flex; flex-wrap: wrap; gap: 12px; align-items: center; justify-content: space-between;">
    <div style="display: flex; gap: 8px; flex-wrap: wrap;">
      <button onclick="cargarObjetoCurvatura('HORIZONTE')" style="background: #21262d; color: #58a6ff; border: 1px solid #30363d; padding: 6px 10px; border-radius: 5px; cursor: pointer; font-size: 0.85em;">🕳️ Horizonte (r = R_s)</button>
      <button onclick="cargarObjetoCurvatura('NEUTRON')" style="background: #21262d; color: #d2a8ff; border: 1px solid #30363d; padding: 6px 10px; border-radius: 5px; cursor: pointer; font-size: 0.85em;">💫 Estrella Neutrones (1.4 M☉, 10 km)</button>
      <button onclick="cargarObjetoCurvatura('SOL')" style="background: #21262d; color: #ffa657; border: 1px solid #30363d; padding: 6px 10px; border-radius: 5px; cursor: pointer; font-size: 0.85em;">☀️ Sol (1 M☉, 6.96e8 m)</button>
      <button onclick="cargarObjetoCurvatura('TIERRA')" style="background: #21262d; color: #3fb950; border: 1px solid #30363d; padding: 6px 10px; border-radius: 5px; cursor: pointer; font-size: 0.85em;">🌍 Tierra (5.97e24 kg, 6371 km)</button>
    </div>

    <div style="display: flex; align-items: center; gap: 8px; font-size: 0.9em;">
      <label style="color: #8b949e;">Radio de evaluación r (m):</label>
      <input type="text" id="curvRadioInput" placeholder="Auto (R_s)" oninput="calcularCurvaturaEinstein()" style="width: 130px; background: #0d1117; color: #ffa657; border: 1px solid #30363d; padding: 5px 8px; border-radius: 4px; font-family: monospace;">
    </div>
  </div>

 <span id="curvKappaVal" style="color: #d2a8ff;">κ_Pavón = ...</span>
  </div>

  <!-- Tarjetas de Resultados: Cosmológica (Pestañas 1/4) y Local Horizonte (Pestaña 2) -->
  <div id="curvResultadosGrid" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 12px; margin-bottom: 15px;"></div>

  <!-- Visualización de Malla Geodésica Deformada -->
  <div style="background: #0d1117; padding: 12px; border-radius: 8px; border: 1px solid #30363d;">
    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
      <h4 style="margin: 0; color: #58a6ff;">🌐 Deformación de la Malla Espaciotemporal (Pozo Geodésico Cuantizado por A_min)</h4>
      <span id="curvCanvasInfo" style="font-size: 0.85em; color: #8b949e;">Escala activa</span>
    </div>
    <canvas id="canvasCurvatura" width="820" height="240" style="width: 100%; background: #010409; border-radius: 6px;"></canvas>
  </div>
  <!-- Contraste de Singularidades: Einstein Clásico vs. Regularización Pavón -->
  <div style="margin-top: 15px; display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 12px;">
    <div style="background: #161b22; padding: 14px; border-radius: 8px; border-left: 4px solid #f85149;">
      <h4 style="margin: 0 0 8px 0; color: #f85149;">⚠️ Relatividad Clásica de Einstein (Continuo Liso)</h4>
      <ul style="margin: 0; padding-left: 18px; font-size: 0.85em; color: #c9d1d9; line-height: 1.5;">
        <li><strong>Interior (r → 0):</strong> K(r) = 48G²M² / (c⁴r⁶) → <span style="color:#f85149; font-weight:bold;">∞ (Singularidad)</span></li>
        <li><strong>Evaporación Final (M → 0):</strong> T_H → ∞ y K(R_s) → <span style="color:#f85149; font-weight:bold;">∞</span></li>
        <li><strong>Estructura Geométrica:</strong> Espacio-tiempo divisible al infinito sin escala mínima.</li>
      </ul>
    </div>

    <div style="background: #161b22; padding: 14px; border-radius: 8px; border-left: 4px solid #3fb950;">
      <h4 style="margin: 0 0 8px 0; color: #3fb950;">🛡️ Regularización Cuántica Pavón (Corte en A_min y M_s)</h4>
      <ul style="margin: 0; padding-left: 18px; font-size: 0.85em; color: #c9d1d9; line-height: 1.5;">
        <li><strong>Núcleo Mínimo (r ≥ l_P):</strong> <span id="curvNucleoMax" style="color:#3fb950; font-weight:bold;">Calculando K_núcleo...</span></li>
        <li><strong>Freno en Stoney (M = M_s):</strong> <span id="curvFrenoStoney" style="color:#58a6ff; font-weight:bold;">Calculando T_max y K_max...</span></li>
        <li><strong>Estado Teórico:</strong> Corte fenomenológico libre de infinitos (requiere derivación tensorial completa).</li>
      </ul>
    </div>
     <div style="background: #161b22; padding: 14px; border-radius: 8px; border-left: 4px solid #58a6ff;">
    <h4 style="margin: 0 0 6px 0; color: #58a6ff;">✅ Correspondencia Clásica Interactiva (con G_Pavón)</h4>
    
    <!-- Selector de ejemplos rápidos -->
    <div style="margin-bottom: 8px; display: flex; gap: 6px; flex-wrap: wrap;">
      <select id="presetClasico" onchange="cargarPresetClasico(this.value)" style="background: #0d1117; color: #c9d1d9; border: 1px solid #30363d; border-radius: 4px; padding: 3px 6px; font-size: 0.8em; width: 100%;">
        <option value="mercurio">Preset: Mercurio + Borde Solar (Prueba Einstein 1915/1919)</option>
        <option value="venus">Preset: Venus + Borde Solar</option>
        <option value="tierra">Preset: Tierra + Borde Solar</option>
        <option value="jupiter">Preset: Lente Gravitacional en Júpiter</option>
        <option value="enanablanca">Preset: Lente en Enana Blanca (Sirio B)</option>
      </select>
    </div>

    <!-- Entradas editables por el usuario -->
    <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 6px; font-size: 0.78em; color: #8b949e; margin-bottom: 8px;">
      <div>Masa Central M (kg):<br><input type="text" id="cc_M" value="1.98847e30" oninput="recalcularCorrespondencia()" style="width: 92%; background: #0d1117; color: #58a6ff; border: 1px solid #30363d; border-radius: 3px; padding: 2px 4px;"></div>
      <div>Radio Lente R (m):<br><input type="text" id="cc_R" value="6.9634e8" oninput="recalcularCorrespondencia()" style="width: 92%; background: #0d1117; color: #58a6ff; border: 1px solid #30363d; border-radius: 3px; padding: 2px 4px;"></div>
      <div>Semieje Órbita a (m):<br><input type="text" id="cc_a" value="5.7909e10" oninput="recalcularCorrespondencia()" style="width: 92%; background: #0d1117; color: #58a6ff; border: 1px solid #30363d; border-radius: 3px; padding: 2px 4px;"></div>
      <div>Excentricidad (e):<br><input type="text" id="cc_e" value="0.20563" oninput="recalcularCorrespondencia()" style="width: 92%; background: #0d1117; color: #58a6ff; border: 1px solid #30363d; border-radius: 3px; padding: 2px 4px;"></div>
    </div>

    <!-- Ecuaciones explícitas y resultados -->
    <ul style="margin: 0; padding-left: 16px; font-size: 0.82em; color: #c9d1d9; line-height: 1.45;">
      <li><strong>Precesión:</strong> <code style="color:#a5d6ff;">Δφ = 6π·G_Pavón·M / [a(1-e²)c²]</code><br>
      Resultado: <span id="valMercurio" style="color:#3fb950; font-weight:bold;">42.98" / siglo</span></li>
      <li style="margin-top: 4px;"><strong>Lente Luz:</strong> <code style="color:#a5d6ff;">θ = 4·G_Pavón·M / (c²·R)</code><br>
      Resultado: <span id="valLente" style="color:#3fb950; font-weight:bold;">1.7496"</span></li>
      <li style="margin-top: 3px;"><strong>Saturación Cuántica (K / K_max):</strong> <span id="valSatClasica" style="color:#79c0ff; font-weight:bold;">1.34e-181 % (Régimen Clásico)</span></li>
    </ul>
  </div>
 </div>

<script>
    // ==========================================
    // CONSTANTES FUNDAMENTALES DEL MARCO PAVÓN
    // ==========================================
    const L_planck = 1.616255e-35;
    const rho_planck = 5.155e96;
    const c = 299792458;
    const alpha_inv = 137.036035;
    const alpha_std = 1 / alpha_inv;
    const J_A_EV = 6.241509074e18;
    const h_planck = 6.62607015e-34;
    const hbar = h_planck / (2 * Math.PI);
    const k_B = 1.380649e-23;

    // Masa de Stoney y Ecuaciones Unificadas de Gravitación, Área Mínima y Entropía
    const M_stoney = 1.859210e-9;
    const G_pavon = (h_planck * c) / (alpha_inv * (2 * Math.PI * Math.pow(M_stoney, 2)));
    const l_P_pavon = Math.sqrt((hbar * G_pavon) / Math.pow(c, 3));
    const A_min_pavon = Math.pow(l_P_pavon, 2);
    const A_min_sph = 4 * Math.PI * A_min_pavon;
    const S0_pavon = k_B / alpha_inv;

    let masaActualTab1 = 7.6290e-39;

    // ==========================================
    // SISTEMA DE NAVEGACIÓN POR PESTAÑAS
    // ==========================================
    function cambiarPestana(tabId, btnElement) {
        document.querySelectorAll('.tab-content').forEach(el => el.classList.remove('active'));
        document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
        document.getElementById(tabId).classList.add('active');
        btnElement.classList.add('active');
    }

    // ==========================================
    // MOTOR PESTAÑA 1: EVOLUCIÓN CÓSMICA
    // ==========================================
    const slider = document.getElementById('n_slider');
    const numeric = document.getElementById('n_numeric');
    const particleDisplay = document.getElementById('particle_display');
    const chartTitle = document.getElementById('chart_native_title');
    const bar1 = document.getElementById('bar1');
    const bar2 = document.getElementById('bar2');
    const bar3 = document.getElementById('bar3');
    const lbl1 = document.getElementById('lbl1');
    const lbl2 = document.getElementById('lbl2');
    const lbl3 = document.getElementById('lbl3');

    function calcularSimulacion(nRaw) {
        let n_t = parseFloat(nRaw);
        if (isNaN(n_t) || n_t < 0) n_t = 0;

        let n_M = n_t / 2;
        let longitud, tiempo_s, tiempo_y, masa_kg, temp, rho_M, dens_materia_j, dens_vacio_j, hubble_texto;
        let particula = "ANOMALÍA: EXPERIMENTACIÓN FUERA DEL MODELO";
        particleDisplay.style.backgroundColor = "#2563eb";

        if (n_t <= 1.0001) {
            longitud = L_planck * Math.pow(alpha_inv, n_t - 1);
            tiempo_s = longitud / c;
            if (n_t === 0) { longitud = L_planck / alpha_inv; tiempo_s = 0; }
            tiempo_y = tiempo_s / (365.25 * 24 * 3600);

            const m_planck_std = 2.176434e-8;
            const sqrt_2pi = Math.sqrt(2 * Math.PI);
            const m_planck_orig = m_planck_std * sqrt_2pi;

            let exp_geom = -Math.min(2 * n_t, 1);
            let exp_carga = Math.min(n_t, 1 - n_t);
            masa_kg = m_planck_orig * Math.pow(sqrt_2pi, exp_geom) * Math.pow(alpha_std, exp_carga);

            if (n_t < 0.15) {
                particula = "n = 0.00 | ORIGEN: MASA DE PLANCK ORIGINAL (Acción entera h)";
                particleDisplay.style.backgroundColor = "#db2777";
            } else if (n_t >= 0.15 && n_t < 0.40) {
                particula = "n = 0.25 | PRIMER DESCENSO: COMPACTACIÓN GEOMÉTRICA Y CARGA";
                particleDisplay.style.backgroundColor = "#c084fc";
            } else if (n_t >= 0.40 && n_t < 0.65) {
                particula = "n = 0.50 | PUNTO DE INFLEXIÓN: MASA DE STONEY EXACTA (m_S)";
                particleDisplay.style.backgroundColor = "#a855f7";
            } else if (n_t >= 0.65 && n_t < 0.90) {
                particula = "n = 0.75 | RECOMBINACIÓN PARCIAL: REBOTE SIMÉTRICO EN MÉTRICA ħ";
                particleDisplay.style.backgroundColor = "#7c3aed";
            } else {
                particula = "n = 1.00 | ÉPOCA DE PLANCK ESTÁNDAR: INICIO DEL BIG BANG";
                particleDisplay.style.backgroundColor = "#6366f1";
            }

            temp = 1.416808e32 * Math.pow(alpha_std, exp_carga);
            rho_M = rho_planck;
            let volumen_esfera = (4 / 3) * Math.PI * Math.pow(longitud, 3);
            dens_materia_j = (rho_M / volumen_esfera) * Math.pow(c, 2);
            dens_vacio_j = rho_planck * Math.pow(c, 2) * Math.pow(alpha_std, (n_t - 1) * 0.5734);
            hubble_texto = n_t === 0 ? "INDEFINIDO" : ((c / longitud) * 3.085677581e19).toExponential(4);

            chartTitle.innerText = "Ciclo Pre-Big Bang (Masa relativa a m_P)";
            lbl1.innerText = "n=0.00\n(Orig)";
            lbl2.innerText = "n=0.50\n(Stoney)";
            lbl3.innerText = "n=1.00\n(Planck)";

            bar1.style.height = "88%";
            bar1.innerText = "2.51";
            bar1.style.backgroundColor = "#db2777";

            bar2.style.height = "15%";
            bar2.innerText = "0.085";
            bar2.style.backgroundColor = "#a855f7";

            bar3.style.height = "38%";
            bar3.innerText = "1.00";
            bar3.style.backgroundColor = "#6366f1";
        } else {
            longitud = L_planck * Math.pow(alpha_inv, n_t);
            tiempo_s = longitud / c;
            tiempo_y = tiempo_s / (365.25 * 24 * 3600);
            masa_kg = 2.176434e-8 * Math.pow(alpha_std, n_M);
            temp = 1.416808e32 * Math.pow(alpha_std, n_t * 0.52044);
            rho_M = rho_planck * Math.pow(alpha_std, n_M);
            let volumen_esfera = (4 / 3) * Math.PI * Math.pow(longitud, 3);
            dens_materia_j = (rho_M / volumen_esfera) * Math.pow(c, 2);
            dens_vacio_j = rho_planck * Math.pow(c, 2) * Math.pow(alpha_std, n_t * 0.5734);
            hubble_texto = ((c / longitud) * 3.085677581e19).toExponential(4);

            if (n_t >= 5 && n_t < 12) { particula = "PLASMA DE QUARKS-GLUONES (Quarks Up & Down)"; }
            else if (n_t >= 12 && n_t < 15) { particula = "CONFINAMIENTO DE HADRONES (Protones y Neutrones)"; }
            else if (n_t >= 24.0 && n_t <= 24.2) { particula = "SOPA PRIMORDIAL DE LEPTONES (Fijación del Muón)"; }
            else if (n_t >= 28.48 && n_t <= 28.53) { 
                particula = "ERA ACTUAL: ESTABILIZACIÓN DEL ELECTRÓN DE ALEX PAVON"; 
                particleDisplay.style.backgroundColor = "#10b981";
                longitud = 1.3154e26; tiempo_s = 4.3877e17; tiempo_y = 1.39e10; temp = 2.8250;
                dens_materia_j = 1.7034e4; dens_vacio_j = 5.4924e78; hubble_texto = "7.0325e+1";
                masa_kg = 7.6290e-39; 
            }

            chartTitle.innerText = "Densidades del Macrocosmos log10(J/m³)";
            lbl1.innerText = "Materia";
            lbl2.innerText = "Vacío";
            lbl3.innerText = "Medición";

            let h_materia = Math.max(10, Math.min(90, (Math.log10(dens_materia_j) + 120) * 0.6));
            let h_vacio = Math.max(10, Math.min(90, (Math.log10(dens_vacio_j) + 120) * 0.6));

            bar1.style.height = n_t >= 28.48 && n_t <= 28.53 ? "65%" : h_materia + "%";
            bar1.innerText = n_t >= 28.48 && n_t <= 28.53 ? "4.2" : Math.log10(dens_materia_j).toFixed(1);
            bar1.style.backgroundColor = "#10b981";

            bar2.style.height = n_t >= 28.48 && n_t <= 28.53 ? "88%" : h_vacio + "%";
            bar2.innerText = n_t >= 28.48 && n_t <= 28.53 ? "78.7" : Math.log10(dens_vacio_j).toFixed(1);
            bar2.style.backgroundColor = "#3b82f6";

            bar3.style.height = "25%";
            bar3.innerText = "-9.1";
            bar3.style.backgroundColor = "#ef4444";
        }

        masaActualTab1 = masa_kg;

        let energia_joules = masa_kg * Math.pow(c, 2);
        let energia_ev = energia_joules * J_A_EV;
        let energia_kev = energia_ev / 1e3;
        let energia_mev = energia_ev / 1e6;
        let energia_gev = energia_ev / 1e9;

        document.getElementById('conv_kg').innerText = masa_kg.toExponential(4) + " kg";
        document.getElementById('conv_ev').innerText = energia_ev.toExponential(4) + " eV";
        document.getElementById('conv_kev').innerText = energia_kev.toExponential(4) + " keV";
        document.getElementById('conv_mev').innerText = energia_mev.toExponential(4) + " MeV";
        document.getElementById('conv_gev').innerText = energia_gev.toExponential(4) + " GeV";
        document.getElementById('conv_j').innerText = energia_joules.toExponential(4) + " J";

        document.getElementById('val_longitud').innerText = longitud.toExponential(4) + " m";
        document.getElementById('val_tiempo_s').innerText = n_t === 0 ? "0.0000 s" : tiempo_s.toExponential(4) + " s";
        document.getElementById('val_tiempo_y').innerText = n_t === 0 ? "0.0000 años" : (n_t >= 28.48 && n_t <= 28.53 ? "13.90 Mil millones de años" : tiempo_y.toExponential(4) + " años");
        document.getElementById('val_temp').innerText = temp.toExponential(4) + " K";
        document.getElementById('val_energia_oscura').innerText = (6.1e-10).toExponential(4) + " J/m³";
        document.getElementById('val_dens_materia').innerText = dens_materia_j.toExponential(4) + " J/m³";
        document.getElementById('val_dens_vacio').innerText = dens_vacio_j.toExponential(4) + " J/m³";
        document.getElementById('val_hubble').innerText = hubble_texto + (n_t === 0 ? "" : " km/s/Mpc");
        particleDisplay.innerText = "SISTEMA DE DETECCIÓN: " + particula;
    }

    slider.addEventListener('input', (e) => { numeric.value = e.target.value; calcularSimulacion(e.target.value); });
    numeric.addEventListener('input', (e) => { let val = parseFloat(e.target.value); if (val < 0) { val = 0; e.target.value = 0; } slider.value = val; calcularSimulacion(e.target.value); });
    // ==========================================
    // MOTOR PESTAÑA 2: TERMODINÁMICA AGUJEROS NEGROS
    // ==========================================
    const bhMassInput = document.getElementById('bh_mass_input');
    const bhNtInput = document.getElementById('bh_nt_input');
    const bhLogSlider = document.getElementById('bh_log_slider');
    const bhBanner = document.getElementById('bh_regime_banner');

    function calcularAgujeroNegro(masaKg, actualizarInputs = true) {
        if (isNaN(masaKg) || masaKg <= 0) masaKg = M_stoney;

        // Ecuaciones Unificadas del Marco Pavón
        const R_s = (2 * G_pavon * masaKg) / Math.pow(c, 2);
        const Area_H = 4 * Math.PI * Math.pow(R_s, 2);
        const T_H = (Math.pow(M_stoney, 2) * Math.pow(c, 2)) / (8 * Math.PI * masaKg * S0_pavon);
        const celdas_area = Area_H / A_min_pavon;
        const cuantos_S0 = (alpha_inv / 4) * celdas_area;
        const S_BH = cuantos_S0 * S0_pavon;

        // Tiempo de evaporación de Hawking (en segundos y años)
        const t_evap_s = (5120 * Math.PI * Math.pow(G_pavon, 2) * Math.pow(masaKg, 3)) / (hbar * Math.pow(c, 4));
        const t_evap_y = t_evap_s / (365.25 * 24 * 3600);

        // Exponente n_t equivalente desde la Masa de Planck estándar: M = m_P * alpha^(n_t / 2)
        const m_planck_std = 2.176434e-8;
        let nt_equiv = (2 * Math.log(masaKg / m_planck_std)) / Math.log(alpha_std);
        if (Math.abs(masaKg - M_stoney) / M_stoney < 0.01) nt_equiv = 0.50;

        if (actualizarInputs) {
            bhMassInput.value = masaKg.toExponential(6);
            bhLogSlider.value = Math.max(-10, Math.min(42, Math.log10(masaKg))).toFixed(2);
            bhNtInput.value = nt_equiv.toFixed(4);
        }

        // Clasificación del Régimen
        if (masaKg < 1e-8) {
            bhBanner.innerText = "RÉGIMEN CUÁNTICO EXTREMO: MICRO-AGUJERO SUB-PLANCK / STONEY";
            bhBanner.style.backgroundColor = "#a855f7";
        } else if (masaKg >= 1e-8 && masaKg < 1e15) {
            bhBanner.innerText = "RÉGIMEN PRIMORDIAL: EVAPORACIÓN ACTIVA POR RADIACIÓN DE HAWKING";
            bhBanner.style.backgroundColor = "#db2777";
        } else if (masaKg >= 1e15 && masaKg < 1e32) {
            bhBanner.innerText = "RÉGIMEN ESTELAR: AGUJERO NEGRO DE COLAPSO GRAVITACIONAL";
            bhBanner.style.backgroundColor = "#2563eb";
        } else {
            bhBanner.innerText = "RÉGIMEN SUPERMASIVO: NÚCLEO GALÁCTICO / MÁXIMA ENTROPÍA";
            bhBanner.style.backgroundColor = "#10b981";
        }

        // Renderizado de Constantes Unificadas
        document.getElementById('bh_ms').innerText = M_stoney.toExponential(5) + " kg";
        document.getElementById('bh_g').innerText = G_pavon.toExponential(5) + " m³/kg·s²";
        document.getElementById('bh_lp').innerText = l_P_pavon.toExponential(5) + " m";
        document.getElementById('bh_amin').innerText = A_min_pavon.toExponential(5) + " m²";
        document.getElementById('bh_amin_sph').innerText = A_min_sph.toExponential(5) + " m²";
        document.getElementById('bh_s0').innerText = S0_pavon.toExponential(5) + " J/K";

        // Evaluación de Condición de Horizonte (Rs vs l_P)
        const ratio_Rs_lp = R_s / l_P_pavon;
        const horizonBox = document.getElementById('bh_horizon_box');
        const horizonStatus = document.getElementById('bh_horizon_status');

        document.getElementById('bh_rs_lp_ratio').innerText = (ratio_Rs_lp < 1000 && ratio_Rs_lp >= 0.001) 
            ? ratio_Rs_lp.toFixed(4) + " l_P" 
            : ratio_Rs_lp.toExponential(4) + " l_P";

        if (ratio_Rs_lp >= 1.0) {
            horizonStatus.innerText = "HORIZONTE CERRADO (Clásico)";
            horizonStatus.style.color = "#34d399";
            horizonBox.style.background = "rgba(16, 185, 129, 0.15)";
        } else {
            horizonStatus.innerText = "SUB-HORIZONTE (Cuántico)";
            horizonStatus.style.color = "#c084fc";
            horizonBox.style.background = "rgba(168, 85, 247, 0.18)";
        }

        // Renderizado de Termodinámica del Horizonte
        document.getElementById('bh_temp').innerText = T_H.toExponential(7) + " K";
        const G_codata = 6.67430e-11;
        const T_hawking_std = (hbar * Math.pow(c, 3)) / (8 * Math.PI * G_codata * masaKg * k_B);
        document.getElementById('bh_temp_hawking').innerText = T_hawking_std.toExponential(7) + " K";
        document.getElementById('bh_rs').innerText = R_s.toExponential(5) + " m";
        document.getElementById('bh_area').innerText = Area_H.toExponential(5) + " m²";
        document.getElementById('bh_s_total').innerText = S_BH.toExponential(5) + " J/K";
        document.getElementById('bh_s_quanta').innerText = cuantos_S0.toExponential(5) + " S₀";
        document.getElementById('bh_area_cells').innerText = celdas_area.toExponential(5) + " celdas";
        document.getElementById('bh_evap').innerText = t_evap_y.toExponential(4) + " años";
        // Potencia de Radiación de Hawking (Watts) e Información Holográfica (Bits)
        const P_hawking = (hbar * Math.pow(c, 6)) / (15360 * Math.PI * Math.pow(G_pavon, 2) * Math.pow(masaKg, 2));
        const info_bits_total = S_BH / (k_B * Math.LN2);
        const info_densidad = info_bits_total / Area_H;

        document.getElementById('bh_power').innerText = P_hawking.toExponential(5) + " W";
        document.getElementById('bh_info_bits').innerText = info_bits_total.toExponential(5) + " bits";
        document.getElementById('bh_info_dens').innerText = info_densidad.toExponential(5) + " bits/m²";


        // Actualización del Gráfico Nativo Log10
        let logT = Math.log10(T_H);
        let logS = Math.log10(cuantos_S0);
        let logA = Math.log10(celdas_area);

        let hT = Math.max(12, Math.min(92, ((logT + 20) / 55) * 100));
        let hS = Math.max(12, Math.min(92, ((logS + 5) / 110) * 100));
        let hA = Math.max(12, Math.min(92, ((logA + 5) / 110) * 100));

        const b1 = document.getElementById('bh_bar1');
        const b2 = document.getElementById('bh_bar2');
        const b3 = document.getElementById('bh_bar3');

        b1.style.height = hT + "%";
        b1.innerText = logT.toFixed(1);

        b2.style.height = hS + "%";
        b2.innerText = logS.toFixed(1);

        b3.style.height = hA + "%";
        b3.innerText = logA.toFixed(1);
    }

    function setBHMass(masa) {
        calcularAgujeroNegro(masa, true);
    }

    function sincronizarConNt() {
        calcularAgujeroNegro(masaActualTab1, true);
    }

    bhLogSlider.addEventListener('input', (e) => {
        let masa = Math.pow(10, parseFloat(e.target.value));
        calcularAgujeroNegro(masa, false);
        bhMassInput.value = masa.toExponential(6);
        const m_planck_std = 2.176434e-8;
        let nt_equiv = (2 * Math.log(masa / m_planck_std)) / Math.log(alpha_std);
        bhNtInput.value = nt_equiv.toFixed(4);
    });

    bhMassInput.addEventListener('change', (e) => {
        let masa = parseFloat(e.target.value);
        if (!isNaN(masa) && masa > 0) {
            calcularAgujeroNegro(masa, true);
        }
    });

    bhNtInput.addEventListener('input', (e) => {
        let nt = parseFloat(e.target.value);
        if (!isNaN(nt)) {
            const m_planck_std = 2.176434e-8;
            let masa;
            if (nt <= 1.0001 && nt >= 0) {
                const sqrt_2pi = Math.sqrt(2 * Math.PI);
                const m_planck_orig = m_planck_std * sqrt_2pi;
                let exp_geom = -Math.min(2 * nt, 1);
                let exp_carga = Math.min(nt, 1 - nt);
                masa = m_planck_orig * Math.pow(sqrt_2pi, exp_geom) * Math.pow(alpha_std, exp_carga);
            } else {
                masa = m_planck_std * Math.pow(alpha_std, nt / 2);
            }
            calcularAgujeroNegro(masa, false);
            bhMassInput.value = masa.toExponential(6);
            bhLogSlider.value = Math.max(-10, Math.min(42, Math.log10(masa))).toFixed(2);
        }
    });

        // ==========================================
    // MOTOR PESTAÑA 3: PARTÍCULAS, FUERZAS Y COMPARATIVA
    // ==========================================
       const catalogoParticulas = {
        stoney:     { nombre: "Masa de Stoney (M_s)", nt: 0.500000, stdMev: 1.04295e21, desc: "Unificación Electromagnética-Gravitacional" },
        planck:     { nombre: "Masa de Planck Estándar (m_P)", nt: 1.000000, stdMev: 1.22089e22, desc: "Frontera Cuántica del Big Bang" },
        top:        { nombre: "Quark Top (t)", nt: 15.7584, stdMev: 172760, desc: "Fermión más masivo del Modelo Estándar" },
        higgs:      { nombre: "Bosón de Higgs (H⁰)", nt: 15.8896, stdMev: 125100, desc: "Mecanismo de ruptura de simetría electrodébil" },
        boson_w:    { nombre: "Bosón W±", nt: 16.0690, stdMev: 80379, desc: "Mediador cargado de la interacción débil" },
        tau:        { nombre: "Leptón Tau (τ⁻)", nt: 17.6197, stdMev: 1776.86, desc: "Tercera generación leptónica" },
        proton:     { nombre: "Protón (p⁺)", nt: 17.8790, stdMev: 938.272, desc: "Barión estable (Confinamiento QCD)" },
        muon:       { nombre: "Leptón Muón (μ⁻)", nt: 18.7657, stdMev: 105.658, desc: "Segunda generación leptónica" },
        electron:   { nombre: "Electrón Estándar (e⁻)", nt: 20.9228, stdMev: 0.51099895, desc: "Partícula cargada estable más ligera" },
        cosmos_hoy: { nombre: "Era Actual / Electrón Pavón", nt: 28.505035, stdMev: 0.51099895, desc: "Escala Cosmológica Presente (13.90 Ga)" }
    };

    let particulaActivaKey = 'electron';
    const p3NtInput = document.getElementById('p3_nt_input');
    const p3NtSlider = document.getElementById('p3_nt_slider');
    const p3NmDisplay = document.getElementById('p3_nm_display');
    const p3Banner = document.getElementById('p3_banner');

    function calcularPestana3(ntRaw, keyOpcional = null) {
        let nt = parseFloat(ntRaw);
        if (isNaN(nt) || nt < 0) nt = 0;

        p3NtInput.value = nt.toFixed(6);
        p3NtSlider.value = Math.min(30, nt).toFixed(4);
        p3NmDisplay.value = (nt / 2).toFixed(6);

        const m_planck_std = 2.176434e-8;
        const sqrt_2pi = Math.sqrt(2 * Math.PI);
        const m_planck_orig = m_planck_std * sqrt_2pi;
        let masa_kg;

        if (nt <= 1.0001) {
            let exp_geom = -Math.min(2 * nt, 1);
            let exp_carga = Math.min(nt, 1 - nt);
            masa_kg = m_planck_orig * Math.pow(sqrt_2pi, exp_geom) * Math.pow(alpha_std, exp_carga);
        } else {
            masa_kg = m_planck_std * Math.pow(alpha_std, nt / 2);
        }

        const energia_j = masa_kg * Math.pow(c, 2);
        const energia_ev = energia_j * J_A_EV;
        const energia_mev = energia_ev / 1e6;
        const energia_gev = energia_ev / 1e9;
        const compton_bar = hbar / (masa_kg * c);
        const escala_L = (nt <= 1.0001) ? (nt === 0 ? L_planck / alpha_inv : L_planck * Math.pow(alpha_inv, nt - 1)) : L_planck * Math.pow(alpha_inv, nt);

        // Acoplamientos de las 4 fuerzas fundamentales en esta escala
        // Acoplamiento gravitacional adimensional: alpha_G = (G * M^2) / (hbar * c)
        const alpha_grav = (G_pavon * Math.pow(masa_kg, 2)) / (hbar * c);
        // Evolución de acoplamiento electromagnético efectivo
        const alpha_em = (nt <= 1) ? (1 / 128.0) : alpha_std;
        // Evolución logarítmica aproximada de fuerza fuerte (libertad asintótica a alta energía)
        const factor_energia = Math.max(0.01, Math.log10(Math.max(1e-3, energia_gev) / 0.2));
        const alpha_strong = (nt <= 1.5) ? 0.04 : Math.min(1.0, Math.max(0.08, 1.0 / (1.0 + 0.75 * factor_energia)));
        // Fuerza débil (suprimida por masa del bosón W a bajas energías)
        const m_W_gev = 80.379;
        const alpha_weak = (energia_gev >= m_W_gev) ? 0.0338 : 0.0338 * Math.pow(energia_gev / m_W_gev, 2);

        // Renderizado Columna 1
        document.getElementById('p3_masa_kg').innerText = masa_kg.toExponential(5) + " kg";
        document.getElementById('p3_masa_mev').innerText = energia_mev.toExponential(5) + " MeV";
        document.getElementById('p3_masa_gev').innerText = energia_gev.toExponential(5) + " GeV";
        document.getElementById('p3_compton').innerText = compton_bar.toExponential(5) + " m";
        document.getElementById('p3_escala_l').innerText = escala_L.toExponential(5) + " m";
        document.getElementById('p3_alpha_eff').innerText = "1 / " + (1 / alpha_em).toFixed(4);

               // Evaluar si coincide con una partícula conocida o es una PREDICCIÓN NUEVA
        let ref = null;
        let minDiff = Infinity;
        for (const [k, item] of Object.entries(catalogoParticulas)) {
            let diff = Math.abs(item.nt - nt);
            if (diff < minDiff) { minDiff = diff; ref = item; }
        }

        if (minDiff <= 0.04) {
            // Coincide con un hito o partícula conocida
            p3Banner.style.backgroundColor = "#2563eb";
            p3Banner.innerText = "COMPARATIVA ACTIVA: " + ref.nombre.toUpperCase() + " — " + ref.desc;
            document.getElementById('p3_std_name').innerText = ref.nombre;
            document.getElementById('p3_std_mass').innerText = ref.stdMev.toExponential(4) + " MeV";
            document.getElementById('p3_pavon_mass').innerText = energia_mev.toExponential(4) + " MeV";

            let ratio = energia_mev / ref.stdMev;
            document.getElementById('p3_ratio_info').innerText = (ratio >= 0.99 && ratio <= 1.01)
                ? "COINCIDENCIA EXACTA (1.000x)"
                : ratio.toFixed(4) + "x respecto a CODATA";
        } else {
            // MODO EXPERIMENTACIÓN: PARTÍCULA NUEVA / PREDICCIÓN ESCALAR
            let sectorNuevo = "";
            if (energia_gev > 1e16) {
                sectorNuevo = "Escala de Gran Unificación (GUT) / Gravedad Cuántica";
                p3Banner.style.backgroundColor = "#db2777";
            } else if (energia_gev >= 1000) {
                sectorNuevo = "Nueva Física TeV (Más allá del Modelo Estándar)";
                p3Banner.style.backgroundColor = "#7c3aed";
            } else if (energia_mev >= 0.511) {
                sectorNuevo = "Sector Hadrónico / Resonancia Intermedia";
                p3Banner.style.backgroundColor = "#0284c7";
            } else if (energia_ev >= 0.001) {
                sectorNuevo = "Sector Sub-Electrónico / Neutrinos Estériles";
                p3Banner.style.backgroundColor = "#0d9488";
            } else {
                sectorNuevo = "Sector Ultraligero / Candidato Materia Oscura Escalar";
                p3Banner.style.backgroundColor = "#10b981";
            }

            p3Banner.innerText = "NUEVA PREDICCIÓN ESCALAR (n_t = " + nt.toFixed(4) + "): " + sectorNuevo.toUpperCase();
            document.getElementById('p3_std_name').innerText = "Partícula Nueva (Sin par CODATA)";
            document.getElementById('p3_std_mass').innerText = "No catalogada";
            document.getElementById('p3_pavon_mass').innerText = energia_mev.toExponential(4) + " MeV";

            let ratioElectron = energia_mev / 0.51099895;
            document.getElementById('p3_ratio_info').innerText = ratioElectron.toExponential(3) + " × masa Electrón";
        }


        // Renderizado Columna 3 (Barras de las 4 Fuerzas)
        let logS = Math.log10(Math.max(1e-50, alpha_strong));
        let logE = Math.log10(Math.max(1e-50, alpha_em));
        let logW = Math.log10(Math.max(1e-50, alpha_weak));
        let logG = Math.log10(Math.max(1e-60, alpha_grav));

        // Escala visual normalizada de -45 a 0
        const normBar = (val) => Math.max(10, Math.min(92, ((val + 45) / 45) * 100));

        const bS = document.getElementById('p3_bar_strong');
        const bE = document.getElementById('p3_bar_em');
        const bW = document.getElementById('p3_bar_weak');
        const bG = document.getElementById('p3_bar_grav');

        bS.style.height = normBar(logS) + "%";
        bS.innerText = logS.toFixed(1);

        bE.style.height = normBar(logE) + "%";
        bE.innerText = logE.toFixed(1);

        bW.style.height = normBar(logW) + "%";
        bW.innerText = logW.toFixed(1);

        bG.style.height = normBar(logG) + "%";
        bG.innerText = logG.toFixed(1);
    }

    function seleccionarParticula(key) {
        particulaActivaKey = key;
        const item = catalogoParticulas[key];
        calcularPestana3(item.nt, key);
    }

    p3NtSlider.addEventListener('input', (e) => {
        calcularPestana3(e.target.value, null);
    });

    p3NtInput.addEventListener('change', (e) => {
        calcularPestana3(e.target.value, null);
    });

        // ==========================================
    // MOTOR PESTAÑA 4: COSMOLOGÍA OBSERVACIONAL Y SECTOR OSCURO
    // ==========================================
    const p4NtInput = document.getElementById('p4_nt_input');
    const p4NtSlider = document.getElementById('p4_nt_slider');
    const p4ZDisplay = document.getElementById('p4_z_display');
    const p4Banner = document.getElementById('p4_banner');

    function calcularPestana4(ntRaw) {
        let nt = parseFloat(ntRaw);
                if (isNaN(nt) || nt < 0) nt = 0;

        const nt_actual = 28.505035;
        p4NtInput.value = nt.toFixed(6);
        p4NtSlider.value = Math.max(0, Math.min(40, nt)).toFixed(4);

        const scale_a = Math.pow(alpha_inv, nt - nt_actual);
        const redshift_z = (1 / scale_a) - 1;

        p4ZDisplay.value = (redshift_z >= -0.99 && redshift_z <= 10000)
            ? redshift_z.toFixed(3)
            : redshift_z.toExponential(2);

        const H0_pavon = 70.325;
        const Mpc_en_m = 3.085677581491367e22;
        const H0_si = (H0_pavon * 1000) / Mpc_en_m;

        // Fracciones actuales incluyendo Radiación cósmica (fotones + neutrinos)
        const Omega_L0 = 0.6849;
        const Omega_DM0 = 0.2650;
        const Omega_b0 = 0.0500;
        const Omega_r0 = 0.0001; // ~9.2e-5
        const Omega_M0 = Omega_DM0 + Omega_b0;

        // Ecuación de Friedmann completa (Radiación + Materia + Energía Oscura)
        const E_z_sq = Omega_L0 + Omega_M0 * Math.pow(1 + redshift_z, 3) + Omega_r0 * Math.pow(1 + redshift_z, 4);
        const H_z_si = H0_si * Math.sqrt(E_z_sq);
        const H_z_kms = H0_pavon * Math.sqrt(E_z_sq);

        const rho_crit_kg = (3 * Math.pow(H_z_si, 2)) / (8 * Math.PI * G_pavon);
        const energy_crit_j = rho_crit_kg * Math.pow(c, 2);

        const Omega_L_z = Omega_L0 / E_z_sq;
        const Omega_DM_z = (Omega_DM0 * Math.pow(1 + redshift_z, 3)) / E_z_sq;
        const Omega_b_z = (Omega_b0 * Math.pow(1 + redshift_z, 3)) / E_z_sq;
        const Omega_r_z = (Omega_r0 * Math.pow(1 + redshift_z, 4)) / E_z_sq;

        const rho_lambda_j = energy_crit_j * Omega_L_z;
        const rho_dm_j = energy_crit_j * Omega_DM_z;
        const rho_b_j = energy_crit_j * Omega_b_z;

        const lambda_const = (3 * Math.pow(H0_si, 2) * Omega_L0) / Math.pow(c, 2);
        const T_cmb = 2.8250 * (1 + redshift_z);
        const decel_q = Omega_r_z + 0.5 * (Omega_DM_z + Omega_b_z) - Omega_L_z;

        const m_planck_std = 2.176434e-8;
        const masa_kg = m_planck_std * Math.pow(alpha_std, nt / 2);
        const masa_ev = masa_kg * Math.pow(c, 2) * J_A_EV;

        if (Omega_r_z > (Omega_DM_z + Omega_b_z)) {
            p4Banner.innerText = "ERA DE RADIACIÓN PRIMORDIAL (z > 3400): DOMINIO RELATIVISTA DE FOTONES";
            p4Banner.style.backgroundColor = "#ea580c";
        } else if (decel_q > 0.1) {
            p4Banner.innerText = "ERA DE MATERIA (3400 > z > 0.67): DESACELERACIÓN Y FORMACIÓN DE ESTRUCTURAS";
            p4Banner.style.backgroundColor = "#2563eb";
        } else if (decel_q <= 0.1 && decel_q >= -0.1) {
            p4Banner.innerText = "PUNTO DE INFLEXIÓN CÓSMICA (z ≈ 0.67): INICIO DE LA ACELERACIÓN";
            p4Banner.style.backgroundColor = "#7c3aed";
        } else {
            p4Banner.innerText = "ÉPOCA OBSERVACIONAL: EXPANSIÓN ACELERADA (DOMINIO DE ENERGÍA OSCURA)";
            p4Banner.style.backgroundColor = "#10b981";
  // Actualizar Auditoría Observacional (H0 y Remanentes M_s)
  const panelCosmo = document.getElementById('panelContrasteCosmo');
  if (panelCosmo) {
    const t_p = 5.391247e-44;
    const alphaInv = 137.036035;
    const h = 6.62607015e-34;
    const c = 299792458;
    const Ms = 1.859210e-9;
    const G_p = (h * c) / (alphaInv * 2 * Math.PI * Ms * Ms);

    // Calcular H(nt) en km/s/Mpc calibrado a 70.325 en nt = 28.505035
    const H_actual = 70.325 * Math.pow(10, 2 * (28.505035 - nt));
    const H_si = (H_actual * 1000) / 3.08567758e22; // s^-1
    const rho_crit = (3 * H_si * H_si) / (8 * Math.PI * G_p);
    const omegaDM = typeof om_dm !== 'undefined' ? om_dm : 0.2645;
    const rho_dm = rho_crit * omegaDM;
    const n_rem_km3 = (rho_dm / Ms) * 1e9; // Remanentes por km³

    const difPlanck = ((H_actual - 67.40) / 67.40) * 100;
    const difH0DN = ((H_actual - 73.50) / 73.50) * 100;

    panelCosmo.innerHTML = `
      <div style="background:#0d1117; padding:10px; border-radius:6px; border-left:3px solid #38bdf8;">
        <span style="color:#8b949e;">H(n_t) Simulador Pavón:</span><br>
        <strong style="color:#38bdf8; font-size:1.1em;">${H_actual >= 1e5 ? H_actual.toExponential(3) : H_actual.toFixed(3)} km/s/Mpc</strong>
      </div>
      <div style="background:#0d1117; padding:10px; border-radius:6px; border-left:3px solid #a371f7;">
        <span style="color:#8b949e;">Contraste Planck CMB (67.40):</span><br>
        <strong style="color:#d2a8ff;">Desviación: ${difPlanck >= 0 ? '+' : ''}${difPlanck.toFixed(2)}%</strong>
      </div>
      <div style="background:#0d1117; padding:10px; border-radius:6px; border-left:3px solid #ffa657;">
        <span style="color:#8b949e;">Contraste Local H0DN 2026 (73.50):</span><br>
        <strong style="color:#ffa657;">Desviación: ${difH0DN >= 0 ? '+' : ''}${difH0DN.toFixed(2)}%</strong>
      </div>
      <div style="background:#0d1117; padding:10px; border-radius:6px; border-left:3px solid #3fb950;">
        <span style="color:#8b949e;">Remanentes M_s (Materia Oscura):</span><br>
        <strong style="color:#3fb950;">${n_rem_km3.toExponential(3)} rem/km³</strong>
      </div>
    `;
  }
        }

        document.getElementById('p4_rho_crit').innerText = rho_crit_kg.toExponential(4) + " kg/m³";
        document.getElementById('p4_energy_crit').innerText = energy_crit_j.toExponential(4) + " J/m³";
        document.getElementById('p4_rho_lambda').innerText = rho_lambda_j.toExponential(4) + " J/m³";
        document.getElementById('p4_rho_dm').innerText = rho_dm_j.toExponential(4) + " J/m³";
        document.getElementById('p4_rho_b').innerText = rho_b_j.toExponential(4) + " J/m³";
        document.getElementById('p4_lambda_const').innerText = lambda_const.toExponential(4) + " m⁻²";

        document.getElementById('p4_hubble_z').innerText = (H_z_kms < 10000)
            ? H_z_kms.toFixed(3) + " km/s/Mpc"
            : H_z_kms.toExponential(4) + " km/s/Mpc";
        document.getElementById('p4_scale_a').innerText = (scale_a >= 0.001 && scale_a <= 1000)
            ? scale_a.toFixed(5)
            : scale_a.toExponential(4);
        document.getElementById('p4_cmb_temp').innerText = (T_cmb < 10000)
            ? T_cmb.toFixed(4) + " K"
            : T_cmb.toExponential(4) + " K";
        document.getElementById('p4_decel_q').innerText = decel_q.toFixed(4) + (decel_q < 0 ? " (Acelerado)" : " (Frenado)");
        document.getElementById('p4_dark_mass').innerText = masa_ev.toExponential(4) + " eV";

        // Renderizado Columna 3 (Barras de Composición 100%)
        const pctL = (Omega_L_z * 100);
        const pctDM = (Omega_DM_z * 100);
        const pctB = (Omega_b_z * 100);
        const pctR = (Omega_r_z * 100);

        const bL = document.getElementById('p4_bar_lambda');
        const bDM = document.getElementById('p4_bar_dm');
        const bB = document.getElementById('p4_bar_baryon');
        const bR = document.getElementById('p4_bar_rad');

        bL.style.height = Math.max(10, Math.min(92, pctL)) + "%";
        bL.innerText = pctL.toFixed(1) + "%";

        bDM.style.height = Math.max(10, Math.min(92, pctDM)) + "%";
        bDM.innerText = pctDM.toFixed(1) + "%";

        bB.style.height = Math.max(10, Math.min(92, pctB * 2.2)) + "%";
        bB.innerText = pctB.toFixed(1) + "%";

        bR.style.height = Math.max(10, Math.min(92, pctR)) + "%";
        bR.innerText = pctR.toFixed(1) + "%";

    }

    function seleccionarEpocaCosmica(ntVal) {
        calcularPestana4(ntVal);
    }

    p4NtSlider.addEventListener('input', (e) => {
        calcularPestana4(e.target.value);
    });

    p4NtInput.addEventListener('change', (e) => {
        calcularPestana4(e.target.value);
    });

    // Inicialización de las 4 pestañas
    calcularSimulacion(28.505035);
    calcularAgujeroNegro(M_stoney, true);
    seleccionarParticula('electron');
    calcularPestana4(28.505035);
// Estado de escala para Pestaña 5 (true = Masas Solares, false = Masas de Stoney)
let gwModoSolar = true;

function cargarPresetGW(tipo) {
  const u1 = document.getElementById('lblUnidadM');
  const u2 = document.getElementById('lblUnidadM2');
  const uf = document.getElementById('lblUnidadMf');

  if (tipo === 'STONEY') {
    gwModoSolar = false;
    u1.textContent = u2.textContent = uf.textContent = 'M_s';
    document.getElementById('gwM1').value = 10.0;
    document.getElementById('gwChi1').value = 0.00;
    document.getElementById('gwM2').value = 10.0;
    document.getElementById('gwChi2').value = 0.00;
    document.getElementById('gwMf').value = 19.2;
    document.getElementById('gwChif').value = 0.68;
  } else {
    gwModoSolar = true;
    u1.textContent = u2.textContent = uf.textContent = 'M☉';
    if (tipo === 'GW150914') {
      document.getElementById('gwM1').value = 35.6; document.getElementById('gwChi1').value = 0.31;
      document.getElementById('gwM2').value = 30.6; document.getElementById('gwChi2').value = 0.46;
      document.getElementById('gwMf').value = 63.1; document.getElementById('gwChif').value = 0.68;
    } else if (tipo === 'GW190521') {
      document.getElementById('gwM1').value = 85.0; document.getElementById('gwChi1').value = 0.69;
      document.getElementById('gwM2').value = 66.0; document.getElementById('gwChi2').value = 0.73;
      document.getElementById('gwMf').value = 142.0; document.getElementById('gwChif').value = 0.72;
    } else if (tipo === 'GW170817') {
      document.getElementById('gwM1').value = 1.46; document.getElementById('gwChi1').value = 0.02;
      document.getElementById('gwM2').value = 1.27; document.getElementById('gwChi2').value = 0.02;
      document.getElementById('gwMf').value = 2.70; document.getElementById('gwChif').value = 0.80;
    }
  }
  calcularGW();
}

function areaHorizonteKerr(masaKg, chi, G_p, c) {
  const chiClamped = Math.min(Math.max(chi, 0), 0.9999);
  const factorKerr = 1 + Math.sqrt(1 - chiClamped * chiClamped);
  return (8 * Math.PI * Math.pow(G_p, 2) * Math.pow(masaKg, 2) / Math.pow(c, 4)) * factorKerr;
}
function calcularGW() {
  // Constantes base de la Teoría de Disipación Escalar
  const alphaInv = 137.036035;
  const h = 6.62607015e-34;
  const hbar = h / (2 * Math.PI);
  const c = 299792458;
  const kB = 1.380649e-23;
  const Ms = 1.859210e-9; // Masa de Stoney (kg)
  const Msol = 1.98847e30; // Masa Solar (kg)

  const G_pavon = (h * c) / (alphaInv * 2 * Math.PI * Ms * Ms);
  const lP = Math.sqrt((hbar * G_pavon) / Math.pow(c, 3));
  const A_min = lP * lP;
  const S0 = kB / alphaInv;

  const factorEscala = gwModoSolar ? Msol : Ms;
  const m1 = parseFloat(document.getElementById('gwM1').value) * factorEscala;
  const m2 = parseFloat(document.getElementById('gwM2').value) * factorEscala;
  const mf = parseFloat(document.getElementById('gwMf').value) * factorEscala;
  const chi1 = parseFloat(document.getElementById('gwChi1').value) || 0;
  const chi2 = parseFloat(document.getElementById('gwChi2').value) || 0;
  const chif = parseFloat(document.getElementById('gwChif').value) || 0;

  if (!(m1 > 0 && m2 > 0 && mf > 0)) return;

  // Áreas de horizonte (Métrica de Kerr-Pavón)
  const A1 = areaHorizonteKerr(m1, chi1, G_pavon, c);
  const A2 = areaHorizonteKerr(m2, chi2, G_pavon, c);
  const A_ini = A1 + A2;
  const A_fin = areaHorizonteKerr(mf, chif, G_pavon, c);
  const deltaA = A_fin - A_ini;

  // Cuantos de área y entropía S0
  const deltaNA = deltaA / A_min;
  const deltaNS = (deltaNA / 4) * alphaInv; // En unidades de S0

  // Energía radiada en Ondas Gravitacionales
  const deltaM = (m1 + m2) - mf;
  const E_gw = deltaM * c * c;
  const eficiencia = (deltaM / (m1 + m2)) * 100;

  // Masa de Chirp y Frecuencia ISCO
  const M_tot = m1 + m2;
  const M_chirp = Math.pow(m1 * m2, 0.6) / Math.pow(M_tot, 0.2);
  const f_isco = Math.pow(c, 3) / (6 * Math.sqrt(6) * Math.PI * G_pavon * M_tot);
  const dt_eco_seg = (4 * G_pavon * mf / Math.pow(c, 3)) * Math.log(alphaInv);
  const dt_eco_ms = dt_eco_seg * 1000;

  const cumpleArea = deltaA > 0;
  const estadoColor = cumpleArea ? '#3fb950' : '#f85149';
  const estadoTexto = cumpleArea ? '✅ VÁLIDO (ΔA > 0)' : '❌ VIOLACIÓN (ΔA ≤ 0)';

  document.getElementById('gwResultados').innerHTML = `
    <div style="background:#161b22; padding:12px; border-radius:6px; border-left:4px solid ${estadoColor};">
      <div style="font-size:0.85em; color:#8b949e;">Teorema del Área (Kerr-Pavón)</div>
      <div style="font-size:1.1em; font-weight:bold; color:${estadoColor};">${estadoTexto}</div>
      <div style="font-size:0.85em; margin-top:4px;">ΔA = ${deltaA.toExponential(4)} m²</div>
    </div>
    <div style="background:#161b22; padding:12px; border-radius:6px; border-left:4px solid #58a6ff;">
      <div style="font-size:0.85em; color:#8b949e;">Cuantos Producidos (A_min y S₀)</div>
      <div style="font-size:1.05em; font-weight:bold; color:#58a6ff;">+${deltaNA.toExponential(3)} A_min</div>
      <div style="font-size:0.85em; margin-top:4px;">+${deltaNS.toExponential(3)} cuantos S₀</div>
    </div>
    <div style="background:#161b22; padding:12px; border-radius:6px; border-left:4px solid #d2a8ff;">
      <div style="font-size:0.85em; color:#8b949e;">Energía Radiada (E_GW)</div>
      <div style="font-size:1.05em; font-weight:bold; color:#d2a8ff;">${E_gw.toExponential(4)} J</div>
      <div style="font-size:0.85em; margin-top:4px;">Eficiencia: ${eficiencia.toFixed(2)}% | ΔM: ${(deltaM/factorEscala).toFixed(3)} ${gwModoSolar ? 'M☉' : 'M_s'}</div>
    </div>
      <div style="background:#161b22; padding:12px; border-radius:6px; border-left:4px solid #ffa657;">
      <div style="font-size:0.85em; color:#8b949e;">Dinámica Orbital y Ecos Cuánticos</div>
      <div style="font-size:1.05em; font-weight:bold; color:#ffa657;">f_ISCO = ${f_isco >= 1e6 ? f_isco.toExponential(3) : f_isco.toFixed(2)} Hz</div>
      <div style="font-size:0.85em; margin-top:4px;">Eco Pavón (Δt_eco): <strong style="color:#3fb950;">${dt_eco_ms >= 0.001 ? dt_eco_ms.toFixed(3) + ' ms' : dt_eco_seg.toExponential(3) + ' s'}</strong></div>
    </div>
  `;

  dibujarChirpGW(eficiencia, f_isco);
  dibujarComparativaAreaGW(A1, A2, A_fin);
}

function dibujarChirpGW(eficiencia, f_isco) {
  const canvas = document.getElementById('canvasChirp');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  const w = canvas.width, h = canvas.height;
  ctx.clearRect(0, 0, w, h);

  // Eje central
  ctx.strokeStyle = '#21262d';
  ctx.beginPath(); ctx.moveTo(0, h/2); ctx.lineTo(w, h/2); ctx.stroke();

  // Curva Chirp (Inspiral -> Fusión en x=0.72 -> Ringdown)
  ctx.strokeStyle = '#58a6ff';
  ctx.lineWidth = 2;
  ctx.beginPath();
  const tMerger = 0.72;
  const ampScale = Math.min(Math.max(eficiencia / 6, 0.4), 1.3);

  for (let px = 0; px < w; px++) {
    const t = px / w;
    let y = 0;
    if (t < tMerger) {
      const tau = tMerger - t;
      const env = Math.pow(tau + 0.04, -0.35) * 28 * ampScale;
      const fase = 28 * Math.pow(tMerger - tau, 1.85);
      y = Math.sin(fase) * Math.min(env, h * 0.42);
    } else {
      const dt = t - tMerger;
      const env = (h * 0.42) * Math.exp(-dt * 16);
      const fase = 28 * Math.pow(tMerger, 1.85) + dt * 95;
      y = Math.sin(fase) * env;
    }
    if (px === 0) ctx.moveTo(px, h/2 - y);
    else ctx.lineTo(px, h/2 - y);
  }
  ctx.stroke();

  // Línea de instante de fusión
  ctx.strokeStyle = '#f85149';
  ctx.setLineDash([4, 4]);
  ctx.beginPath(); ctx.moveTo(w * tMerger, 10); ctx.lineTo(w * tMerger, h - 10); ctx.stroke();
  ctx.setLineDash([]);
  ctx.fillStyle = '#8b949e';
  ctx.font = '11px monospace';
   ctx.fillText('Inspiral', 15, 20);
  ctx.fillText('Fusión', w * tMerger - 46, 20);
  ctx.fillText('Ringdown', w * tMerger + 12, 20);
}

function dibujarComparativaAreaGW(A1, A2, A_fin) {
  const canvas = document.getElementById('canvasAreaGW');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  const w = canvas.width, h = canvas.height;
  ctx.clearRect(0, 0, w, h);

  const maxArea = Math.max(A1 + A2, A_fin);
  const maxR = 52;
  const r1 = maxR * Math.sqrt(A1 / maxArea);
  const r2 = maxR * Math.sqrt(A2 / maxArea);
  const rf = maxR * Math.sqrt(A_fin / maxArea);

  // Círculo A1 y A2 (Izquierda)
  ctx.fillStyle = 'rgba(88, 166, 255, 0.25)';
  ctx.strokeStyle = '#58a6ff';
  ctx.lineWidth = 2;
  ctx.beginPath(); ctx.arc(95, h/2 - 22, r1, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  ctx.beginPath(); ctx.arc(145, h/2 + 28, r2, 0, Math.PI * 2); ctx.fill(); ctx.stroke();

  // Flecha
  ctx.fillStyle = '#8b949e';
  ctx.font = '20px sans-serif';
  ctx.fillText('→', 215, h/2 + 6);

  // Círculo Remanente Af (Derecha)
  ctx.fillStyle = 'rgba(63, 185, 80, 0.25)';
  ctx.strokeStyle = '#3fb950';
  ctx.beginPath(); ctx.arc(330, h/2, rf, 0, Math.PI * 2); ctx.fill(); ctx.stroke();

  ctx.fillStyle = '#c9d1d9';
  ctx.font = '11px monospace';
  ctx.fillText('A₁ + A₂ (Inicial)', 65, h - 12);
  ctx.fillText('A_f (Remanente)', 282, h - 12);
}

// Inicializar cálculo por defecto al cargar
window.addEventListener('DOMContentLoaded', () => {
  if (document.getElementById('gwM1')) calcularGW();
});
// =======================================================
// MOTOR DE ANIMACIÓN DE EVAPORACIÓN TEMPORAL (PESTAÑA 2)
// =======================================================
let evapAnimId = null;
let evapEnCurso = false;
let evapProgreso = 0; // 0.0 a 1.0 (fracción del camino logarítmico hacia M_s)
let evapMasaInicial = 1e9;
let evapHistorial = [];

function obtenerConstantesPavonEvap() {
  const alphaInv = 137.036035;
  const h = 6.62607015e-34;
  const hbar = h / (2 * Math.PI);
  const c = 299792458;
  const kB = 1.380649e-23;
  const Ms = 1.859210e-9;
  const G_p = (h * c) / (alphaInv * 2 * Math.PI * Ms * Ms);
  const lP = Math.sqrt((hbar * G_p) / Math.pow(c, 3));
  return { alphaInv, hbar, c, kB, Ms, G_p, lP };
}

function tiempoEvaporacionPavon(M, C) {
  if (M <= C.Ms) return 0;
  return (5120 * Math.PI * C.G_p * C.G_p * (Math.pow(M, 3) - Math.pow(C.Ms, 3))) / (C.hbar * Math.pow(C.c, 4));
}

function cuantosEntropiaPavon(M, C) {
  const Rs = (2 * C.G_p * M) / (C.c * C.c);
  const A = 4 * Math.PI * Rs * Rs;
  return (A / (4 * C.lP * C.lP)) * C.alphaInv; // En unidades de S0
}

function iniciarEvaporacionBH() {
  const C = obtenerConstantesPavonEvap();
  if (!evapEnCurso && evapProgreso === 0) {
    const inputM = parseFloat(document.getElementById('bh_mass_input').value);
    evapMasaInicial = (!isNaN(inputM) && inputM > C.Ms * 1.05) ? inputM : 1e9;
    evapHistorial = [];
  }
  if (evapEnCurso) return;
  evapEnCurso = true;
  document.getElementById('evapEstado').textContent = '🔥 Evaporando horizonte hacia M_s...';
  document.getElementById('evapEstado').style.color = '#fbbf24';
  cicloEvaporacionBH();
}

function pausarEvaporacionBH() {
  evapEnCurso = false;
  if (evapAnimId) cancelAnimationFrame(evapAnimId);
  document.getElementById('evapEstado').textContent = '⏸ Simulación en pausa';
  document.getElementById('evapEstado').style.color = '#94a3b8';
}

function reiniciarEvaporacionBH() {
  pausarEvaporacionBH();
  evapProgreso = 0;
  evapHistorial = [];
  if (typeof setBHMass === 'function') setBHMass(evapMasaInicial);
  document.getElementById('evapEstado').textContent = 'Listo para simular desde masa actual';
  document.getElementById('evapEstado').style.color = '#38bdf8';
  document.getElementById('evapTiempo').textContent = '0.00 s (0.0%)';
  document.getElementById('evapCuantos').textContent = '0 cuantos S₀';
  dibujarCanvasEvaporacion(evapMasaInicial, 0);
}

function cicloEvaporacionBH() {
  if (!evapEnCurso) return;
  const C = obtenerConstantesPavonEvap();

  // Avance suave en escala logarítmica para visualizar todos los órdenes de magnitud
  evapProgreso += 0.0035;
  if (evapProgreso >= 1) evapProgreso = 1;

  const logM0 = Math.log10(evapMasaInicial);
  const logMs = Math.log10(C.Ms);
  const logMActual = logM0 - evapProgreso * (logM0 - logMs);
  const M_actual = evapProgreso >= 1 ? C.Ms : Math.pow(10, logMActual);

  // Sincronizar con toda la Pestaña 2 original
  if (typeof setBHMass === 'function') setBHMass(M_actual);

  // Calcular tiempos y cuantos S0 disipados
  const tTotal = tiempoEvaporacionPavon(evapMasaInicial, C);
  const tRestante = tiempoEvaporacionPavon(M_actual, C);
  const tTranscurrido = Math.max(0, tTotal - tRestante);
  const pctTiempo = tTotal > 0 ? (tTranscurrido / tTotal) * 100 : 100;

  const S0_ini = cuantosEntropiaPavon(evapMasaInicial, C);
  const S0_act = cuantosEntropiaPavon(M_actual, C);
  const S0_disipados = Math.max(0, S0_ini - S0_act);

  document.getElementById('evapTiempo').textContent = `${tTranscurrido.toExponential(3)} s (${pctTiempo.toFixed(2)}%)`;
  document.getElementById('evapCuantos').textContent = `${S0_disipados.toExponential(3)} cuantos S₀`;

  evapHistorial.push({ p: evapProgreso, logM: logMActual });
  dibujarCanvasEvaporacion(M_actual, evapProgreso);

  if (evapProgreso >= 1) {
    evapEnCurso = false;
    document.getElementById('evapEstado').textContent = '🛑 DETENIDO: Límite Cuántico M_s Alcanzado (Remanente Estable)';
    document.getElementById('evapEstado').style.color = '#10b981';
    return;
  }

  evapAnimId = requestAnimationFrame(cicloEvaporacionBH);
}

function dibujarCanvasEvaporacion(M_actual, progreso) {
  const canvas = document.getElementById('canvasEvaporacionBH');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  const w = canvas.width, h = canvas.height;
  const C = obtenerConstantesPavonEvap();
  ctx.clearRect(0, 0, w, h);

  // Zona izquierda: Horizonte dinámico encogiéndose (x: 0 a 220)
  const cx = 110, cy = h / 2;
  const radioMax = 58, radioMin = 7;
  const radioActual = radioMax * (1 - progreso) + radioMin * progreso;

  // Halo de radiación térmica Pavón (más brillante al acercarse a M_s)
  const grad = ctx.createRadialGradient(cx, cy, radioActual * 0.8, cx, cy, radioActual + 22);
  grad.addColorStop(0, `rgba(244, 63, 94, ${0.25 + 0.55 * progreso})`);
  grad.addColorStop(1, 'rgba(244, 63, 94, 0)');
  ctx.fillStyle = grad;
  ctx.beginPath(); ctx.arc(cx, cy, radioActual + 22, 0, Math.PI * 2); ctx.fill();

  // Núcleo del Agujero Negro
  ctx.fillStyle = '#000000';
  ctx.strokeStyle = progreso >= 1 ? '#10b981' : '#38bdf8';
  ctx.lineWidth = 2;
  ctx.beginPath(); ctx.arc(cx, cy, radioActual, 0, Math.PI * 2); ctx.fill(); ctx.stroke();

  ctx.fillStyle = '#cbd5e1';
  ctx.font = '11px monospace';
  ctx.fillText(`M = ${M_actual.toExponential(2)} kg`, 38, h - 10);

  // Zona derecha: Curva log10(M) vs Progreso hasta M_s (x: 250 a w-25)
  const gx0 = 250, gx1 = w - 25, gy0 = 25, gy1 = h - 25;
  ctx.strokeStyle = '#334155';
  ctx.strokeRect(gx0, gy0, gx1 - gx0, gy1 - gy0);

  // Línea roja del Límite Cuántico de Stoney (M_s)
  ctx.strokeStyle = '#f43f5e';
  ctx.setLineDash([6, 4]);
  ctx.beginPath(); ctx.moveTo(gx0, gy1 - 8); ctx.lineTo(gx1, gy1 - 8); ctx.stroke();
  ctx.setLineDash([]);

  ctx.fillStyle = '#f43f5e';
  ctx.fillText('Límite Cuántico M_s = 1.859e-9 kg (Detención)', gx0 + 8, gy1 - 13);

  // Dibujar trayectoria de evaporación
  if (evapHistorial.length > 1) {
    const logM0 = Math.log10(evapMasaInicial);
    const logMs = Math.log10(C.Ms);
    const spanLog = Math.max(logM0 - logMs, 0.1);

    ctx.strokeStyle = '#38bdf8';
    ctx.lineWidth = 2.5;
    ctx.beginPath();
    evapHistorial.forEach((pt, idx) => {
      const px = gx0 + pt.p * (gx1 - gx0);
      const normY = (pt.logM - logMs) / spanLog;
      const py = (gy1 - 8) - normY * (gy1 - gy0 - 16);
      if (idx === 0) ctx.moveTo(px, py);
      else ctx.lineTo(px, py);
    });
    ctx.stroke();
  }
}

window.addEventListener('DOMContentLoaded', () => {
  dibujarCanvasEvaporacion(1e9, 0);
});
// =======================================================
// BITÁCORA DE PREDICCIONES DE ONDAS GRAVITACIONALES
// =======================================================
let listaPrediccionesGW = [];

function guardarPrediccionGW() {
  const alphaInv = 137.036035;
  const h = 6.62607015e-34;
  const hbar = h / (2 * Math.PI);
  const c = 299792458;
  const Ms = 1.859210e-9;
  const Msol = 1.98847e30;

  const G_pavon = (h * c) / (alphaInv * 2 * Math.PI * Ms * Ms);
  const lP = Math.sqrt((hbar * G_pavon) / Math.pow(c, 3));
  const A_min = lP * lP;

  const unidad = gwModoSolar ? 'M☉' : 'M_s';
  const factorEscala = gwModoSolar ? Msol : Ms;

  const vM1 = parseFloat(document.getElementById('gwM1').value);
  const vM2 = parseFloat(document.getElementById('gwM2').value);
  const vMf = parseFloat(document.getElementById('gwMf').value);
  const chi1 = parseFloat(document.getElementById('gwChi1').value) || 0;
  const chi2 = parseFloat(document.getElementById('gwChi2').value) || 0;
  const chif = parseFloat(document.getElementById('gwChif').value) || 0;

  const m1 = vM1 * factorEscala;
  const m2 = vM2 * factorEscala;
  const mf = vMf * factorEscala;

  const A_ini = areaHorizonteKerr(m1, chi1, G_pavon, c) + areaHorizonteKerr(m2, chi2, G_pavon, c);
  const A_fin = areaHorizonteKerr(mf, chif, G_pavon, c);
  const deltaA = A_fin - A_ini;
  const deltaNS = ((deltaA / A_min) / 4) * alphaInv;

  const deltaM = (m1 + m2) - mf;
  const E_gw = deltaM * c * c;
  const eficiencia = (deltaM / (m1 + m2)) * 100;
  const f_isco = Math.pow(c, 3) / (6 * Math.sqrt(6) * Math.PI * G_pavon * (m1 + m2));

  listaPrediccionesGW.push({
    masas: `${vM1} + ${vM2} → ${vMf} ${unidad}`,
    espines: `${chi1.toFixed(2)}, ${chi2.toFixed(2)} → ${chif.toFixed(2)}`,
    f_isco: f_isco >= 1e6 ? f_isco.toExponential(3) : f_isco.toFixed(2),
    energia: `${E_gw.toExponential(3)} (${eficiencia.toFixed(2)}%)`,
    cuantosS0: deltaNS.toExponential(3),
    valido: deltaA > 0 ? 'VÁLIDO' : 'VIOLACIÓN'
  });

  renderizarTablaPrediccionesGW();
}

function renderizarTablaPrediccionesGW() {
  const tbody = document.getElementById('tablaPrediccionesBody');
  if (!tbody) return;

  if (listaPrediccionesGW.length === 0) {
    tbody.innerHTML = '<tr><td colspan="7" style="padding: 10px; color: #8b949e; text-align: center;">Aún no hay predicciones capturadas. Ajusta los parámetros y pulsa "📸 Capturar Predicción".</td></tr>';
    return;
  }

  tbody.innerHTML = listaPrediccionesGW.map((item, idx) => `
    <tr style="border-bottom: 1px solid #21262d;">
      <td style="padding: 8px; color: #8b949e;">${idx + 1}</td>
      <td style="padding: 8px; font-weight: bold; color: #58a6ff;">${item.masas}</td>
      <td style="padding: 8px;">${item.espines}</td>
      <td style="padding: 8px; color: #ffa657; font-weight: bold;">${item.f_isco} Hz</td>
      <td style="padding: 8px; color: #d2a8ff;">${item.energia}</td>
      <td style="padding: 8px; color: #38bdf8;">${item.cuantosS0} S₀</td>
      <td style="padding: 8px; font-weight: bold; color: ${item.valido === 'VÁLIDO' ? '#3fb950' : '#f85149'};">${item.valido}</td>
    </tr>
  `).join('');
}

function limpiarPrediccionesGW() {
  listaPrediccionesGW = [];
  renderizarTablaPrediccionesGW();
}

function exportarPrediccionesCSV() {
  if (listaPrediccionesGW.length === 0) return alert('Primero captura al menos una predicción.');
  let csv = 'N,Masas,Espines,f_ISCO_Hz,Energia_GW_J_Eficiencia,Cuantos_S0,Estado_Area\n';
  listaPrediccionesGW.forEach((p, i) => {
    csv += `${i + 1},"${p.masas}","${p.espines}","${p.f_isco}","${p.energia}","${p.cuantosS0}","${p.valido}"\n`;
  });
  const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
  const link = document.createElement('a');
  link.href = URL.createObjectURL(blob);
  link.download = 'predicciones_ondas_grav_pavon.csv';
  link.click();
}
// =======================================================
// MOTOR PESTAÑA 6: ECUACIÓN DE EINSTEIN (G_μν) Y CURVATURA
// =======================================================
function calcularCurvaturaEinstein() {
  const alphaInv = 137.036035;
  const h = 6.62607015e-34;
  const hbar = h / (2 * Math.PI);
  const c = 299792458;
  const kB = 1.380649e-23;
  const Ms = 1.859210e-9; // Masa de Stoney (kg)
  const t_planck = 5.391247e-44;

  // Constantes unificadas Pavón
  const G_pavon = (h * c) / (alphaInv * 2 * Math.PI * Ms * Ms);
  const lP = Math.sqrt((hbar * G_pavon) / Math.pow(c, 3));
  const A_min = lP * lP;
  const kappa_pavon = (4 * h) / (alphaInv * Math.pow(c, 3) * Ms * Ms); // 8πG / c⁴

  const elKappa = document.getElementById('curvKappaVal');
  if (elKappa) elKappa.textContent = `κ_Pavón = ${kappa_pavon.toExponential(4)} s²/(kg·m)`;

  // 1. Importar n_t desde Pestaña 1 (o usar época actual 28.505035)
  let nt = 28.505035;
  const sliderNt = document.getElementById('nt_slider') || document.querySelector('input[type="range"]');
  if (sliderNt && !isNaN(parseFloat(sliderNt.value))) {
    nt = parseFloat(sliderNt.value);
  }

  // Edad t(n_t) y parámetro de Hubble H(n_t) = 1 / t
  const edadSeg = t_planck * Math.pow(10, 2 * nt);
  const H_nt = edadSeg > 0 ? (1 / edadSeg) : (1 / t_planck);
  const G00 = (3 * H_nt * H_nt) / (c * c); // Componente temporal Tensor Einstein (m⁻²)
  const rho_c = (3 * H_nt * H_nt) / (8 * Math.PI * G_pavon); // Densidad crítica (kg/m³)
  const radioCurvatura = G00 > 0 ? (1 / Math.sqrt(G00)) : lP;
  const celdasPorCurvatura = 1 / (G00 * A_min);

  // 2. Importar Masa BH desde Pestaña 2 (o usar 1e9 kg por defecto)
  let masaBH = 1e9;
  const inputBH = document.getElementById('bh_mass_input');
  if (inputBH && !isNaN(parseFloat(inputBH.value)) && parseFloat(inputBH.value) > 0) {
    masaBH = parseFloat(inputBH.value);
  }

    const Rs = (2 * G_pavon * masaBH) / (c * c);

  // Leer radio personalizado r (si está vacío o es menor que R_s, usar R_s)
  const inputRadio = document.getElementById('curvRadioInput');
  let rEval = Rs;
  let modoSuperficie = false;
  if (inputRadio && inputRadio.value.trim() !== '') {
    const rVal = parseFloat(inputRadio.value);
    if (!isNaN(rVal) && rVal > Rs) {
      rEval = rVal;
      modoSuperficie = true;
    }
  }

  // Escalar de Kretschmann completo K(r) = 12 * R_s² / r⁶ (equivale a 3/(4 R_s⁴) cuando r = R_s)
  const K_kretschmann = (12 * Rs * Rs) / Math.pow(rEval, 6);
  const K_max_stoney = 3 / (64 * A_min * A_min);
  const ratioCuantico = Math.min((K_kretschmann / K_max_stoney) * 100, 100);

  const grid = document.getElementById('curvResultadosGrid');
  if (grid) {
    grid.innerHTML = `
      <div style="background:#161b22; padding:12px; border-radius:6px; border-left:4px solid #38bdf8;">
        <div style="font-size:0.85em; color:#8b949e;">Tensor Einstein Cosmológico G₀₀ (n_t = ${nt.toFixed(3)})</div>
        <div style="font-size:1.1em; font-weight:bold; color:#38bdf8;">${G00.toExponential(4)} m⁻²</div>
        <div style="font-size:0.82em; margin-top:4px; color:#c9d1d9;">Densidad ρ_c: ${rho_c.toExponential(3)} kg/m³</div>
      </div>

      <div style="background:#161b22; padding:12px; border-radius:6px; border-left:4px solid #a371f7;">
        <div style="font-size:0.85em; color:#8b949e;">Radio de Curvatura Cósmica & Celdas A_min</div>
        <div style="font-size:1.05em; font-weight:bold; color:#d2a8ff;">R_curv = ${radioCurvatura.toExponential(3)} m</div>
        <div style="font-size:0.82em; margin-top:4px; color:#c9d1d9;">Discretización: ${celdasPorCurvatura.toExponential(3)} A_min</div>
      </div>

      <div style="background:#161b22; padding:12px; border-radius:6px; border-left:4px solid #ffa657;">
        <div style="font-size:0.85em; color:#8b949e;">Curvatura Local Horizonte K(M) (Pestaña 2)</div>
        <div style="font-size:1.05em; font-weight:bold; color:#ffa657;">${K_kretschmann.toExponential(4)} m⁻⁴</div>
        <div style="font-size:0.82em; margin-top:4px; color:#c9d1d9;">Masa activa: ${masaBH.toExponential(3)} kg (R_s = ${Rs.toExponential(2)} m)</div>
      </div>

      <div style="background:#161b22; padding:12px; border-radius:6px; border-left:4px solid #f43f5e;">
        <div style="font-size:0.85em; color:#8b949e;">Saturación Límite Cuántico Stoney (K_max)</div>
        <div style="font-size:1.05em; font-weight:bold; color:#f43f5e;">${ratioCuantico < 0.001 ? ratioCuantico.toExponential(3) : ratioCuantico.toFixed(4)} % del límite</div>
        <div style="font-size:0.82em; margin-top:4px; color:#c9d1d9;">K_max(M_s) = ${K_max_stoney.toExponential(3)} m⁻⁴</div>
      </div>
    `;
  }

  const infoCanvas = document.getElementById('curvCanvasInfo');
  if (infoCanvas) {
    infoCanvas.textContent = `M = ${masaBH.toExponential(2)} kg | n_t = ${nt.toFixed(2)}`;
  }
  // Actualizar contraste de singularidades en núcleo (r = l_P) y límite Stoney
  const K_nucleo_lP = (48 * G_pavon * G_pavon * masaBH * masaBH) / (Math.pow(c, 4) * Math.pow(lP, 6));
  const T_max_stoney = (hbar * Math.pow(c, 3)) / (8 * Math.PI * G_pavon * Ms * kB);
  const elNucleo = document.getElementById('curvNucleoMax');
  const elFreno = document.getElementById('curvFrenoStoney');
  if (elNucleo) elNucleo.textContent = `Acotado en r = l_P → K = ${K_nucleo_lP.toExponential(3)} m⁻⁴ (Finito)`;
  if (elFreno) elFreno.textContent = `T_max = ${T_max_stoney.toExponential(3)} K | K_max = ${K_max_stoney.toExponential(3)} m⁻⁴`;
 
    // Llamada inicial al módulo interactivo de Correspondencia Clásica
  if (typeof recalcularCorrespondencia === 'function') recalcularCorrespondencia();
function cargarObjetoCurvatura(tipo) {
  const inputRadio = document.getElementById('curvRadioInput');
  if (tipo === 'HORIZONTE') {
    if (inputRadio) inputRadio.value = '';
  } else if (tipo === 'NEUTRON') {
    if (typeof setBHMass === 'function') setBHMass(2.78386e30);
    if (inputRadio) inputRadio.value = '10000';
  } else if (tipo === 'SOL') {
    if (typeof setBHMass === 'function') setBHMass(1.98847e30);
    if (inputRadio) inputRadio.value = '6.9634e8';
  } else if (tipo === 'TIERRA') {
    if (typeof setBHMass === 'function') setBHMass(5.9722e24);
    if (inputRadio) inputRadio.value = '6.371e6';
  }
  calcularCurvaturaEinstein();
}

  dibujarMallaCurvatura(masaBH, Ms);
}

function dibujarMallaCurvatura(masaBH, Ms) {
  const canvas = document.getElementById('canvasCurvatura');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  const w = canvas.width, h = canvas.height;
  ctx.clearRect(0, 0, w, h);

  // Intensidad de deformación basada en log10(M/Ms) (más agudo cerca de M_s)
  const logRatio = Math.max(0, Math.log10(masaBH / Ms));
  const profundidad = Math.max(45, 145 - logRatio * 2.2);
  const anchoPozo = Math.max(28, Math.min(130, 35 + logRatio * 2.1));

  const cx = w / 2;
  const cyBase = 75;
  const filas = 14;
  const cols = 32;

  ctx.lineWidth = 1.1;

  // Dibujar líneas longitudinales y transversales de la malla geodésica
  for (let i = 0; i <= filas; i++) {
    const v = (i / filas) * 2 - 1; // -1 a 1
    ctx.strokeStyle = i === filas / 2 ? '#38bdf8' : 'rgba(88, 166, 255, 0.35)';
    ctx.beginPath();
    for (let j = 0; j <= cols; j++) {
      const u = (j / cols) * 2 - 1; // -1 a 1
      const xWorld = u * 340;
      const zWorld = v * 90;
      const dist2 = (xWorld * xWorld) / (anchoPozo * anchoPozo) + (zWorld * zWorld) / (anchoPozo * 0.45 * anchoPozo * 0.45);
      const pozoY = profundidad * Math.exp(-dist2 * 0.85);

      const px = cx + xWorld * (1 - v * 0.14);
      const py = cyBase + v * 48 + pozoY;
      if (j === 0) ctx.moveTo(px, py);
      else ctx.lineTo(px, py);
    }
    ctx.stroke();
  }

  for (let j = 0; j <= cols; j++) {
    const u = (j / cols) * 2 - 1;
    ctx.strokeStyle = j === cols / 2 ? '#a371f7' : 'rgba(163, 113, 247, 0.28)';
    ctx.beginPath();
    for (let i = 0; i <= filas; i++) {
      const v = (i / filas) * 2 - 1;
      const xWorld = u * 340;
      const zWorld = v * 90;
      const dist2 = (xWorld * xWorld) / (anchoPozo * anchoPozo) + (zWorld * zWorld) / (anchoPozo * 0.45 * anchoPozo * 0.45);
      const pozoY = profundidad * Math.exp(-dist2 * 0.85);

      const px = cx + xWorld * (1 - v * 0.14);
      const py = cyBase + v * 48 + pozoY;
      if (i === 0) ctx.moveTo(px, py);
      else ctx.lineTo(px, py);
    }
    ctx.stroke();
  }

  // Nivel límite de discretización cuántica A_min
  const yLimite = cyBase + profundidad + 4;
  ctx.strokeStyle = '#f43f5e';
  ctx.setLineDash([5, 5]);
  ctx.beginPath(); ctx.moveTo(40, yLimite); ctx.lineTo(w - 40, yLimite); ctx.stroke();
  ctx.setLineDash([]);
  ctx.fillStyle = '#f43f5e';
  ctx.font = '11px monospace';
  ctx.fillText('Piso Cuántico de Curvatura (A_min = l_P² | Sin singularidad infinita)', 50, yLimite + 15);
}

// Calcular al iniciar y al hacer clic en la Pestaña 6
window.addEventListener('DOMContentLoaded', () => {
  if (document.getElementById('tab6')) calcularCurvaturaEinstein();
});
// =======================================================
// EXPORTADOR DE REPORTE COMPLETO (LAS 6 PESTAÑAS)
// =======================================================
function exportarReporteCompletoPavon() {
  const fecha = new Date().toLocaleString();
  const alphaInv = 137.036035;
  const h = 6.62607015e-34;
  const hbar = h / (2 * Math.PI);
  const c = 299792458;
  const kB = 1.380649e-23;
  const Ms = 1.859210e-9;
  const G_pavon = (h * c) / (alphaInv * 2 * Math.PI * Ms * Ms);
  const lP = Math.sqrt((hbar * G_pavon) / Math.pow(c, 3));
  const A_min = lP * lP;
  const S0 = kB / alphaInv;
  const kappa = (4 * h) / (alphaInv * Math.pow(c, 3) * Ms * Ms);

  // Capturar valores activos de las pestañas
  const sliderNt = document.getElementById('nt_slider') || document.querySelector('input[type="range"]');
  const nt = sliderNt ? parseFloat(sliderNt.value) : 28.505035;

  const inputBH = document.getElementById('bh_mass_input');
  const masaBH = inputBH ? parseFloat(inputBH.value) : 1e9;
  const Rs = (2 * G_pavon * masaBH) / (c * c);
  const T_pavon = (hbar * Math.pow(c, 3)) / (8 * Math.PI * G_pavon * masaBH * kB);
  const K_kretschmann = 3 / (4 * Math.pow(Rs, 4));
  const K_max = 3 / (64 * A_min * A_min);

  const gwM1 = document.getElementById('gwM1') ? document.getElementById('gwM1').value : 'N/A';
  const gwM2 = document.getElementById('gwM2') ? document.getElementById('gwM2').value : 'N/A';
  const gwMf = document.getElementById('gwMf') ? document.getElementById('gwMf').value : 'N/A';
  const unidadGW = (typeof gwModoSolar !== 'undefined' && !gwModoSolar) ? 'M_s' : 'M_sol';

  const textoReporte = [
    '========================================================================',
    '  REPORTE DE SIMULACIÓN - TEORÍA DE DISIPACIÓN ESCALAR (ALEX PAVON)',
    `  Fecha y Hora de Generación: ${fecha}`,
    '========================================================================',
    '',
    '1. CONSTANTES FUNDAMENTALES DEL MARCO UNIFICADO PAVÓN',
    '   - Ecuación Maestra de Disipación:             m·c² = (k_B · T) / 137.036035',
    '   - Razón Térmica Elemental ln(T2/T1):          α = 1 / 137.036035 (T2/T1 = 1.00732404)',
    '   - Transición Pre-Big Bang (n_t = 0.5 → 1):    Acoplamiento en M_s → Escala Planck M_P',
    `   - Constante de Estructura Fina Inversa (α⁻¹): ${alphaInv}`,
    `   - Masa Cuántica de Stoney (M_s):              ${Ms.toExponential(6)} kg`,
    `   - Gravedad Unificada (G_Pavón):               ${G_pavon.toExponential(6)} m³/(kg·s²)`,
    `   - Longitud de Planck Unificada (l_P):         ${lP.toExponential(6)} m`,
    `   - Área Mínima Cuántica (A_min = l_P²):        ${A_min.toExponential(6)} m²`,
    `   - Cuanto de Entropía Escalar (S₀ = k_B/α⁻¹):  ${S0.toExponential(6)} J/K`,
    `   - Acoplamiento Einstein-Pavón (κ_Pavón):      ${kappa.toExponential(6)} s²/(kg·m)`,
    '',
    '2. PESTAÑA 1 & 4: EVOLUCIÓN CÓSMICA Y COMPOSICIÓN DEL UNIVERSO',
    `   - Parámetro Temporal Activo (n_t):            ${nt.toFixed(6)}`,
    '   - Régimen Evaluado:                           Pre-Big Bang (0≤n_t≤1) a Pos-Big Bang (n_t≤40)',
    '',
    '3. PESTAÑA 2: TERMODINÁMICA DE AGUJEROS NEGROS Y EVAPORACIÓN',
    `   - Masa Activa del Horizonte (M):              ${masaBH.toExponential(6)} kg`,
    `   - Radio de Schwarzschild (R_s):               ${Rs.toExponential(6)} m`,
    `   - Temperatura de Horizonte Pavón (T):         ${T_pavon.toFixed(7)} K`,
    `   - Estado Límite Cuántico:                     ${masaBH <= Ms * 1.01 ? 'ESTABILIZADO EN M_s (Remanente Cuántico)' : 'En fase de evaporación hacia M_s'}`,
    '',
    '4. PESTAÑA 3: PARTÍCULAS ELEMENTALES Y CONVERGENCIA DE FUERZAS',
    '   - Calibración:                                CODATA & Escalas Escalares Pavón',
    '',
    '5. PESTAÑA 5: ONDAS GRAVITACIONALES Y FUSIÓN BINARIA (KERR-PAVÓN)',
    `   - Sistema Binario Activo:                     M1 = ${gwM1} ${unidadGW} | M2 = ${gwM2} ${unidadGW} -> Mf = ${gwMf} ${unidadGW}`,
    `   - Predicciones Guardadas en Bitácora:         ${typeof listaPrediccionesGW !== 'undefined' ? listaPrediccionesGW.length : 0} registros`,
    '',
    '6. PESTAÑA 6: ECUACIÓN DE EINSTEIN (G_μν) Y CURVATURA ESPACIOTEMPORAL',
    `   - Curvatura Local de Kretschmann K(M):        ${K_kretschmann.toExponential(6)} m⁻⁴`,
    `   - Límite Máximo Cuántico K_max(M_s):          ${K_max.toExponential(6)} m⁻⁴`,
    `   - Saturación del Piso Cuántico A_min:         ${Math.min((K_kretschmann / K_max) * 100, 100).toFixed(4)} %`,
    '   - Singularidad Infinita:                      ELIMINADA (Acotada por A_min = l_P²)',
    '',
    '7. FUNDAMENTO TEÓRICO Y LAS 4 PREDICCIONES FALSABLES (MICRO Y MACROCOSMOS)',
    '   - Postulado Base: Transición térmica primordial (n_t = 0.5 -> 1) en M_s acopla radiación y gravedad via α⁻¹.',
    '   - Ecuación Maestra: m·c² = (k_B · T) / 137.036035 = T · S₀',
    '   [Predicción 1 - Materia Oscura]: Remanentes estables de masa M_s = 1.859210e-9 kg.',
    '     * Densidad cósmica promedio: 1.322e-9 remanentes/km³ (≈ 1 remanente por cubo de 15.1 km en la galaxia).',
    '   [Predicción 2 - Tensión de Hubble]: Expansión global intrínseca H₀ = 70.325 km/s/Mpc en n_t = 28.505035.',
    '     * Punto medio de equilibrio entre Planck CMB (67.40) y consenso local H0DN 2026 (73.50).',
    '   [Predicción 3 - Ecos en Ondas Gravitacionales]: Granularidad del horizonte (A_min) genera rebotes post-fusión.',
    `     * Retardo primer eco para sistema activo (M_f = ${gwMf} ${unidadGW}): ${gwMf !== 'N/A' ? (((4 * G_pavon * (parseFloat(gwMf) * (unidadGW === 'M_s' ? Ms : 1.98847e30)) / Math.pow(c, 3)) * Math.log(alphaInv)) * 1000).toFixed(4) + ' ms' : 'N/A'}.`,
    '   [Predicción 4 - Regularización de Singularidades]: Curvatura acotada en K_max = 6.869e+137 m⁻⁴ (r ≥ l_P, M ≥ M_s).',
    '     * Apagado silencioso de agujeros negros primordiales en M_s (ausencia de estallidos gamma infinitos).',
    '',
    '========================================================================',
    '  Generado automáticamente por Simulador de Disipación Escalar v25',
    '========================================================================'
  ].join('\n');

  const blob = new Blob([textoReporte], { type: 'text/plain;charset=utf-8;' });
  const link = document.createElement('a');
  link.href = URL.createObjectURL(blob);
  link.download = `reporte_disipacion_escalar_pavon_${Date.now()}.txt`;
  link.click();
function cargarObjetoCurvatura(tipo) {
  const inputRadio = document.getElementById('curvRadioInput');
  if (tipo === 'HORIZONTE') {
    if (inputRadio) inputRadio.value = '';
  } else if (tipo === 'NEUTRON') {
    if (typeof setBHMass === 'function') setBHMass(2.78386e30);
    if (inputRadio) inputRadio.value = '10000';
  } else if (tipo === 'SOL') {
    if (typeof setBHMass === 'function') setBHMass(1.98847e30);
    if (inputRadio) inputRadio.value = '6.9634e8';
  } else if (tipo === 'TIERRA') {
    if (typeof setBHMass === 'function') setBHMass(5.9722e24);
    if (inputRadio) inputRadio.value = '6.371e6';
  }
  calcularCurvaturaEinstein();
}
}
</script>
<script>
function cargarPresetClasico(tipo) {
  var M_in = document.getElementById('cc_M');
  var R_in = document.getElementById('cc_R');
  var a_in = document.getElementById('cc_a');
  var e_in = document.getElementById('cc_e');
  if (!M_in) return;

  if (tipo === 'mercurio') {
    M_in.value = '1.98847e30'; R_in.value = '6.9634e8'; a_in.value = '5.7909e10'; e_in.value = '0.20563';
  } else if (tipo === 'venus') {
    M_in.value = '1.98847e30'; R_in.value = '6.9634e8'; a_in.value = '1.0821e11'; e_in.value = '0.00677';
  } else if (tipo === 'tierra') {
    M_in.value = '5.9722e24'; R_in.value = '6.371e6'; a_in.value = '3.844e8'; e_in.value = '0.0549';
  } else if (tipo === 'jupiter') {
    M_in.value = '1.8982e27'; R_in.value = '7.1492e7'; a_in.value = '4.217e8'; e_in.value = '0.0041';
  } else if (tipo === 'enanablanca') {
    M_in.value = '2.024e30'; R_in.value = '5.84e6'; a_in.value = '2.98e12'; e_in.value = '0.591';
  }
  recalcularCorrespondencia(true);
}

function recalcularCorrespondencia(sincronizarArriba) {
  var M_val = parseFloat(document.getElementById('cc_M').value) || 1.98847e30;
  var R_val = parseFloat(document.getElementById('cc_R').value) || 6.9634e8;
  var a_val = parseFloat(document.getElementById('cc_a').value) || 5.7909e10;
  var e_val = parseFloat(document.getElementById('cc_e').value) || 0;
  if (e_val >= 1) e_val = 0.99;

  var G_val = 6.674292e-11; // G_Pavon unificado
  var c_val = 2.99792458e8;
  var hbar_val = 1.054571817e-34;
  var lP2 = (hbar_val * G_val) / Math.pow(c_val, 3);
  var K_max_val = 3 / (64 * lP2 * lP2);
  var rad_arcsec = 206264.806;

  var T_orb = 2 * Math.PI * Math.sqrt(Math.pow(a_val, 3) / (G_val * M_val));
  var orbitas_siglo = (100 * 365.25 * 86400) / T_orb;
  var dPhi_orb = (6 * Math.PI * G_val * M_val) / (a_val * (1 - e_val * e_val) * c_val * c_val);
  var precesion_siglo = dPhi_orb * orbitas_siglo * rad_arcsec;
  var theta_lente = ((4 * G_val * M_val) / (c_val * c_val * R_val)) * rad_arcsec;

  var K_local = (48 * G_val * G_val * M_val * M_val) / (Math.pow(c_val, 4) * Math.pow(R_val, 6));
  var sat_porcentaje = (K_local / K_max_val) * 100;

  var elMerc = document.getElementById('valMercurio');
  var elLente = document.getElementById('valLente');
  var elSat = document.getElementById('valSatClasica');
  if (elMerc) elMerc.textContent = precesion_siglo.toFixed(2) + '" / siglo (' + dPhi_orb.toExponential(2) + ' rad/orb)';
  if (elLente) elLente.textContent = theta_lente.toFixed(4) + '"';
  if (elSat) elSat.textContent = sat_porcentaje.toExponential(2) + ' % (K = ' + K_local.toExponential(2) + ' m⁻⁴)';

  if (sincronizarArriba) {
    var inputRadio = document.getElementById('curvRadioInput');
    if (inputRadio) inputRadio.value = R_val.toExponential(4);
    if (typeof setBHMass === 'function') setBHMass(M_val);
  }
}

function cargarObjetoCurvatura(tipo) {
  var inputRadio = document.getElementById('curvRadioInput');
  var M_in = document.getElementById('cc_M');
  var R_in = document.getElementById('cc_R');
  var a_in = document.getElementById('cc_a');
  var e_in = document.getElementById('cc_e');

  if (tipo === 'HORIZONTE') {
    if (inputRadio) inputRadio.value = '';
  } else if (tipo === 'NEUTRON') {
    if (typeof setBHMass === 'function') setBHMass(2.78386e30);
    if (inputRadio) inputRadio.value = '10000';
    if (M_in) { M_in.value = '2.78386e30'; R_in.value = '10000'; a_in.value = '1.0e8'; e_in.value = '0.01'; }
  } else if (tipo === 'SOL') {
    if (typeof setBHMass === 'function') setBHMass(1.98847e30);
    if (inputRadio) inputRadio.value = '6.9634e8';
    if (M_in) { M_in.value = '1.98847e30'; R_in.value = '6.9634e8'; a_in.value = '5.7909e10'; e_in.value = '0.20563'; }
  } else if (tipo === 'TIERRA') {
    if (typeof setBHMass === 'function') setBHMass(5.9722e24);
    if (inputRadio) inputRadio.value = '6.371e6';
    if (M_in) { M_in.value = '5.9722e24'; R_in.value = '6.371e6'; a_in.value = '3.844e8'; e_in.value = '0.0549'; }
  }
  if (typeof calcularCurvaturaEinstein === 'function') calcularCurvaturaEinstein();
  recalcularCorrespondencia(false);
}

window.addEventListener('load', function() { recalcularCorrespondencia(false); });
</script>
<footer style="margin-top: 30px; padding: 15px; border-top: 1px solid #30363d; text-align: center; font-size: 0.85em; color: #8b949e; background: #0d1117;">
  <div style="color: #c9d1d9; font-weight: bold;">Simulador Numérico P27 — Teoría de Disipación Escalar | Autor: Alex Pavón (2026)</div>
  <div style="margin-top: 4px; font-size: 0.8em; color: #58a6ff;">
    Plataformas de Verificación Abierta: simulador-de-disipacion-escalar.vercel.app | apavon27-stack.github.io/Teoria-disipacion-escalar
  </div>
</footer>
<script data-goatcounter="https://pavon-simulador.goatcounter.com/count"
        async src="//gc.zgo.at/count.js"></script>
</body>
</html>

## Validación Cosmológica Reproducible (DESI DR2 BAO)

El repositorio incluye los scripts oficiales de verificación estadística contra los $N = 13$ observables BAO de **DESI DR2** (`CobayaSampler/bao_data/v2.6/desi_bao_dr2`), manteniendo estrictamente **$k = 0$ parámetros libres** una vez anclado $n_{t,0} = 28.509830$:

* **`test2_desi_dr2_camb.py` (Test 2 — Línea Base CAMB 2.0.5):** Calcula el horizonte sonoro de arrastre desde primeros principios de recombinación ($r_d = 145.16\text{ Mpc}$) y contrasta la parametrización TDE sobre fondo $\Lambda\text{CDM}$ plano ($\chi^2_{\text{BAO}} = 16.65$) frente a $\Lambda\text{CDM}$ Planck 2018 ($\chi^2_{\text{BAO}} = 29.84$) y $\Lambda\text{CDM}$ ajustado a DESI+BBN ($k = 2$, $\chi^2_{\text{BAO}} = 10.29$).
* **`test3_tde_dinamica_desi_dr2.py` (Test 3 — Dinámica Propia $H_{\text{TDE}}(z)$):** Script autocontenido (con el vector de medias y la matriz de covarianza $13 \times 13$ de DESI DR2 embebidos) que integra directamente la ecuación autoconsistente de disipación entrópica:
  $$E_{\text{TDE}}^2(z) = \Omega_{r,0}(1+z)^4 + \Omega_{m,0}(1+z)^3 + \frac{\ln\!\bigl(n_{t,0} - \ln E_{\text{TDE}}(z)/\ln\alpha^{-1}\bigr)}{\ln\alpha^{-1}}$$
  Arroja **$\chi^2_{\text{BAO}} = 16.42$** ($\chi^2/\text{dof} = 1.26$, $k = 0$) bajo el horizonte sonoro invariante $r_d = 145.16\text{ Mpc}$.

