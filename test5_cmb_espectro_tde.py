import os
import sys
import hashlib
import platform
import numpy as np
import camb
from camb.dark_energy import DarkEnergyPPF

# ==============================================================================
# TEST 5 — ESPECTROS ANGULARES DEL CMB (TT, TE, EE, phi-phi)
# Comparación: Fondo Lambda-CDM vs. Fondo TDE (calibración 1a, k = 0)
# con cierre efectivo DarkEnergyPPF de CAMB y condiciones iniciales adiabáticas
# Autor: Alejandro Pavón (2026) | Licencia MIT
# ==============================================================================

ALPHA_INV = 137.035999
LN_ALPHA_INV = np.log(ALPHA_INV)
T_P = 5.391247e-44
MPC_TO_KM = 3.085677581491367e19
C_KM_S = 299792.458

NT0 = 28.509830
H0 = MPC_TO_KM / (T_P * (ALPHA_INV ** NT0))          # 68.68598505 km/s/Mpc
h = H0 / 100.0
OMEGA_L0 = np.log(NT0) / LN_ALPHA_INV               # 0.680911185124
T_CMB = 2.72548
N_EFF = 3.044
OMEGA_B_H2 = 0.02220
OMEGA_B = OMEGA_B_H2 / (h ** 2)

# Obtener Omega_r exacto de CAMB (incluye constantes CODATA y neutrinos)
_pars_ref = camb.CAMBparams()
_pars_ref.set_cosmology(H0=H0, ombh2=OMEGA_B_H2, omch2=0.12, mnu=0.0, omk=0.0, TCMB=T_CMB, nnu=N_EFF)
_bg_ref = camb.get_background(_pars_ref)
OMEGA_R = _bg_ref.get_Omega("photon", 0.0) + _bg_ref.get_Omega("neutrino", 0.0)
OMEGA_M = 1.0 - OMEGA_L0 - OMEGA_R                  # Cierre analítico exacto Omega_k = 0
OMEGA_C = OMEGA_M - OMEGA_B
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

def E_LCDM(z):
    return np.sqrt(OMEGA_R * (1.0 + z)**4 + OMEGA_M * (1.0 + z)**3 + OMEGA_L0)

def construir_tabla_w_eff(n_pts=5000):
    """Calcula w_eff(a) = -1 - (1/3) d ln Omega_L(a) / d ln a desde el fondo TDE."""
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
        de.cs2 = 1.0  # Cierre efectivo DarkEnergyPPF (c_s^2 = 1)
        pars.DarkEnergy = de
    else:
        pars.DarkEnergy.set_params(w=-1.0)

    return pars

def sha256_si_existe(fname):
    if os.path.exists(fname):
        h_obj = hashlib.sha256()
        with open(fname, "rb") as f:
            h_obj.update(f.read())
        return h_obj.hexdigest()
    return "Archivo no presente en directorio local"

