import os
import urllib.request
import numpy as np
from scipy.integrate import quad
import camb
from camb.dark_energy import DarkEnergyPPF

# ==============================================================================
# TEST 8 — CIERRE ANALÍTICO DE PALATINI-STONEY CON k = 0 PARÁMETROS LIBRES
# Evalúa delta_b = ln(alpha^-1) - 3*n_b = 3.420244 (n_b = 0.5) con n_t0 = 28.509830
# frente a DESI DR2 (13 observables BAO) y Planck 2018 (TT, TE, EE, phi-phi)
# Autor: Alejandro Pavón (2026) | Licencia MIT
# ==============================================================================

ALPHA_INV = 137.035999
LN_ALPHA_INV = np.log(ALPHA_INV)
T_P = 5.391247e-44
MPC_TO_KM = 3.085677581491367e19
C_KM_S = 299792.458

# Cierre analítico de frontera (k = 0 parámetros libres adicionales)
NT0 = 28.509830
NB = 0.5
DELTA_B = LN_ALPHA_INV - 3.0 * NB                    # 3.42024372...

H0 = MPC_TO_KM / (T_P * (ALPHA_INV ** NT0))          # 68.68598505 km/s/Mpc
h = H0 / 100.0
OMEGA_L0 = np.log(NT0 + DELTA_B) / LN_ALPHA_INV      # 0.70393987...
T_CMB = 2.72548
N_EFF = 3.044
OMEGA_B_H2 = 0.02220
OMEGA_B = OMEGA_B_H2 / (h ** 2)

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

def ruido_planck_2018(ell):
    arcmin_to_rad = np.pi / (180.0 * 60.0)
    sigma_b = (7.0 * arcmin_to_rad) / np.sqrt(8.0 * np.log(2.0))
    w_T_inv = (33.0 * arcmin_to_rad) ** 2
    w_P_inv = (70.0 * arcmin_to_rad) ** 2
    beam_inv = np.exp(ell * (ell + 1.0) * (sigma_b ** 2))
    pref = ell * (ell + 1.0) / (2.0 * np.pi)
    return pref * w_T_inv * beam_inv, pref * w_P_inv * beam_inv

