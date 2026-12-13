import os
import urllib.request
import numpy as np
from scipy.integrate import quad
import camb
from camb.dark_energy import DarkEnergyPPF

# ==============================================================================
# TEST 5D — DESCOMPOSICIÓN DE THETA_* (r_*, D_M, z_*, r_drag) Y BARRIDO DE n_t0
# Evalúa:
#   Parte 1: z_*, r_*, D_M(z_*), r_drag, sum(m_nu) y 100*theta_* en los 3 modelos
#   Parte 2: Barrido sistemático de n_t0 manteniendo relaciones de cierre TDE (k=0),
#            calculando H0, Omega_m0, 100*theta_* y chi^2_BAO (DESI DR2 bao_data v2.6)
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

def construir_modelo_tde(nt0, lmax=1500, lens_acc=0):
    H0 = MPC_TO_KM / (T_P * (ALPHA_INV ** nt0))
    h = H0 / 100.0
    omega_L0 = np.log(nt0) / LN_ALPHA_INV
    omega_b = OMEGA_B_H2 / (h ** 2)

    pars = camb.CAMBparams()
    # Estimación inicial de omch2 para obtener Omega_r exacto de CAMB
    pars.set_cosmology(H0=H0, ombh2=OMEGA_B_H2, omch2=0.12, mnu=0.0, omk=0.0, tau=TAU_REIO, TCMB=T_CMB, nnu=N_EFF)
    bg = camb.get_background(pars)
    omega_r = bg.get_Omega("photon", 0.0) + bg.get_Omega("neutrino", 0.0)
    omega_m = 1.0 - omega_L0 - omega_r
    omch2 = (omega_m - omega_b) * (h ** 2)

    def E_tde(z):
        if z == 0.0:
            return 1.0
        E = np.sqrt(omega_r * (1.0 + z)**4 + omega_m * (1.0 + z)**3 + omega_L0)
        for _ in range(25):
            nt_z = nt0 - np.log(E) / LN_ALPHA_INV
            omL_z = np.log(nt_z) / LN_ALPHA_INV
            E = np.sqrt(omega_r * (1.0 + z)**4 + omega_m * (1.0 + z)**3 + omL_z)
        return E

    a_grid = np.logspace(-6, 0, 3000)
    z_grid = (1.0 / a_grid) - 1.0
    omL_arr = np.array([np.log(nt0 - np.log(E_tde(z)) / LN_ALPHA_INV) / LN_ALPHA_INV for z in z_grid])
    w_eff_arr = -1.0 - (1.0 / 3.0) * np.gradient(np.log(omL_arr), np.log(a_grid))

    pars.set_cosmology(H0=H0, ombh2=OMEGA_B_H2, omch2=omch2, mnu=0.0, omk=0.0, tau=TAU_REIO, TCMB=T_CMB, nnu=N_EFF)
    pars.InitPower.set_params(As=A_S, ns=N_S, pivot_scalar=K_PIVOT)
    de = DarkEnergyPPF()
    de.set_w_a_table(a_grid, w_eff_arr)
    de.cs2 = 1.0
    pars.DarkEnergy = de
    pars.set_for_lmax(lmax, lens_potential_accuracy=lens_acc)
    res = camb.get_results(pars)
    return H0, omega_L0, omega_m, omch2, E_tde, res

def chi2_bao_tde(H0, E_tde, rd_val, z_arr, mean_arr, obs_types, cov_mat):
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

