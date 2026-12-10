import urllib.request
import os
import numpy as np
from scipy.integrate import quad

# ==============================================================================
# TEST 3 — TEORÍA DE DISIPACIÓN ESCALAR (TDE): DINÁMICA PROPIA H_TDE(z) vs DESI DR2
# Carga directa de CobayaSampler/bao_data v2.6 (desi_bao_dr2) y contraste unificado
# Autor: Alejandro Pavón (2026) | Licencia MIT
# ==============================================================================

ALPHA_INV = 137.035999
LN_ALPHA_INV = np.log(ALPHA_INV)
T_P = 5.391247e-44
MPC_TO_KM = 3.085677581491367e19
C_KM_S = 299792.458

NT0 = 28.509830
H0 = MPC_TO_KM / (T_P * (ALPHA_INV ** NT0))          # 68.685985 km/s/Mpc
OMEGA_L0 = np.log(NT0) / LN_ALPHA_INV               # 0.680911
OMEGA_B_H2 = 0.02220
OMEGA_B = OMEGA_B_H2 / ((H0 / 100.0) ** 2)          # 0.047056
T_CMB = 2.72548                                     # K (COBE/FIRAS)
N_EFF = 3.044
OMEGA_G = 2.469e-5 * ((T_CMB / 2.7255) ** 4) / ((H0 / 100.0) ** 2)
OMEGA_R = OMEGA_G * (1.0 + 0.2271 * N_EFF)          # 8.851e-5
OMEGA_M = 1.0 - OMEGA_L0 - OMEGA_R                  # 0.319000
RD_CAMB = 145.16                                    # Mpc (CAMB/RECFAST Test 2, 1a)

BASE_URL = (
    "https://raw."
    "https://githubusercontent.com"
    "CobayaSampler/bao_data/v2.6/desi_bao_dr2/"
)
MEAN_FILE = "desi_gaussian_bao_ALL_GCcomb_mean.txt"
COV_FILE = "desi_gaussian_bao_ALL_GCcomb_cov.txt"

def cargar_datos_desi_dr2():
    for fname in (MEAN_FILE, COV_FILE):
        if not os.path.exists(fname):
            urllib.request.urlretrieve(BASE_URL + fname, fname)
    z_arr = np.loadtxt(MEAN_FILE, usecols=0)
    mean_arr = np.loadtxt(MEAN_FILE, usecols=1)
    obs_types = np.loadtxt(MEAN_FILE, usecols=2, dtype=str)
    cov_mat = np.loadtxt(COV_FILE)
    return z_arr, mean_arr, obs_types, cov_mat

def E_TDE(z):
    E = np.sqrt(OMEGA_R * (1.0 + z)**4 + OMEGA_M * (1.0 + z)**3 + OMEGA_L0)
    for _ in range(25):
        nt_z = NT0 - np.log(E) / LN_ALPHA_INV
        omega_L_z = np.log(nt_z) / LN_ALPHA_INV
        E = np.sqrt(OMEGA_R * (1.0 + z)**4 + OMEGA_M * (1.0 + z)**3 + omega_L_z)
    return E

def E_LCDM(z):
    return np.sqrt(OMEGA_R * (1.0 + z)**4 + OMEGA_M * (1.0 + z)**3 + OMEGA_L0)

def D_H(z, model="TDE"):
    E_fn = E_TDE if model == "TDE" else E_LCDM
    return C_KM_S / (H0 * E_fn(z))

def D_M(z, model="TDE"):
    val, _ = quad(lambda zp: D_H(zp, model), 0.0, z, epsabs=1e-12, epsrel=1e-12)
    return val

def D_V(z, model="TDE"):
    dm = D_M(z, model)
    dh = D_H(z, model)
    return (z * (dm ** 2) * dh) ** (1.0 / 3.0)