def ejecutar_test5():
    print("=" * 130)
    print(" TEST 5: ESPECTROS ANGULARES DEL CMB (TT, TE, EE, phi-phi)")
    print(" Comparación: Fondo Lambda-CDM vs. Fondo TDE (calibración 1a, k = 0) con cierre DarkEnergyPPF (c_s^2 = 1)")
    print("=" * 130)
    print(f" Entorno: Python {sys.version.split()[0]} ({platform.system()}) | NumPy {np.__version__} | CAMB {camb.__version__}")
    print(f" Cierre exacto z=0: H0 = {H0:.8f} | Omega_L0 = {OMEGA_L0:.12f} | Omega_M0 = {OMEGA_M:.12f} | Omega_R0(CAMB) = {OMEGA_R:.12e}")
    print(f" SHA256 covarianza Test 3 (desi_gaussian_bao_ALL_GCcomb_cov.txt): {sha256_si_existe('desi_gaussian_bao_ALL_GCcomb_cov.txt')}")

    a_grid, w_grid = construir_tabla_w_eff()
    print(f" Ecuación de estado efectiva TDE: w_eff(z=0) = {w_grid[-1]:.6f} | w_eff(z=1) = {np.interp(0.5, a_grid, w_grid):.6f}")

    pars_lcdm = configurar_camb(usar_tde=False, lmax=2500)
    pars_tde = configurar_camb(usar_tde=True, lmax=2500)
    print(f" Precisión CAMB: AccuracyBoost={pars_tde.Accuracy.AccuracyBoost}, lSampleBoost={pars_tde.Accuracy.lSampleBoost}, lAccuracyBoost={pars_tde.Accuracy.lAccuracyBoost}, lens_potential_accuracy=1, YHe(BBN)={pars_tde.YHe:.6f}")
    print("-" * 130)

    res_lcdm = camb.get_results(pars_lcdm)
    res_tde = camb.get_results(pars_tde)

    H_ana_999_tde = H0 * E_TDE(999.0)
    H_camb_999_tde = res_tde.h_of_z(999.0) * C_KM_S
    H_ana_999_lcdm = H0 * E_LCDM(999.0)
    H_camb_999_lcdm = res_lcdm.h_of_z(999.0) * C_KM_S
    print(f" Verificación H(z=999) TDE : Analítico = {H_ana_999_tde:.4f} | CAMB = {H_camb_999_tde:.4f} km/s/Mpc (Rel = {(H_ana_999_tde - H_camb_999_tde)/H_camb_999_tde:+.4e})")
    print(f" Verificación H(z=999) LCDM: Analítico = {H_ana_999_lcdm:.4f} | CAMB = {H_camb_999_lcdm:.4f} km/s/Mpc (Rel = {(H_ana_999_lcdm - H_camb_999_lcdm)/H_camb_999_lcdm:+.4e})")

    der_lcdm = res_lcdm.get_derived_params()
    der_tde = res_tde.get_derived_params()
    print(f" z_drag CAMB     : LCDM = {der_lcdm['zdrag']:.6f}   | TDE = {der_tde['zdrag']:.6f}")
    print(f" r_drag CAMB     : LCDM = {der_lcdm['rdrag']:.6f} Mpc | TDE = {der_tde['rdrag']:.6f} Mpc (coincidencia dentro de precisión numérica)")
    print(f" 100 x theta_*   : LCDM = {der_lcdm['thetastar']:.6f}     | TDE = {der_tde['thetastar']:.6f} (Rel = {(der_tde['thetastar']-der_lcdm['thetastar'])/der_lcdm['thetastar']:+.4e})")
    print("-" * 130)

    cls_lcdm = res_lcdm.get_cmb_power_spectra(pars_lcdm, CMB_unit="muK")["total"]
    cls_tde = res_tde.get_cmb_power_spectra(pars_tde, CMB_unit="muK")["total"]
    lens_lcdm = res_lcdm.get_lens_potential_cls(lmax=2500, CMB_unit="muK")
    lens_tde = res_tde.get_lens_potential_cls(lmax=2500, CMB_unit="muK")

    print(f" {'l':>5} | {'D_l^TT LCDM':>11} | {'D_l^TT TDE':>11} | {'Delta TT (%)':>13} | {'Delta TE (%)':>13} | {'Delta TE [uK^2]':>15} | {'Delta EE (%)':>13} | {'Delta phiphi (%)':>16}")
    print("-" * 130)

    multipolos = [2, 5, 10, 20, 30, 100, 220, 540, 815, 1100, 1486, 1500, 2000, 2500]
    for l in multipolos:
        tt_l, ee_l, te_l = cls_lcdm[l, 0], cls_lcdm[l, 1], cls_lcdm[l, 3]
        tt_t, ee_t, te_t = cls_tde[l, 0], cls_tde[l, 1], cls_tde[l, 3]
        pp_l, pp_t = lens_lcdm[l, 0], lens_tde[l, 0]

        d_tt = ((tt_t - tt_l) / tt_l) * 100.0
        d_te_pct = ((te_t - te_l) / abs(te_l)) * 100.0 if te_l != 0 else 0.0
        d_te_abs = te_t - te_l
        d_ee = ((ee_t - ee_l) / ee_l) * 100.0
        d_pp = ((pp_t - pp_l) / pp_l) * 100.0
        print(f" {l:5d} | {tt_l:11.4f} | {tt_t:11.4f} | {d_tt:+12.4e}% | {d_te_pct:+12.4e}% | {d_te_abs:+15.6f} | {d_ee:+12.4e}% | {d_pp:+15.4e}%")

    ells = np.arange(2, 2501)
    salida = np.column_stack([
        ells,
        cls_lcdm[2:2501, 0], cls_tde[2:2501, 0],
        cls_lcdm[2:2501, 3], cls_tde[2:2501, 3],
        cls_lcdm[2:2501, 1], cls_tde[2:2501, 1],
        lens_lcdm[2:2501, 0], lens_tde[2:2501, 0],
    ])
    np.savetxt(
        "espectros_cmb_4_canales_tde_vs_lcdm.txt",
        salida,
        header=(
            "Normalizacion: D_l^{TT,TE,EE} = l(l+1)C_l/(2*pi) [muK^2]; "
            "D_l^{phiphi} = [l(l+1)]^2 C_l^{phiphi}/(2*pi) [adimensional]\n"
            "l  TT_LCDM  TT_TDE  TE_LCDM  TE_TDE  EE_LCDM  EE_TDE  phiphi_LCDM  phiphi_TDE"
        ),
        fmt=["%d", "%.6e", "%.6e", "%.6e", "%.6e", "%.6e", "%.6e", "%.6e", "%.6e"]
    )
    print("-" * 130)
    print(" Exportado: espectros_cmb_4_canales_tde_vs_lcdm.txt (4 canales: TT, TE, EE, phi-phi | l = 2..2500)")
    print("=" * 130)

if __name__ == "__main__":
    ejecutar_test5()