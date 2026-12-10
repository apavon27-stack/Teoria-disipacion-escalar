import hashlib
import os
import urllib.request
import numpy as np
from scipy.integrate import quad

# ==============================================================================
# TEST 3 — TEORÍA DE DISIPACIÓN ESCALAR (TDE): DINÁMICA PROPIA H_TDE(z) vs DESI DR2
# Versión consolidada definitiva:
#   1) Cierre normalizado exacto E_TDE(0) = 1
#   2) Huellas SHA-256 de bao_data v2.6 y vector ordenado de 13 predicciones
#   3) Cota de profundidad óptica de arrastre bariónico tau_d con factor 1/R(z)
# Autor: Alejandro Pavón (2026) | Licencia MIT
# ==============================================================================

ALPHA_INV = 137.035999
LN_ALPHA_INV = np.log(ALPHA_INV)
T_P = 5.391247e-44
MPC_TO_KM = 3.085677581491367e19
C_KM_S = 299792.458

# Calibración cerrada 1a (k = 0 parámetros libres)
NT0 = 28.509830
H0 = MPC_TO_KM / (T_P * (ALPHA_INV ** NT0))          # 68.685985... km/s/Mpc
OMEGA_L0 = np.log(NT0) / LN_ALPHA_INV               # 0.68091146...
T_CMB = 2.72548
N_EFF = 3.044
OMEGA_G = 2.469e-5 * ((T_CMB / 2.7255) ** 4) / ((H0 / 100.0) ** 2)
OMEGA_R = OMEGA_G * (1.0 + 0.2271 * N_EFF)          # 8.851e-5...

# Cierre analítico exacto por planitud (Omega_k = 0) en doble precisión
OMEGA_M = 1.0 - OMEGA_L0 - OMEGA_R                  # 0.31900002...
OMEGA_B_H2 = 0.02220
OMEGA_B = OMEGA_B_H2 / ((H0 / 100.0) ** 2)          # 0.047056...
RD_CAMB = 145.16                                    # Mpc (CAMB/RECFAST Test 2, 1a)

BASE_URL = (
    "https://raw."
    "githubusercontent.com/"
    "CobayaSampler/bao_data/v2.6/desi_bao_dr2/"
)
MEAN_FILE = "desi_gaussian_bao_ALL_GCcomb_mean.txt"
COV_FILE = "desi_gaussian_bao_ALL_GCcomb_cov.txt"

def sha256_archivo(ruta):
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        h.update(f.read())
    return h.hexdigest()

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

def verificar_arrastre_barionico(z_d=1059.94, tau_reio=0.054):
    """Evalúa r_d y acota Delta z_d mediante tau_d = int sigma_T n_e c / (R(z)(1+z)H(z)) dz."""
    R0 = (3.0 * OMEGA_B) / (4.0 * OMEGA_G)
    def integrando_rd(z, model):
        c_s = C_KM_S / np.sqrt(3.0 * (1.0 + R0 / (1.0 + z)))
        return c_s / (H0 * (E_TDE(z) if model == "TDE" else E_LCDM(z)))

    rd_tde, _ = quad(lambda z: integrando_rd(z, "TDE"), z_d, 1e7, epsabs=1e-10, epsrel=1e-10)
    rd_lcdm, _ = quad(lambda z: integrando_rd(z, "LCDM"), z_d, 1e7, epsabs=1e-10, epsrel=1e-10)

    # Cota sobre Delta z_d incluyendo factor 1/R(z) = (1+z)/R0 y escala RECFAST dz_ion ~ 80
    delta_H_max_tardio = max(abs(E_TDE(z) / E_LCDM(z) - 1.0) for z in np.linspace(0.0, 10.0, 200))
    delta_H_prim = abs(E_TDE(z_d) / E_LCDM(z_d) - 1.0)
    dtau_d_reio = tau_reio / R0
    dz_d_cota = 80.0 * (dtau_d_reio * delta_H_max_tardio + delta_H_prim)

    cs_zd = C_KM_S / np.sqrt(3.0 * (1.0 + R0 / (1.0 + z_d)))
    drd_cota = abs(rd_tde - rd_lcdm) + (cs_zd / (H0 * E_LCDM(z_d))) * dz_d_cota
    return rd_tde, rd_lcdm, dz_d_cota, drd_cota

