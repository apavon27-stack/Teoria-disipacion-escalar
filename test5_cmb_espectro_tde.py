import numpy as np
import camb
from camb import model
from camb.dark_energy import DarkEnergyPPF

# ==============================================================================
# TEST 5 — ESPECTRO ANGULAR DEL CMB (TT, TE, EE, phi-phi) EN LA TDE
# Implementa perturbaciones lineales mediante DarkEnergyPPF (c_s^2 = 1)
# bajo la calibración cerrada 1a (k = 0 parámetros de fondo adicionales)
# Autor: Alejandro Pavón (2026) | Licencia MIT
# ==============================================================================

# 1. Constantes físicas y calibración cerrada 1a (k = 0)
ALPHA_INV = 137.035999
LN_ALPHA_INV = np.log(ALPHA_INV)
T_P = 5.391247e-44
MPC_TO_KM = 3.085677581491367e19

NT0 = 28.509830
H0 = MPC_TO_KM / (T_P * (ALPHA_INV ** NT0))          # 68.68598505 km/s/Mpc
h = H0 / 100.0
OMEGA_L0 = np.log(NT0) / LN_ALPHA_INV               # 0.680911185124
T_CMB = 2.72548
N_EFF = 3.044
OMEGA_G = 2.469e-5 * ((T_CMB / 2.7255) ** 4) / (h ** 2)
OMEGA_R = OMEGA_G * (1.0 + 0.2271 * N_EFF)          # 8.85096814e-5

# Cierre analítico exacto por planitud (Omega_k = 0)
OMEGA_M = 1.0 - OMEGA_L0 - OMEGA_R                  # 0.319000305195
OMEGA_B_H2 = 0.02220
OMEGA_B = OMEGA_B_H2 / (h ** 2)
OMEGA_C = OMEGA_M - OMEGA_B                         # Remanentes M_s (materia oscura)
OMEGA_C_H2 = OMEGA_C * (h ** 2)

# Parámetros primordiales estándar (Planck 2018) para condiciones iniciales adiabáticas
A_S = 2.100e-9
N_S = 0.9649
K_PIVOT = 0.05
TAU_REIO = 0.0544

def E_TDE(z):
    if z == 0.0:
        return 1.0
    E = np.sqrt(OMEGA_R * (1.0 + z)**4 + OMEGA_M * (1.0 + z)**3 + OMEGA_L0)
    for _ in range(30):
        nt_z = NT0 - np.log(E) / LN_ALPHA_INV
        omega_L_z = np.log(nt_z) / LN_ALPHA_INV
        E = np.sqrt(OMEGA_R * (1.0 + z)**4 + OMEGA_M * (1.0 + z)**3 + omega_L_z)
    return E

def construir_tabla_w_eff(n_pts=4000):
    """Calcula w_eff(a) = -1 - (1/3) d ln Omega_L(a) / d ln a para DarkEnergyPPF."""
    a_grid = np.logspace(-6, 0, n_pts)
    z_grid = (1.0 / a_grid) - 1.0
    omega_L_arr = np.zeros_like(a_grid)

    for i, z in enumerate(z_grid):
        E = E_TDE(z)
        nt_z = NT0 - np.log(E) / LN_ALPHA_INV
        omega_L_arr[i] = np.log(nt_z) / LN_ALPHA_INV

    ln_a = np.log(a_grid)
    ln_omL = np.log(omega_L_arr)
    dlnOmL_dlna = np.gradient(ln_omL, ln_a)
    w_eff_arr = -1.0 - (1.0 / 3.0) * dlnOmL_dlna
    return a_grid, w_eff_arr

def configurar_camb(usar_tde=True, lmax=2500):
    pars = camb.CAMBparams()
    pars.set_cosmology(
        H0=H0,
        ombh2=OMEGA_B_H2,
        omch2=OMEGA_C_H2,
        mnu=0.0,
        omk=0.0,
        tau=TAU_REIO,
        TCMB=T_CMB,
        nnu=N_EFF
    )
    pars.InitPower.set_params(As=A_S, ns=N_S, pivot_scalar=K_PIVOT)
    pars.set_for_lmax(lmax, lens_potential_accuracy=1)

    if usar_tde:
        a_grid, w_eff_arr = construir_tabla_w_eff()
        de = DarkEnergyPPF()
        de.set_w_a_table(a_grid, w_eff_arr)
        de.cs2_0 = 1.0  # Suavizado causal c_s^2 = 1
        pars.DarkEnergy = de
    else:
        pars.DarkEnergy.set_params(w=-1.0)

    return pars

