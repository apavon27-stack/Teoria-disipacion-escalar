python
import numpy as np
from scipy.integrate import quad

# ==============================================================================
# TEST 3 — TEORÍA DE DISIPACIÓN ESCALAR (TDE): DINÁMICA PROPIA H_TDE(z) vs DESI DR2
# Incluye: 1) H_TDE(z) vs H_LCDM(z), 2) Cociente DM/DH (sin r_d), 3) chi^2 BAO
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
OMEGA_B = 0.02220 / ((H0 / 100.0) ** 2)             # 0.047056
OMEGA_R = 8.851e-5
OMEGA_M = 1.0 - OMEGA_L0 - OMEGA_R                  # 0.319000
RD_TDE = 145.16                                     # Mpc (invariante en z >= 1060)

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

def ejecutar_auditoria_completa():
    # TABLA 1: Comparación directa H_TDE(z) vs H_LCDM(z) (sin r_d)
    print("=" * 84)
    print(" TABLA 1: EXPANSIÓN H_TDE(z) vs H_LCDM(z) CON IDÉNTICOS PARÁMETROS EN z=0")
    print("=" * 84)
    print(f" {'z':>7} | {'n_t(z)':>10} | {'H_TDE(z)':>12} | {'H_LCDM(z)':>12} | {'Delta H':>10} | {'Delta H/H (%)':>13}")
    print("-" * 84)
    for z in [0.0, 0.295, 0.510, 0.622, 0.706, 0.934, 1.321, 1.484, 2.330, 1060.0]:
        et = E_TDE(z)
        el = E_LCDM(z)
        ht = H0 * et
        hl = H0 * el
        nt_z = NT0 - np.log(et) / LN_ALPHA_INV
        dh = ht - hl
        rel = (dh / hl) * 100.0
        print(f" {z:7.3f} | {nt_z:10.6f} | {ht:12.4f} | {hl:12.4f} | {dh:+10.4f} | {rel:+12.4e}%")

    # TABLA 2: Cociente Alcock-Paczynski D_M / D_H (independiente de r_d)
    print("\n" + "=" * 76)
    print(" TABLA 2: COCIENTE ANISÓTROPO D_M(z) / D_H(z) (INDEPENDIENTE DE r_d)")
    print("=" * 76)
    print(f" {'Trazador':<12} | {'z_eff':>6} | {'DESI DR2':>10} | {'TDE (H_TDE)':>12} | {'LCDM (1a)':>12}")
    print("-" * 76)
    pares = [
        ("LRG1", 0.510, DESI_DR2_MEAN[1] / DESI_DR2_MEAN[2]),
        ("LRG2", 0.706, DESI_DR2_MEAN[3] / DESI_DR2_MEAN[4]),
        ("LRG3+ELG1", 0.934, DESI_DR2_MEAN[5] / DESI_DR2_MEAN[6]),
        ("ELG2", 1.321, DESI_DR2_MEAN[7] / DESI_DR2_MEAN[8]),
        ("QSO", 1.484, DESI_DR2_MEAN[9] / DESI_DR2_MEAN[10]),
        ("Lya QSO", 2.330, DESI_DR2_MEAN[12] / DESI_DR2_MEAN[11]),
    ]
    for nombre, z, obs_ap in pares:
        ap_tde = D_M(z, "TDE") / D_H(z, "TDE")
        ap_lcdm = D_M(z, "LCDM") / D_H(z, "LCDM")
        print(f" {nombre:<12} | {z:6.3f} | {obs_ap:10.5f} | {ap_tde:12.5f} | {ap_lcdm:12.5f}")

    # TABLA 3: Contraste BAO completo (N = 13, k = 0)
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

    print("\n" + "=" * 76)
    print(" TABLA 3: CONTRASTE BAO COMPLETO H_TDE(z) vs DESI DR2 (N = 13, k = 0)")
    print("=" * 76)
    for lbl, obs, pred, sig in zip(DESI_DR2_LABELS, DESI_DR2_MEAN, v_tde, sigma_diag):
        pull = (pred - obs) / sig
        print(f" {lbl:<27} | {obs:9.4f} | {pred:9.4f} | {pull:+11.3f}s")
    print("-" * 76)
    print(f" RESULTADO FINAL TEST 3: chi^2_BAO = {chi2_tde:.4f} (chi^2/dof = {chi2_tde/13:.4f})")
    print("=" * 76)

if __name__ == "__main__":
    ejecutar_auditoria_completa()