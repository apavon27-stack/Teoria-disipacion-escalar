import os
import hashlib
import urllib.request
import numpy as np
from scipy.integrate import cumulative_trapezoid

# ==============================================================================
# TEST 10 — CONTRASTE OBSERVACIONAL CON SUPERNOVAS TIPO Ia PANTHEON+ (N = 1590)
# Evalúa el módulo de distancia mu(z) marginalizado sobre M_B con la matriz de
# covarianza completa (estadística + sistemática) de Pantheon+ (Brout et al. 2022)
# Compara: Fondo Lambda-CDM vs. TDE Base 1a (delta_b = 0) vs. TDE Palatini (delta_b = 3.4202)
# Autor: Alejandro Pavón (2026) | Licencia MIT
# ==============================================================================

ALPHA_INV = 137.035999
LN_ALPHA_INV = np.log(ALPHA_INV)
T_P = 5.391247e-44
MPC_TO_KM = 3.085677581491367e19
C_KM_S = 299792.458

NT0 = 28.509830
NB = 0.5
DELTA_B_PALATINI = LN_ALPHA_INV - 3.0 * NB          # 3.420244
H0 = MPC_TO_KM / (T_P * (ALPHA_INV ** NT0))          # 68.685985 km/s/Mpc
OMEGA_R0 = 8.865335813609e-5
PANTHEON_BASE = (
    "https://raw."
    "githubusercontent.com/"
    "PantheonPlusSH0ES/DataRelease/main/Pantheon%2B_Data/4_DISTANCES_AND_COVAR/"
)
DAT_FILE = "Pantheon+SH0ES.dat"
COV_FILE = "Pantheon+SH0ES_STAT+SYS.cov"

def sha256_archivo(ruta):
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        h.update(f.read())
    return h.hexdigest()

def descargar_pantheon_plus():
    for fname in (DAT_FILE, COV_FILE):
        if not os.path.exists(fname):
            print(f" Descargando {fname} desde PantheonPlusSH0ES/DataRelease...")
            urllib.request.urlretrieve(PANTHEON_BASE + fname, fname)

def cargar_datos_pantheon(z_min=0.01):
    descargar_pantheon_plus()
    # Columnas en Pantheon+SH0ES.dat:
    # 0: CID, 2: zHD, 4: zCMB, 6: zHEL, 8: m_b_corr, 10: MU_SH0ES
    raw = np.genfromtxt(DAT_FILE, names=True, dtype=None, encoding="utf-8")
    z_hd = raw["zHD"].astype(float)
    z_hel = raw["zHEL"].astype(float)
    m_b = raw["m_b_corr"].astype(float)

    with open(COV_FILE, "r") as f:
        n_tot = int(f.readline().strip())
        cov_flat = np.loadtxt(f)
    cov_full = cov_flat.reshape((n_tot, n_tot))

    # Corte estándar de flujo de Hubble (zHD > 0.01) para minimizar ruido de velocidades peculiares
    mask = z_hd > z_min
    idx = np.where(mask)[0]
    cov_sub = cov_full[np.ix_(idx, idx)]
    return z_hd[mask], z_hel[mask], m_b[mask], cov_sub

def construir_interpolador_mu(modelo="TDE_PALATINI"):
    if modelo == "LCDM_1A":
        omL0 = np.log(NT0) / LN_ALPHA_INV
        omM0 = 1.0 - omL0 - OMEGA_R0
        def E_fn(z):
            return np.sqrt(OMEGA_R0 * (1.0 + z)**4 + omM0 * (1.0 + z)**3 + omL0)
    else:
        db = 0.0 if modelo == "TDE_1A" else DELTA_B_PALATINI
        omL0 = np.log(NT0 + db) / LN_ALPHA_INV
        omM0 = 1.0 - omL0 - OMEGA_R0
        def E_fn(z):
            if z == 0.0:
                return 1.0
            E = np.sqrt(OMEGA_R0 * (1.0 + z)**4 + omM0 * (1.0 + z)**3 + omL0)
            for _ in range(25):
                nt_z = NT0 - np.log(E) / LN_ALPHA_INV
                omL_z = np.log(nt_z + db) / LN_ALPHA_INV
                E = np.sqrt(OMEGA_R0 * (1.0 + z)**4 + omM0 * (1.0 + z)**3 + omL_z)
            return E

    z_grid = np.linspace(0.0, 2.5, 25000)
    inv_E = np.array([1.0 / E_fn(z) for z in z_grid])
    dc_grid = (C_KM_S / H0) * cumulative_trapezoid(inv_E, z_grid, initial=0.0)
    return z_grid, dc_grid, omL0, omM0

def chi2_pantheon_marginalizado(z_hd, z_hel, m_b, cov_mat, z_grid, dc_grid):
    """
    Calcula chi^2 marginalizado analíticamente sobre la magnitud absoluta M_B:
    mu_th(z) = 5 * log10[(1 + z_hel) * D_C(z_hd)] + 25
    chi^2_marg = A - B^2 / C, donde Delta = m_b - mu_th
    """
    dc_sn = np.interp(z_hd, z_grid, dc_grid)
    dl_sn = (1.0 + z_hel) * dc_sn
    mu_th = 5.0 * np.log10(dl_sn) + 25.0

    delta = m_b - mu_th
    ones = np.ones_like(delta)

    cinv_delta = np.linalg.solve(cov_mat, delta)
    cinv_ones = np.linalg.solve(cov_mat, ones)

    A = float(delta @ cinv_delta)
    B = float(ones @ cinv_delta)
    C = float(ones @ cinv_ones)

    mb_best = B / C
    chi2_marg = A - (B ** 2) / C
    return chi2_marg, mb_best

def ejecutar_test10():
    z_hd, z_hel, m_b, cov_sub = cargar_datos_pantheon(z_min=0.01)
    n_sn = len(z_hd)

    print("=" * 106)
    print(f" TEST 10: CONTRASTE CON SUPERNOVAS TIPO Ia PANTHEON+ (N = {n_sn} SN Ia, z_HD > 0.01, k = 0)")
    print(" Covarianza completa estadística + sistemática (Brout et al. 2022) | Marginalizado en M_B")
    print("=" * 106)
    print(f" SHA-256 {DAT_FILE:<30}: {sha256_archivo(DAT_FILE)}")
    print(f" SHA-256 {COV_FILE:<30}: {sha256_archivo(COV_FILE)}")
    print("-" * 106)
    print(f" {'Modelo':<34} | {'Omega_L0':>9} | {'Omega_m0':>9} | {'M_B óptimo':>10} | {'chi^2_SN':>11} | {'chi^2/dof':>10} | {'Delta chi^2':>11}")
    print("-" * 106)

    chi2_ref = None
    for nombre, clave in [
        ("Fondo Lambda-CDM (Calib. 1a)", "LCDM_1A"),
        ("TDE Base 1a (delta_b = 0, k=0)", "TDE_1A"),
        ("TDE Palatini (delta_b = 3.4202, k=0)", "TDE_PALATINI"),
    ]:
        zg, dcg, oml, omm = construir_interpolador_mu(clave)
        c2, mb = chi2_pantheon_marginalizado(z_hd, z_hel, m_b, cov_sub, zg, dcg)
        if chi2_ref is None:
            chi2_ref = c2
        print(f" {nombre:<34} | {oml:9.6f} | {omm:9.6f} | {mb:10.4f} | {c2:11.4f} | {c2/(n_sn-1):10.4f} | {c2 - chi2_ref:+11.4f}")
    print("=" * 106)

if __name__ == "__main__":
    ejecutar_test10()