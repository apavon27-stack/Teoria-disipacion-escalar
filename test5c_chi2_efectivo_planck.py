import numpy as np
import camb
from camb.dark_energy import DarkEnergyPPF

# ==============================================================================
# TEST 5C — CÁLCULO DEL CHI^2 EFECTIVO FRENTE A PLANCK 2018 (PR3)
# Compara:
#   1) Referencia Lambda-CDM ajustado a Planck 2018 (TT,TE,EE+lowE+lensing)
#   2) Fondo Lambda-CDM con Calibración 1a (n_t0 = 28.509830)
#   3) Fondo TDE (PPF) con Calibración 1a (n_t0 = 28.509830)
# Evalúa tanto la tensión en 100*theta_* como el chi^2 espectral efectivo (l=2..2500)
# Autor: Alejandro Pavón (2026) | Licencia MIT
# ==============================================================================

ALPHA_INV = 137.035999
LN_ALPHA_INV = np.log(ALPHA_INV)
T_P = 5.391247e-44
MPC_TO_KM = 3.085677581491367e19

# Derivación explícita de n_t0 desde H0 objetivo (68.68598505 km/s/Mpc)
H0_OBJ = 68.68598505
H0_OBJ_SI = H0_OBJ / MPC_TO_KM
NT0_CALC = np.log(1.0 / (T_P * H0_OBJ_SI)) / LN_ALPHA_INV  # 28.50983000

NT0 = 28.509830
H0_1A = MPC_TO_KM / (T_P * (ALPHA_INV ** NT0))
h_1a = H0_1A / 100.0
OMEGA_L0_1A = np.log(NT0) / LN_ALPHA_INV
T_CMB = 2.72548
N_EFF = 3.044
OMEGA_B_H2_1A = 0.02220
OMEGA_B_1A = OMEGA_B_H2_1A / (h_1a ** 2)

_pars_ref = camb.CAMBparams()
_pars_ref.set_cosmology(H0=H0_1A, ombh2=OMEGA_B_H2_1A, omch2=0.12, mnu=0.0, omk=0.0, TCMB=T_CMB, nnu=N_EFF)
_bg_ref = camb.get_background(_pars_ref)
OMEGA_R_1A = _bg_ref.get_Omega("photon", 0.0) + _bg_ref.get_Omega("neutrino", 0.0)
OMEGA_M_1A = 1.0 - OMEGA_L0_1A - OMEGA_R_1A
OMEGA_C_H2_1A = (OMEGA_M_1A - OMEGA_B_1A) * (h_1a ** 2)

def E_TDE(z):
    if z == 0.0:
        return 1.0
    E = np.sqrt(OMEGA_R_1A * (1.0 + z)**4 + OMEGA_M_1A * (1.0 + z)**3 + OMEGA_L0_1A)
    for _ in range(30):
        nt_z = NT0 - np.log(E) / LN_ALPHA_INV
        omega_L_z = np.log(nt_z) / LN_ALPHA_INV
        E = np.sqrt(OMEGA_R_1A * (1.0 + z)**4 + OMEGA_M_1A * (1.0 + z)**3 + omega_L_z)
    return E

def construir_w_eff(n_pts=4000):
    a_grid = np.logspace(-6, 0, n_pts)
    z_grid = (1.0 / a_grid) - 1.0
    omL_arr = np.array([np.log(NT0 - np.log(E_TDE(z)) / LN_ALPHA_INV) / LN_ALPHA_INV for z in z_grid])
    w_eff_arr = -1.0 - (1.0 / 3.0) * np.gradient(np.log(omL_arr), np.log(a_grid))
    return a_grid, w_eff_arr

def ruido_planck_2018(ell):
    arcmin_to_rad = np.pi / (180.0 * 60.0)
    sigma_b = (7.0 * arcmin_to_rad) / np.sqrt(8.0 * np.log(2.0))
    w_T_inv = (33.0 * arcmin_to_rad) ** 2
    w_P_inv = (70.0 * arcmin_to_rad) ** 2
    beam_inv = np.exp(ell * (ell + 1.0) * (sigma_b ** 2))
    pref = ell * (ell + 1.0) / (2.0 * np.pi)
    return pref * w_T_inv * beam_inv, pref * w_P_inv * beam_inv