def ejecutar_test5():
    print("=" * 92)
    print(" TEST 5: ESPECTRO ANGULAR DEL CMB (TT, TE, EE, phi-phi) — TDE (PPF) vs LCDM (1a)")
    print("=" * 92)
    print(f" Calibración 1a: H0 = {H0:.6f} | ombh2 = {OMEGA_B_H2:.5f} | omch2 = {OMEGA_C_H2:.6f}")

    a_grid, w_grid = construir_tabla_w_eff()
    print(f" Ecuación de estado efectiva: w_eff(z=0) = {w_grid[-1]:.6f} | w_eff(z=1) = {np.interp(0.5, a_grid, w_grid):.6f}")
    print("-" * 92)

    pars_lcdm = configurar_camb(usar_tde=False, lmax=2500)
    pars_tde = configurar_camb(usar_tde=True, lmax=2500)

    res_lcdm = camb.get_results(pars_lcdm)
    res_tde = camb.get_results(pars_tde)

    # Extraer D_l = l(l+1)C_l / (2*pi) en muK^2 (columnas: TT, EE, BB, TE)
    cls_lcdm = res_lcdm.get_cmb_power_spectra(pars_lcdm, CMB_unit="muK")["total"]
    cls_tde = res_tde.get_cmb_power_spectra(pars_tde, CMB_unit="muK")["total"]

    # Parámetros derivados de CAMB (r_drag y theta_MC)
    der_lcdm = res_lcdm.get_derived_params()
    der_tde = res_tde.get_derived_params()

    print(f" r_drag CAMB : LCDM = {der_lcdm['rdrag']:.5f} Mpc | TDE = {der_tde['rdrag']:.5f} Mpc")
    print(f" 100*theta_MC: LCDM = {der_lcdm['thetastar']:.6f}     | TDE = {der_tde['thetastar']:.6f}")
    print("-" * 92)
    print(f" {'Multipolo l':>11} | {'D_l^TT LCDM':>13} | {'D_l^TT TDE':>13} | {'Delta TT (%)':>13} | {'Delta EE (%)':>13}")
    print("-" * 92)

    multipolos = [2, 10, 30, 100, 220, 540, 815, 1100, 1500, 2000, 2500]
    for l in multipolos:
        tt_l, ee_l = cls_lcdm[l, 0], cls_lcdm[l, 1]
        tt_t, ee_t = cls_tde[l, 0], cls_tde[l, 1]
        d_tt = ((tt_t - tt_l) / tt_l) * 100.0
        d_ee = ((ee_t - ee_l) / ee_l) * 100.0
        print(f" {l:11d} | {tt_l:13.4f} | {tt_t:13.4f} | {d_tt:+12.4e}% | {d_ee:+12.4e}%")

    # Guardar tabla completa de espectros para inspección o gráficas
    ells = np.arange(2, 2501)
    salida = np.column_stack([
        ells,
        cls_lcdm[2:2501, 0], cls_tde[2:2501, 0],
        cls_lcdm[2:2501, 3], cls_tde[2:2501, 3],
        cls_lcdm[2:2501, 1], cls_tde[2:2501, 1],
    ])
    np.savetxt(
        "espectros_cmb_tde_vs_lcdm.txt",
        salida,
        header="l  TT_LCDM  TT_TDE  TE_LCDM  TE_TDE  EE_LCDM  EE_TDE (muK^2)",
        fmt=["%d", "%.6e", "%.6e", "%.6e", "%.6e", "%.6e", "%.6e"]
    )
    print("-" * 92)
    print(" Archivo completo exportado: espectros_cmb_tde_vs_lcdm.txt (l = 2..2500)")
    print("=" * 92)

if __name__ == "__main__":
    ejecutar_test5()