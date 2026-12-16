import os
import urllib.request
import numpy as np
from scipy.integrate import quad
from scipy.optimize import minimize
import camb
from camb.dark_energy import DarkEnergyPPF

# ==============================================================================
# TEST 7 — CONCILIACIÓN SIMULTÁNEA DESI DR2 + PLANCK 2018 MEDIANTE CURVATURA delta_b
# Evalúa la relación entrópica extendida: Omega_L(n_t) = ln(n_t + delta_b) / ln(alpha^-1)
# Autor: Alejandro Pavón (2026) | Licencia MIT
# ==============================================================================

ALPHA_INV = 137.035999
LN_ALPHA_INV = np.log(ALPHA_INV)
T_P = 5.391247e-44
MPC_TO_KM = 3.085677581491367e19
C_KM_S = 299792.458

T_CMB = 2.72548
N_EFF = 3.044
OMEGA_B_H2 = 0.02220
A_S = 2.100e-9
N_S = 0.9649
K_PIVOT = 0.05
TAU_REIO = 0.0544

BASE_URL = (
    "https://raw."
    "https://githubusercontent.com"
    "CobayaSampler/bao_data/v2.6/desi_bao_dr2/"
)
MEAN_FILE = "desi_gaussian_bao_ALL_GCcomb_mean.txt"
COV_FILE = "desi_gaussian_bao_ALL_GCcomb_cov.txt"

def cargar_desi_dr2():
    for fname in (MEAN_FILE, COV_FILE):
        if not os.path.exists(fname):
            urllib.request.urlretrieve(BASE_URL + fname, fname)
    z_arr = np.loadtxt(MEAN_FILE, usecols=0)
    mean_arr = np.loadtxt(MEAN_FILE, usecols=1)
    obs_types = np.loadtxt(MEAN_FILE, usecols=2, dtype=str)
    cov_mat = np.loadtxt(COV_FILE)
    return z_arr, mean_arr, obs_types, cov_mat

def evaluar_tde_extendido(nt0, delta_b, lmax=1200, lens_acc=0):
    H0 = MPC_TO_KM / (T_P * (ALPHA_INV ** nt0))
    h = H0 / 100.0
    omega_L0 = np.log(nt0 + delta_b) / LN_ALPHA_INV
    omega_b = OMEGA_B_H2 / (h ** 2)

    pars = camb.CAMBparams()
    pars.set_cosmology(H0=H0, ombh2=OMEGA_B_H2, omch2=0.12, mnu=0.0, omk=0.0, tau=TAU_REIO, TCMB=T_CMB, nnu=N_EFF)
    bg = camb.get_background(pars)
    omega_r = bg.get_Omega("photon", 0.0) + bg.get_Omega("neutrino", 0.0)
    omega_m = 1.0 - omega_L0 - omega_r
    omch2 = (omega_m - omega_b) * (h ** 2)

    if omch2 <= 0.01:
        return None

    def E_tde(z):
        if z == 0.0:
            return 1.0
        E = np.sqrt(omega_r * (1.0 + z)**4 + omega_m * (1.0 + z)**3 + omega_L0)
        for _ in range(25):
            nt_z = nt0 - np.log(E) / LN_ALPHA_INV
            omL_z = np.log(max(nt_z + delta_b, 1.0001)) / LN_ALPHA_INV
            E = np.sqrt(omega_r * (1.0 + z)**4 + omega_m * (1.0 + z)**3 + omL_z)
        return E

    a_grid = np.logspace(-6, 0, 2500)
    z_grid = (1.0 / a_grid) - 1.0
    omL_arr = np.array([np.log(max(nt0 - np.log(E_tde(z)) / LN_ALPHA_INV + delta_b, 1.0001)) / LN_ALPHA_INV for z in z_grid])
    w_eff_arr = -1.0 - (1.0 / 3.0) * np.gradient(np.log(omL_arr), np.log(a_grid))

    pars.set_cosmology(H0=H0, ombh2=OMEGA_B_H2, omch2=omch2, mnu=0.0, omk=0.0, tau=TAU_REIO, TCMB=T_CMB, nnu=N_EFF)
    pars.InitPower.set_params(As=A_S, ns=N_S, pivot_scalar=K_PIVOT)
    de = DarkEnergyPPF()
    de.set_w_a_table(a_grid, w_eff_arr)
    de.cs2 = 1.0
    pars.DarkEnergy = de
    pars.set_for_lmax(lmax, lens_potential_accuracy=lens_acc)
    res = camb.get_results(pars)
    der = res.get_derived_params()

    return {
        "H0": H0,
        "omega_L0": omega_L0,
        "omega_m0": omega_m,
        "om_mh2": omega_m * (h ** 2),
        "rdrag": der["rdrag"],
        "thetastar": der["thetastar"],
        "w_eff_0": float(w_eff_arr[-1]),
        "E_tde": E_tde,
        "res": res,
        "pars": pars,
    }