def ejecutar_test3():
    z_arr, mean_arr, obs_types, cov_mat = cargar_datos_desi_dr2()
    sigma_diag = np.sqrt(np.diag(cov_mat))
    cierre_res = (OMEGA_R + OMEGA_M + OMEGA_L0) - 1.0
    rd_tde, rd_lcdm, dz_d_cota, drd_cota = verificar_arrastre_barionico()

    print("=" * 94)
    print(" 1. NORMALIZACIÓN EXACTA EN z=0, ARCHIVOS BAO (v2.6) Y COTA DE ARRASTRE BARIÓNICO")
    print("=" * 94)
    print(f" Omega_L0 = {OMEGA_L0:.12f} | Omega_M0 = {OMEGA_M:.12f} | Omega_R0 = {OMEGA_R:.12e}")
    print(f" Cierre z=0: (Omega_R0 + Omega_M0 + Omega_L0) - 1 = {cierre_res:.3e} | H_TDE(0) = {H0 * E_TDE(0.0):.8f}")
    print(f" {MEAN_FILE} | SHA256: {sha256_archivo(MEAN_FILE)}")
    print(f" {COV_FILE}  | SHA256: {sha256_archivo(COV_FILE)}")
    print(f" Cota arrastre (con 1/R(z)): |Delta z_d| < {dz_d_cota:.2e} => |Delta r_d| < {drd_cota:.2e} Mpc")

    print("\n" + "=" * 94)
    print(" 2. TABLA DEFINITIVA DE EXPANSIÓN: H_TDE(z) vs H_LCDM(z) (CALIBRACIÓN 1a, k = 0)")
    print("=" * 94)
    print(f" {'z':>8} | {'n_t(z)':>10} | {'H_TDE(z)':>14} | {'H_LCDM(z)':>14} | {'Delta H/H (%)':>14}")
    print("-" * 94)
    for z in [0.000, 0.295, 0.510, 0.622, 0.706, 0.934, 1.321, 1.484, 2.330, 1059.94, 1100.00]:
        et = E_TDE(z)
        el = E_LCDM(z)
        ht = H0 * et
        hl = H0 * el
        nt_z = NT0 - np.log(et) / LN_ALPHA_INV
        rel = ((ht - hl) / hl) * 100.0
        print(f" {z:8.3f} | {nt_z:10.6f} | {ht:14.4f} | {hl:14.4f} | {rel:+13.4e}%")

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
    chi2_lcdm = float((v_lcdm - mean_arr) @ np.linalg.solve(cov_mat, v_lcdm - mean_arr))
    chi2_tde = float((v_tde - mean_arr) @ np.linalg.solve(cov_mat, v_tde - mean_arr))

    print("\n" + "=" * 94)
    print(" 3. TABLA DEFINITIVA DE CONTRASTE DESI DR2 (N = 13, r_d = 145.16 Mpc, k = 0)")
    print("=" * 94)
    print(f" {'#':>2} | {'z':>6} | {'Observable':<10} | {'DESI DR2':>9} | {'LCDM (1a)':>10} | {'TDE H_TDE':>10} | {'Pull TDE':>9}")
    print("-" * 94)
    for i, (z, q, obs, p_l, p_t, sig) in enumerate(zip(z_arr, obs_types, mean_arr, v_lcdm, v_tde, sigma_diag), 1):
        print(f" {i:2d} | {z:6.3f} | {q:<10} | {obs:9.4f} | {p_l:10.4f} | {p_t:10.4f} | {(p_t-obs)/sig:+8.3f}s")
    print("-" * 94)
    print(f" Vector v_TDE (13 predicciones en orden exacto): {np.round(v_tde, 6).tolist()}")
    print(f" chi^2_BAO Fondo LCDM (1a) : {chi2_lcdm:.4f}")
    print(f" chi^2_BAO Dinámica H_TDE  : {chi2_tde:.4f} (Delta chi^2 = {chi2_tde - chi2_lcdm:+.4f})")
    print("=" * 94)

if __name__ == "__main__":
    ejecutar_test3()