def ejecutar_test5d():
    z_arr, mean_arr, obs_types, cov_mat = cargar_desi_dr2()

    # PARTE 1: Descomposición exacta de theta_* = r_* / D_M(z_*) en los 3 modelos
    # 1) Lambda-CDM Ref. Planck 2018 (mnu = 0.06 eV)
    pars_ref = camb.CAMBparams()
    pars_ref.set_cosmology(H0=67.36, ombh2=0.02237, omch2=0.1200, mnu=0.06, omk=0.0, tau=TAU_REIO, TCMB=2.7255, nnu=N_EFF)
    pars_ref.InitPower.set_params(As=A_S, ns=N_S, pivot_scalar=K_PIVOT)
    pars_ref.set_for_lmax(2500, lens_potential_accuracy=1)
    res_ref = camb.get_results(pars_ref)

    # 2) Fondo Lambda-CDM Calib. 1a (nt0 = 28.509830, mnu = 0.00 eV)
    H0_1a, omL_1a, omM_1a, omch2_1a, E_tde_1a, res_tde_1a = construir_modelo_tde(28.509830, lmax=2500, lens_acc=1)
    pars_l1a = camb.CAMBparams()
    pars_l1a.set_cosmology(H0=H0_1a, ombh2=OMEGA_B_H2, omch2=omch2_1a, mnu=0.0, omk=0.0, tau=TAU_REIO, TCMB=T_CMB, nnu=N_EFF)
    pars_l1a.InitPower.set_params(As=A_S, ns=N_S, pivot_scalar=K_PIVOT)
    pars_l1a.set_for_lmax(2500, lens_potential_accuracy=1)
    res_l1a = camb.get_results(pars_l1a)

    print("=" * 118)
    print(" PARTE 1: DESCOMPOSICIÓN EXACTA DE LA ESCALA ACÚSTICA theta_* = r_* / D_M(z_*) Y r_drag")
    print("=" * 118)
    print(f" {'Modelo':<28} | {'sum m_nu':>8} | {'z_*':>10} | {'r_* [Mpc]':>10} | {'D_M(z_*) [Mpc]':>14} | {'100*theta_*':>11} | {'r_drag [Mpc]':>12}")
    print("-" * 118)

    datos_p1 = {}
    for nombre, mnu_val, res in [
        ("Lambda-CDM Ref (Planck 2018)", 0.06, res_ref),
        ("Fondo Lambda-CDM (Calib. 1a)", 0.00, res_l1a),
        ("Fondo TDE + PPF (Calib. 1a)",  0.00, res_tde_1a),
    ]:
        der = res.get_derived_params()
        zstar = der["zstar"]
        rstar = der["rstar"]
        dm_star = res.angular_diameter_distance(zstar) * (1.0 + zstar)
        th100 = 100.0 * (rstar / dm_star)
        rdrag = der["rdrag"]
        datos_p1[nombre] = (zstar, rstar, dm_star, th100, rdrag)
        print(f" {nombre:<28} | {mnu_val:6.2f}eV | {zstar:10.4f} | {rstar:10.4f} | {dm_star:14.2f} | {th100:11.6f} | {rdrag:12.5f}")

    # Descomposición relativa entre TDE (1a) y Planck Ref
    zs_r, rs_r, dm_r, th_r, rd_r = datos_p1["Lambda-CDM Ref (Planck 2018)"]
    zs_t, rs_t, dm_t, th_t, rd_t = datos_p1["Fondo TDE + PPF (Calib. 1a)"]
    d_th_rel = (th_t - th_r) / th_r
    d_rs_rel = (rs_t - rs_r) / rs_r
    d_dm_rel = (dm_t - dm_r) / dm_r
    print("-" * 118)
    print(f" Desfase total TDE(1a) vs Planck: Delta(theta_*)/theta_* = {d_th_rel*100:+.4f}% ({th_t - th_r:+.6f} en 100*theta_*)")
    print(f"   -> Contribución de r_*  : Delta(r_*)/r_*   = {d_rs_rel*100:+.4f}% (explica {abs(d_rs_rel/d_th_rel)*100:.1f}% del desfase)")
    print(f"   -> Contribución de D_M  : -Delta(D_M)/D_M  = {-d_dm_rel*100:+.4f}% (explica {abs(d_dm_rel/d_th_rel)*100:.1f}% del desfase)")

    # PARTE 2: Barrido sistemático de n_t0 manteniendo relaciones de cierre TDE (k = 0)
    print("\n" + "=" * 118)
    print(" PARTE 2: BARRIDO DE n_t0 CON RELACIONES DE CIERRE TDE (Omega_b h^2 = 0.02220, sum m_nu = 0)")
    print("=" * 118)
    print(f" {'n_t0':>10} | {'H0 [km/s/Mpc]':>13} | {'Omega_L0':>9} | {'Omega_m0':>9} | {'Omega_m h^2':>11} | {'r_drag [Mpc]':>12} | {'100*theta_*':>11} | {'chi2_BAO (DR2)':>14}")
    print("-" * 118)

    nt0_grid = np.linspace(28.495, 28.535, 17)
    nt0_grid = np.sort(np.unique(np.append(nt0_grid, [28.509830, 28.514430])))
    # Asegurar que el punto nominal 28.509830 esté incluido exactamente
    nt0_grid = np.sort(np.unique(np.append(nt0_grid, 28.509830)))

    for nt0 in nt0_grid:
        H0, omL, omM, omch2, E_tde, res = construir_modelo_tde(nt0, lmax=1200, lens_acc=0)
        der = res.get_derived_params()
        rd = der["rdrag"]
        th100 = der["thetastar"]
        om_mh2 = omM * ((H0 / 100.0) ** 2)
        c2_bao = chi2_bao_tde(H0, E_tde, rd, z_arr, mean_arr, obs_types, cov_mat)
        marca = " <-- 1a (DESI)" if abs(nt0 - 28.509830) < 1e-6 else (" <-- Cruce Planck" if abs(nt0 - 28.514430) < 1e-6 else "")
        print(f" {nt0:10.6f} | {H0:13.4f} | {omL:9.6f} | {omM:9.6f} | {om_mh2:11.6f} | {rd:12.5f} | {th100:11.6f} | {c2_bao:14.4f}{marca}")
    print("=" * 118)

if __name__ == "__main__":
    ejecutar_test5d()