def calc_chi2_bao(H0, E_tde, rd_val, z_arr, mean_arr, obs_types, cov_mat):
    def D_H(z):
        return C_KM_S / (H0 * E_tde(z))
    def D_M(z):
        val, _ = quad(D_H, 0.0, z, epsabs=1e-10, epsrel=1e-10)
        return val
    def D_V(z):
        dm = D_M(z)
        dh = D_H(z)
        return (z * (dm ** 2) * dh) ** (1.0 / 3.0)

    preds = []
    for z, q in zip(z_arr, obs_types):
        if q == "DV_over_rs":
            preds.append(D_V(z) / rd_val)
        elif q == "DM_over_rs":
            preds.append(D_M(z) / rd_val)
        elif q == "DH_over_rs":
            preds.append(D_H(z) / rd_val)
    diff = np.array(preds) - mean_arr
    return float(diff @ np.linalg.solve(cov_mat, diff))

def ejecutar_test7():
    z_arr, mean_arr, obs_types, cov_mat = cargar_desi_dr2()
    th_planck, th_err = 1.04110, 0.00031

    print("=" * 114)
    print(" PARTE 1: BARRIDO DEL DESPLAZAMIENTO DE CURVATURA delta_b CON n_t0 = 28.509830 FIJO (H0 = 68.6860)")
    print("=" * 114)
    print(f" {'delta_b':>9} | {'Omega_L0':>9} | {'Omega_m0':>9} | {'Omega_m h^2':>11} | {'r_drag [Mpc]':>12} | {'100*theta_*':>11} | {'chi2_BAO':>10} | {'chi2_theta*':>11}")
    print("-" * 114)

    for db in np.linspace(0.0, 3.0, 13):
        out = evaluar_tde_extendido(28.509830, db)
        c2_bao = calc_chi2_bao(out["H0"], out["E_tde"], out["rdrag"], z_arr, mean_arr, obs_types, cov_mat)
        c2_th = ((out["thetastar"] - th_planck) / th_err) ** 2
        print(f" {db:9.4f} | {out['omega_L0']:9.6f} | {out['omega_m0']:9.6f} | {out['om_mh2']:11.6f} | {out['rdrag']:12.5f} | {out['thetastar']:11.6f} | {c2_bao:10.4f} | {c2_th:11.2f}")

    print("\n" + "=" * 114)
    print(" PARTE 2: OPTIMIZACIÓN CONJUNTA (n_t0, delta_b) PARA CONCILIAR DESI DR2 + PLANCK 2018")
    print("=" * 114)

    def objetivo(x):
        nt0, db = x
        if not (28.500 < nt0 < 28.525 and -1.0 < db < 6.0):
            return 1e9
        out = evaluar_tde_extendido(nt0, db)
        if out is None:
            return 1e9
        c2_bao = calc_chi2_bao(out["H0"], out["E_tde"], out["rdrag"], z_arr, mean_arr, obs_types, cov_mat)
        c2_th = ((out["thetastar"] - th_planck) / th_err) ** 2
        return c2_bao + c2_th

    res_opt = minimize(objetivo, x0=[28.5110, 2.20], method="Nelder-Mead", options={"xatol": 1e-6, "fatol": 1e-4, "maxiter": 120})
    nt0_opt, db_opt = res_opt.x
    opt = evaluar_tde_extendido(nt0_opt, db_opt, lmax=2500, lens_acc=1)
    c2_bao_opt = calc_chi2_bao(opt["H0"], opt["E_tde"], opt["rdrag"], z_arr, mean_arr, obs_types, cov_mat)
    c2_th_opt = ((opt["thetastar"] - th_planck) / th_err) ** 2

    print(f" Punto Óptimo Conjunto : n_t0 = {nt0_opt:.6f} | delta_b = {db_opt:.6f}")
    print(f" Parámetros Derivados  : H0 = {opt['H0']:.4f} km/s/Mpc | Omega_L0 = {opt['omega_L0']:.6f} | Omega_m0 = {opt['omega_m0']:.6f} | Omega_m h^2 = {opt['om_mh2']:.6f}")
    print(f" Escalas Acústicas     : r_drag = {opt['rdrag']:.5f} Mpc | 100*theta_* = {opt['thetastar']:.6f} (Planck: 1.041100 +/- 0.000310)")
    print(f" Ecuación de Estado    : w_eff(z=0) = {opt['w_eff_0']:.6f}")
    print(f" Bondad de Ajuste      : chi2_BAO (DESI DR2) = {c2_bao_opt:.4f} | chi2(100*theta_*) = {c2_th_opt:.4f} | chi2_TOTAL = {c2_bao_opt + c2_th_opt:.4f}")
    print("=" * 114)

if __name__ == "__main__":
    ejecutar_test7()