def correr_modelo(modo):
    pars = camb.CAMBparams()
    if modo == "PLANCK_REF":
        # Referencia Planck 2018 (Tabla 2, col. TT,TE,EE+lowE+lensing, mnu=0 para comparación directa)
        pars.set_cosmology(H0=67.36, ombh2=0.02237, omch2=0.1200, mnu=0.06, omk=0.0, tau=0.0544, TCMB=T_CMB, nnu=N_EFF)
        pars.InitPower.set_params(As=2.100e-9, ns=0.9649, pivot_scalar=0.05)
        pars.DarkEnergy.set_params(w=-1.0)
    elif modo == "LCDM_1A":
        pars.set_cosmology(H0=H0_1A, ombh2=OMEGA_B_H2_1A, omch2=OMEGA_C_H2_1A, mnu=0.0, omk=0.0, tau=0.0544, TCMB=T_CMB, nnu=N_EFF)
        pars.InitPower.set_params(As=2.100e-9, ns=0.9649, pivot_scalar=0.05)
        pars.DarkEnergy.set_params(w=-1.0)
    elif modo == "TDE_1A":
        pars.set_cosmology(H0=H0_1A, ombh2=OMEGA_B_H2_1A, omch2=OMEGA_C_H2_1A, mnu=0.0, omk=0.0, tau=0.0544, TCMB=T_CMB, nnu=N_EFF)
        pars.InitPower.set_params(As=2.100e-9, ns=0.9649, pivot_scalar=0.05)
        a_grid, w_eff_arr = construir_w_eff()
        de = DarkEnergyPPF()
        de.set_w_a_table(a_grid, w_eff_arr)
        de.cs2 = 1.0
        pars.DarkEnergy = de

    pars.set_for_lmax(2500, lens_potential_accuracy=1)
    res = camb.get_results(pars)
    der = res.get_derived_params()
    cls = res.get_cmb_power_spectra(pars, CMB_unit="muK")["total"]
    return der, cls

def ejecutar_test5c():
    der_ref, cls_ref = correr_modelo("PLANCK_REF")
    der_l1a, cls_l1a = correr_modelo("LCDM_1A")
    der_t1a, cls_t1a = correr_modelo("TDE_1A")

    # 1. Evaluación sobre 100*theta_* (Planck 2018: 1.04110 +/- 0.00031)
    th_obs, th_err = 1.04110, 0.00031

    # 2. Chi^2 efectivo espectral (TT+TE+EE, l=2..2500) respecto al espectro de referencia Planck 2018
    ell = np.arange(2, 2501)
    f_sky = 0.65
    dof_l = (2.0 * ell + 1.0) * f_sky
    N_TT, N_EE = ruido_planck_2018(ell)

    def calc_chi2_espectral(cls_mod):
        chi2_tt, chi2_3x3 = 0.0, 0.0
        for i, l in enumerate(range(2, 2501)):
            T_r, E_r, TE_r = cls_ref[l, 0], cls_ref[l, 1], cls_ref[l, 3]
            dT = cls_mod[l, 0] - T_r
            dE = cls_mod[l, 1] - E_r
            dTE = cls_mod[l, 3] - TE_r

            T_tot = T_r + N_TT[i]
            E_tot = E_r + N_EE[i]
            var_tt = (2.0 / dof_l[i]) * (T_tot ** 2)
            chi2_tt += (dT ** 2) / var_tt

            cov_l = (1.0 / dof_l[i]) * np.array([
                [2.0 * T_tot**2,    2.0 * T_tot * TE_r,     2.0 * TE_r**2],
                [2.0 * T_tot * TE_r, T_tot * E_tot + TE_r**2, 2.0 * E_tot * TE_r],
                [2.0 * TE_r**2,     2.0 * E_tot * TE_r,     2.0 * E_tot**2]
            ])
            vec = np.array([dT, dTE, dE])
            chi2_3x3 += float(vec @ np.linalg.solve(cov_l, vec))
        return chi2_tt, chi2_3x3

    c2_tt_ref, c2_3x3_ref = calc_chi2_espectral(cls_ref)
    c2_tt_l1a, c2_3x3_l1a = calc_chi2_espectral(cls_l1a)
    c2_tt_t1a, c2_3x3_t1a = calc_chi2_espectral(cls_t1a)

    print("=" * 106)
    print(" TEST 5C: CHI^2 EFECTIVO FRENTE A PLANCK 2018 Y ANCLAJE DEL EXPONENTE n_t0")
    print("=" * 106)
    print(f" Inversión H0 objetivo ({H0_OBJ:.8f} km/s/Mpc) => n_t0 = {NT0_CALC:.8f} (adoptado: {NT0:.6f})")
    print("-" * 106)
    print(f" {'Modelo':<28} | {'100*theta_*':>11} | {'Pull theta_*':>13} | {'chi2_eff(theta*)':>16} | {'Delta chi2_TT':>14} | {'Delta chi2_3x3':>15}")
    print("-" * 106)
    for nombre, der, c_tt, c_3x3 in [
        ("Lambda-CDM Ref (Planck 2018)", der_ref, c2_tt_ref, c2_3x3_ref),
        ("Fondo Lambda-CDM (Calib. 1a)", der_l1a, c2_tt_l1a, c2_3x3_l1a),
        ("Fondo TDE + PPF (Calib. 1a)",  der_t1a, c2_tt_t1a, c2_3x3_t1a),
    ]:
        th = der["thetastar"]
        pull = (th - th_obs) / th_err
        chi2_th = pull ** 2
        print(f" {nombre:<28} | {th:11.6f} | {pull:+12.2f}s | {chi2_th:16.2f} | {c_tt:14.2f} | {c_3x3:15.2f}")
    print("-" * 106)
    print(f" Diferencia pura TDE vs LCDM (ambos en Calib. 1a): Delta chi2(theta_*) = {((der_t1a['thetastar']-th_obs)/th_err)**2 - ((der_l1a['thetastar']-th_obs)/th_err)**2:+.2f} | Delta chi2_3x3 = {c2_3x3_t1a - c2_3x3_l1a:+.2f}")
    print("=" * 106)

if __name__ == "__main__":
    ejecutar_test5c()