def ejecutar_test8():
    z_arr, mean_arr, obs_types, cov_mat = cargar_desi_dr2()

    # 1. Referencia oficial Planck 2018 (mnu = 0.06 eV)
    pars_ref = camb.CAMBparams()
    pars_ref.set_cosmology(H0=67.36, ombh2=0.02237, omch2=0.1200, mnu=0.06, omk=0.0, tau=TAU_REIO, TCMB=2.7255, nnu=N_EFF)
    pars_ref.InitPower.set_params(As=A_S, ns=N_S, pivot_scalar=K_PIVOT)
    pars_ref.set_for_lmax(2500, lens_potential_accuracy=1)
    res_ref = camb.get_results(pars_ref)
    der_ref = res_ref.get_derived_params()
    cls_ref = res_ref.get_cmb_power_spectra(pars_ref, CMB_unit="muK")["total"]
    lens_ref = res_ref.get_lens_potential_cls(lmax=2500, CMB_unit="muK")

    # 2. TDE Cerrada Analítica (n_t0 = 28.509830, delta_b = ln(alpha^-1) - 1.5, k = 0)
    pars_tde = camb.CAMBparams()
    pars_tde.set_cosmology(H0=H0, ombh2=OMEGA_B_H2, omch2=0.12, mnu=0.0, omk=0.0, tau=TAU_REIO, TCMB=T_CMB, nnu=N_EFF)
    bg_tde = camb.get_background(pars_tde)
    omega_r = bg_tde.get_Omega("photon", 0.0) + bg_tde.get_Omega("neutrino", 0.0)
    omega_m = 1.0 - OMEGA_L0 - omega_r
    omch2 = (omega_m - OMEGA_B) * (h ** 2)

    def E_tde(z):
        if z == 0.0:
            return 1.0
        E = np.sqrt(omega_r * (1.0 + z)**4 + omega_m * (1.0 + z)**3 + OMEGA_L0)
        for _ in range(30):
            nt_z = NT0 - np.log(E) / LN_ALPHA_INV
            omL_z = np.log(nt_z + DELTA_B) / LN_ALPHA_INV
            E = np.sqrt(omega_r * (1.0 + z)**4 + omega_m * (1.0 + z)**3 + omL_z)
        return E

    a_grid = np.logspace(-6, 0, 4000)
    z_grid = (1.0 / a_grid) - 1.0
    omL_arr = np.array([np.log(NT0 - np.log(E_tde(z)) / LN_ALPHA_INV + DELTA_B) / LN_ALPHA_INV for z in z_grid])
    w_eff_arr = -1.0 - (1.0 / 3.0) * np.gradient(np.log(omL_arr), np.log(a_grid))

    pars_tde.set_cosmology(H0=H0, ombh2=OMEGA_B_H2, omch2=omch2, mnu=0.0, omk=0.0, tau=TAU_REIO, TCMB=T_CMB, nnu=N_EFF)
    pars_tde.InitPower.set_params(As=A_S, ns=N_S, pivot_scalar=K_PIVOT)
    de = DarkEnergyPPF()
    de.set_w_a_table(a_grid, w_eff_arr)
    de.cs2 = 1.0
    pars_tde.DarkEnergy = de
    pars_tde.set_for_lmax(2500, lens_potential_accuracy=1)

    res_tde = camb.get_results(pars_tde)
    der_tde = res_tde.get_derived_params()
    cls_tde = res_tde.get_cmb_power_spectra(pars_tde, CMB_unit="muK")["total"]
    lens_tde = res_tde.get_lens_potential_cls(lmax=2500, CMB_unit="muK")

    # 3. Evaluación DESI DR2 (N = 13, k = 0)
    rd_tde = der_tde["rdrag"]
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
            preds.append(D_V(z) / rd_tde)
        elif q == "DM_over_rs":
            preds.append(D_M(z) / rd_tde)
        elif q == "DH_over_rs":
            preds.append(D_H(z) / rd_tde)
    diff_bao = np.array(preds) - mean_arr
    chi2_bao = float(diff_bao @ np.linalg.solve(cov_mat, diff_bao))

    # 4. Evaluación CMB Planck 2018 (theta_* y Delta chi^2_3x3)
    th_planck, th_err = 1.04110, 0.00031
    pull_th = (der_tde["thetastar"] - th_planck) / th_err
    chi2_th = pull_th ** 2

    ell = np.arange(2, 2501)
    dof_l = (2.0 * ell + 1.0) * 0.65
    N_TT, N_EE = ruido_planck_2018(ell)
    c2_tt, c2_3x3 = 0.0, 0.0
    for i, l in enumerate(range(2, 2501)):
        T_r, E_r, TE_r = cls_ref[l, 0], cls_ref[l, 1], cls_ref[l, 3]
        dT = cls_tde[l, 0] - T_r
        dE = cls_tde[l, 1] - E_r
        dTE = cls_tde[l, 3] - TE_r
        T_tot = T_r + N_TT[i]
        E_tot = E_r + N_EE[i]
        c2_tt += (dT ** 2) / ((2.0 / dof_l[i]) * (T_tot ** 2))
        cov_l = (1.0 / dof_l[i]) * np.array([
            [2.0 * T_tot**2,    2.0 * T_tot * TE_r,     2.0 * TE_r**2],
            [2.0 * T_tot * TE_r, T_tot * E_tot + TE_r**2, 2.0 * E_tot * TE_r],
            [2.0 * TE_r**2,     2.0 * E_tot * TE_r,     2.0 * E_tot**2]
        ])
        vec = np.array([dT, dTE, dE])
        c2_3x3 += float(vec @ np.linalg.solve(cov_l, vec))

    rel_pp = float(np.mean((lens_tde[8:2049, 0] - lens_ref[8:2049, 0]) / lens_ref[8:2049, 0]))

    print("=" * 106)
    print(" TEST 8: CIERRE ANALÍTICO DE PALATINI-STONEY CON k = 0 PARÁMETROS LIBRES ADICIONALES")
    print(" Ley cerrada: delta_b = ln(alpha^-1) - 3*n_b = 3.420244 (n_b = 0.5) | n_t0 = 28.509830")
    print("=" * 106)
    print(f" Parámetros Derivados (k=0): H0 = {H0:.6f} km/s/Mpc | Omega_L0 = {OMEGA_L0:.6f} | Omega_m0 = {omega_m:.6f}")
    print(f" Densidades Físicas        : Omega_m h^2 = {omega_m*(h**2):.6f} | Omega_DM,0 = {omega_m - OMEGA_B:.6f} | w_eff(0) = {w_eff_arr[-1]:.6f}")
    print("-" * 106)
    print(f" Escala Acústica CMB       : 100*theta_* = {der_tde['thetastar']:.6f} (Planck: 1.041100 +/- 0.000310 => Pull = {pull_th:+.2f}s)")
    print(f" Horizonte Sonoro          : r_drag = {rd_tde:.5f} Mpc (Planck Ref: {der_ref['rdrag']:.5f} Mpc)")
    print(f" Ajuste BAO DESI DR2 (N=13): chi^2_BAO = {chi2_bao:.4f} (chi^2/dof = {chi2_bao/13.0:.4f}, k = 0)")
    print(f" Ajuste Espectral CMB      : Delta chi^2_TT = +{c2_tt:.2f} | Delta chi^2_3x3 = +{c2_3x3:.2f} | Delta phi-phi = {rel_pp*100:+.3f}%")
    print("=" * 106)

if __name__ == "__main__":
    ejecutar_test8()