def evaluar_integral_rd(z_d=1059.94):
    R_b_gamma_0 = (3.0 * OMEGA_B) / (4.0 * OMEGA_G)
    def integrando(z, model):
        c_s = C_KM_S / np.sqrt(3.0 * (1.0 + R_b_gamma_0 / (1.0 + z)))
        return c_s / (H0 * (E_TDE(z) if model == "TDE" else E_LCDM(z)))

    rd_tde, _ = quad(lambda z: integrando(z, "TDE"), z_d, 1e7, epsabs=1e-10, epsrel=1e-10)
    rd_lcdm, _ = quad(lambda z: integrando(z, "LCDM"), z_d, 1e7, epsabs=1e-10, epsrel=1e-10)
    return rd_tde, rd_lcdm

def ejecutar_test3():
    z_arr, mean_arr, obs_types, cov_mat = cargar_datos_desi_dr2()
    sigma_diag = np.sqrt(np.diag(cov_mat))

    def vector_modelo(model, rd_val):
        preds = []
        for z, q in zip(z_arr, obs_types):
            if q == "DV_over_rs":
                preds.append(D_V(z, model) / rd_val)
            elif q == "DM_over_rs":
                preds.append(D_M(z, model) / rd_val)
            elif q == "DH_over_rs":
                preds.append(D_H(z, model) / rd_val)
        return np.array(preds)

    v_lcdm = vector_modelo("LCDM", RD_CAMB)
    v_tde = vector_modelo("TDE", RD_CAMB)

    diff_lcdm = v_lcdm - mean_arr
    diff_tde = v_tde - mean_arr

    chi2_lcdm = float(diff_lcdm @ np.linalg.solve(cov_mat, diff_lcdm))
    chi2_tde = float(diff_tde @ np.linalg.solve(cov_mat, diff_tde))

    rd_int_tde, rd_int_lcdm = evaluar_integral_rd()

    print("=" * 92)
    print(" CONTRASTE UNIFICADO DESI DR2 (bao_data v2.6) — MISMA MATRIZ DE COVARIANZA (k = 0)")
    print("=" * 92)
    print(f" {'z':>6} | {'Observable':<11} | {'DESI DR2':>9} | {'LCDM (1a)':>10} | {'TDE H_TDE':>10} | {'Pull TDE':>9}")
    print("-" * 92)
    for z, q, obs, p_l, p_t, sig in zip(z_arr, obs_types, mean_arr, v_lcdm, v_tde, sigma_diag):
        print(f" {z:6.3f} | {q:<11} | {obs:9.4f} | {p_l:10.4f} | {p_t:10.4f} | {(p_t-obs)/sig:+8.3f}s")
    print("-" * 92)
    print(f" chi^2_BAO Test 2 (Fondo LCDM 1a, r_d = 145.16 Mpc) : {chi2_lcdm:.4f}")
    print(f" chi^2_BAO Test 3 (Dinámica H_TDE, r_d = 145.16 Mpc): {chi2_tde:.4f} (Delta chi^2 = {chi2_tde - chi2_lcdm:+.4f})")
    print(f" Verificación integral r_d (z_d = 1059.94): r_d(TDE) = {rd_int_tde:.6f} Mpc vs r_d(LCDM) = {rd_int_lcdm:.6f} Mpc")
    print("=" * 92)

    print("\n" + "=" * 88)
    print(" TABLA EXPORTADA H_TDE(z) vs H_LCDM(z) (CALIBRACIÓN 1a, k = 0)")
    print("=" * 88)
    print(f" {'z':>8} | {'n_t(z)':>10} | {'H_TDE(z)':>14} | {'H_LCDM(z)':>14} | {'Delta H/H (%)':>14}")
    print("-" * 88)
    for z in [0.000, 0.295, 0.510, 0.622, 0.706, 0.934, 1.321, 1.484, 2.330, 1059.94, 1100.00]:
        et = E_TDE(z)
        el = E_LCDM(z)
        ht = H0 * et
        hl = H0 * el
        nt_z = NT0 - np.log(et) / LN_ALPHA_INV
        rel = ((ht - hl) / hl) * 100.0
        print(f" {z:8.3f} | {nt_z:10.6f} | {ht:14.4f} | {hl:14.4f} | {rel:+13.4e}%")
    print("=" * 88)

if __name__ == "__main__":
    ejecutar_test3()