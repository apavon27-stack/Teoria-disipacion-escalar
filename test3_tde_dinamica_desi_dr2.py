python
import numpy as np
from scipy.integrate import quad

# ==============================================================================
# TEST 3 — TEORÍA DE DISIPACIÓN ESCALAR (TDE): DINÁMICA PROPIA H_TDE(z) vs DESI DR2
# Autor: Alejandro Pavón (2026) | Licencia MIT
# ==============================================================================

# 1. Constantes y calibración cerrada de la TDE (k = 0 parámetros libres)
ALPHA_INV = 137.035999
LN_ALPHA_INV = np.log(ALPHA_INV)
T_P = 5.391247e-44                 # Tiempo de Planck (s)
MPC_TO_KM = 3.085677581491367e19   # km / Mpc
C_KM_S = 299792.458                # Velocidad de la luz (km/s)

NT0 = 28.509830                    # Exponente presente anclado (z = 0)
H0 = MPC_TO_KM / (T_P * (ALPHA_INV ** NT0))          # 68.685985 km/s/Mpc
OMEGA_L0 = np.log(NT0) / LN_ALPHA_INV               # 0.680911
OMEGA_B = 0.02220 / ((H0 / 100.0) ** 2)             # 0.047056 (prior BBN)
OMEGA_R = 8.851e-5                                  # T_CMB = 2.72548 K, N_eff = 3.044
OMEGA_M = 1.0 - OMEGA_L0 - OMEGA_R                  # 0.319000 (planitud Omega_k = 0)
RD_TDE = 145.16                                     # Mpc (invariante en z >= 1060)

# 2. Datos oficiales DESI DR2 embebidos (CobayaSampler/bao_data/v2.6/desi_bao_dr2)
DESI_DR2_LABELS = [
    "z=0.295 DV/rd (BGS)",
    "z=0.510 DM/rd (LRG1)", "z=0.510 DH/rd (LRG1)",
    "z=0.706 DM/rd (LRG2)", "z=0.706 DH/rd (LRG2)",
    "z=0.934 DM/rd (LRG3+ELG1)", "z=0.934 DH/rd (LRG3+ELG1)",
    "z=1.321 DM/rd (ELG2)", "z=1.321 DH/rd (ELG2)",
    "z=1.484 DM/rd (QSO)", "z=1.484 DH/rd (QSO)",
    "z=2.330 DH/rd (Lya)", "z=2.330 DM/rd (Lya)"
]

DESI_DR2_MEAN = np.array([
    7.94167639,
    13.58758434, 21.86294686,
    17.35069094, 19.45534918,
    21.57563956, 17.64149464,
    27.60085612, 14.17602155,
    30.51190063, 12.81699964,
    8.631545675, 38.98897396
])

DESI_DR2_COV = np.array([
    [5.79849059e-03, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00],
    [0.00000000e+00, 2.79051738e-02, -2.28561681e-02, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00],
    [0.00000000e+00, -2.28561681e-02, 1.80778671e-01, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00],
    [0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 3.13375447e-02, -2.01105664e-02, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00],
    [0.00000000e+00, 0.00000000e+00, 0.00000000e+00, -2.01105664e-02, 1.09100991e-01, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00],
    [0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 2.31339966e-02, -1.29811432e-02, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00],
    [0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, -1.29811432e-02, 5.33478921e-02, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00],
    [0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 1.01105675e-01, -2.92779209e-02, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00],
    [0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, -2.92779209e-02, 4.86175382e-02, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00],
    [0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 5.77451806e-01, -1.16362834e-01, 0.00000000e+00, 0.00000000e+00],
    [0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, -1.16362834e-01, 2.66267617e-01, 0.00000000e+00, 0.00000000e+00],
    [0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 1.02116471e-02, -2.23892263e-02],
    [0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, -2.23892263e-02, 2.82534306e-01]
])

# 3. Dinámica propia de expansión H_TDE(z) (Formulación A: Disipación Entrópica)
def E_TDE(z):
    """Resuelve E_TDE(z) = H_TDE(z)/H0 mediante iteración de punto fijo."""
    E = np.sqrt(OMEGA_R * (1.0 + z)**4 + OMEGA_M * (1.0 + z)**3 + OMEGA_L0)
    for _ in range(25):
        nt_z = NT0 - np.log(E) / LN_ALPHA_INV
        omega_L_z = np.log(nt_z) / LN_ALPHA_INV
        E = np.sqrt(OMEGA_R * (1.0 + z)**4 + OMEGA_M * (1.0 + z)**3 + omega_L_z)
    return E

def D_H(z):
    return C_KM_S / (H0 * E_TDE(z))

def D_M(z):
    val, _ = quad(D_H, 0.0, z, epsabs=1e-12, epsrel=1e-12)
    return val

def D_V(z):
    dm = D_M(z)
    dh = D_H(z)
    return (z * (dm ** 2) * dh) ** (1.0 / 3.0)

def evaluar_test3():
    v_tde = np.array([
        D_V(0.295) / RD_TDE,
        D_M(0.510) / RD_TDE, D_H(0.510) / RD_TDE,
        D_M(0.706) / RD_TDE, D_H(0.706) / RD_TDE,
        D_M(0.934) / RD_TDE, D_H(0.934) / RD_TDE,
        D_M(1.321) / RD_TDE, D_H(1.321) / RD_TDE,
        D_M(1.484) / RD_TDE, D_H(1.484) / RD_TDE,
        D_H(2.330) / RD_TDE, D_M(2.330) / RD_TDE,
    ])

    diff = v_tde - DESI_DR2_MEAN
    chi2_tde = float(diff @ np.linalg.solve(DESI_DR2_COV, diff))
    sigma_diag = np.sqrt(np.diag(DESI_DR2_COV))

    print("=" * 76)
    print(" TEST 3: DINÁMICA PROPIA H_TDE(z) vs. DESI DR2 (N = 13, k = 0)")
    print("=" * 76)
    print(f" H0 = {H0:.4f} km/s/Mpc | Omega_m = {OMEGA_M:.5f} | Omega_L0 = {OMEGA_L0:.5f}")
    print(f" Horizonte sonoro invariante: r_d = {RD_TDE:.2f} Mpc")
    print("-" * 76)
    print(f" {'Observable':<27} | {'DESI DR2':>9} | {'Pred TDE':>9} | {'Pull (sigma)':>12}")
    print("-" * 76)
    for lbl, obs, pred, sig in zip(DESI_DR2_LABELS, DESI_DR2_MEAN, v_tde, sigma_diag):
        pull = (pred - obs) / sig
        print(f" {lbl:<27} | {obs:9.4f} | {pred:9.4f} | {pull:+11.3f}s")
    print("-" * 76)
    print(f" RESULTADO FINAL TEST 3: chi^2_BAO = {chi2_tde:.4f} (chi^2/dof = {chi2_tde/13:.4f})")
    print("=" * 76)

if __name__ == "__main__":
    evaluar_test3()