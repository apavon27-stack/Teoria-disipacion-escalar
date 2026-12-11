import numpy as np
from scipy.integrate import solve_ivp, quad, cumulative_trapezoid

# ==============================================================================
# TEST 4 — RESOLUCIÓN AUTOCONSISTENTE DE ARRASTRE BARIÓNICO (RECFAST + 1/R(z))
# Separa: 1) Efecto de H_TDE(z) a z_d fijo, y 2) Efecto del desplazamiento Delta z_d
# Autor: Alejandro Pavón (2026) | Licencia MIT
# ==============================================================================

# 1. Constantes físicas (CODATA / SI) y calibración cerrada TDE 1a (k = 0)
ALPHA_INV = 137.035999
LN_ALPHA_INV = np.log(ALPHA_INV)
T_P = 5.391247e-44
MPC_TO_KM = 3.085677581491367e19
C_M_S = 299792458.0
C_KM_S = C_M_S / 1e3

K_B = 1.380649e-23
H_PLANCK = 6.62607015e-34
M_E = 9.1093837015e-31
M_P = 1.67262192369e-27
G_NEWTON = 6.67430e-11
SIGMA_T = 6.6524587321e-29
E_ION_H = 13.59843449 * 1.602176634e-19
E_LYA = 0.75 * E_ION_H
LAMBDA_2S1S = 8.22458
A_RAD = 7.56573325e-16

NT0 = 28.509830
H0 = MPC_TO_KM / (T_P * (ALPHA_INV ** NT0))          # 68.68598505 km/s/Mpc
H0_SI = H0 / MPC_TO_KM                              # s^-1
h = H0 / 100.0
OMEGA_L0 = np.log(NT0) / LN_ALPHA_INV               # 0.680911185124
T_CMB = 2.72548
N_EFF = 3.044
OMEGA_G = 2.469e-5 * ((T_CMB / 2.7255) ** 4) / (h ** 2)
OMEGA_R = OMEGA_G * (1.0 + 0.2271 * N_EFF)          # 8.85096814e-5
OMEGA_M = 1.0 - OMEGA_L0 - OMEGA_R                  # 0.319000305195
OMEGA_B_H2 = 0.02220
OMEGA_B = OMEGA_B_H2 / (h ** 2)
Y_P = 0.2453                                        # Fracción primordial de He (BBN)

RHO_C0 = 3.0 * (H0_SI ** 2) / (8.0 * np.pi * G_NEWTON)
N_H0 = (OMEGA_B * RHO_C0 / M_P) * (1.0 - Y_P)       # Densidad numérica actual de H (m^-3)
F_HE = Y_P / (4.0 * (1.0 - Y_P))
R0 = (3.0 * OMEGA_B) / (4.0 * OMEGA_G)              # R(z) = R0 / (1 + z)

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

def resolver_recombinacion_recfast(model="LCDM"):
    """Integra las EDOs de recombinación RECFAST (F=1.14) y temperatura de materia Tm(z)."""
    E_fn = E_TDE if model == "TDE" else E_LCDM

    def rhs(z, y):
        x_p, T_mat = y
        T_rad = T_CMB * (1.0 + z)
        H_si = H0_SI * E_fn(z)
        n_H = N_H0 * ((1.0 + z) ** 3)

        t4 = T_mat / 1e4
        alpha_B = 1.14 * 1e-19 * (4.309 * (t4 ** -0.6166)) / (1.0 + 0.6703 * (t4 ** 0.5300))
        beta_B = alpha_B * ((2.0 * np.pi * M_E * K_B * T_mat / (H_PLANCK ** 2)) ** 1.5) * np.exp(-0.25 * E_ION_H / (K_B * T_mat))

        K_H = ((C_M_S * H_PLANCK / E_LYA) ** 3) / (8.0 * np.pi * H_si)
        C_peebles = (1.0 + K_H * LAMBDA_2S1S * n_H * (1.0 - x_p)) / (1.0 + K_H * (LAMBDA_2S1S + beta_B) * n_H * (1.0 - x_p))

        dxp_dz = (C_peebles / ((1.0 + z) * H_si)) * (
            alpha_B * (x_p ** 2) * n_H - beta_B * (1.0 - x_p) * np.exp(-0.75 * E_ION_H / (K_B * T_mat))
        )
        u_rad = A_RAD * (T_rad ** 4)
        t_compt = (3.0 * M_E * C_M_S) / (8.0 * SIGMA_T * u_rad)
        dTm_dz = (2.0 * T_mat / (1.0 + z)) - (x_p / (1.0 + F_HE + x_p)) * (T_rad - T_mat) / ((1.0 + z) * H_si * t_compt)
        return [dxp_dz, dTm_dz]

    z_eval = np.linspace(1800.0, 0.0, 18001)
    sol = solve_ivp(rhs, [1800.0, 0.0], [0.99999, T_CMB * 1801.0], t_eval=z_eval, method="Radau", rtol=1e-11, atol=1e-13)
    return sol.t[::-1], sol.y[0][::-1]

def calcular_rd(z_d, model="LCDM"):
    E_fn = E_TDE if model == "TDE" else E_LCDM
    val, _ = quad(
        lambda z: (C_KM_S / np.sqrt(3.0 * (1.0 + R0 / (1.0 + z)))) / (H0 * E_fn(z)),
        z_d, 1e7, epsabs=1e-12, epsrel=1e-12
    )
    return val

def ejecutar_analisis_arrastre():
    z_l, xe_l_base = resolver_recombinacion_recfast("LCDM")
    z_t, xe_t_base = resolver_recombinacion_recfast("TDE")
    pref = (SIGMA_T * N_H0 * C_M_S) / (R0 * H0_SI)

    print("=" * 92)
    print(" RESOLUCIÓN AUTOCONSISTENTE DE tau_d(z_d) = 1 CON RECFAST Y FACTOR 1/R(z)")
    print("=" * 92)
    print(f" R0 = 3*Omega_b / (4*Omega_gamma) = {R0:.6f} | Y_p = {Y_P:.4f}")
    print("-" * 92)

    for incluir_reio, etiqueta in [(False, "Sin reionización (criterio estándar CAMB rdrag)"),
                                   (True,  "Con reionización tanh (z_re=7.67, dz=0.5)")]:
        xl = xe_l_base.copy()
        xt = xe_t_base.copy()
        if incluir_reio:
            y_re = (1.0 + 7.67) ** 1.5
            dy_re = 1.5 * np.sqrt(1.0 + 7.67) * 0.5
            xe_reio = ((1.0 + F_HE) / 2.0) * (1.0 + np.tanh((y_re - (1.0 + z_l) ** 1.5) / dy_re))
            xl = np.maximum(xl, xe_reio)
            xt = np.maximum(xt, xe_reio)

        E_l_arr = np.array([E_LCDM(z) for z in z_l])
        E_t_arr = np.array([E_TDE(z) for z in z_t])

        tau_l = cumulative_trapezoid(pref * ((1.0 + z_l) ** 3) * xl / E_l_arr, z_l, initial=0.0)
        tau_t = cumulative_trapezoid(pref * ((1.0 + z_t) ** 3) * xt / E_t_arr, z_t, initial=0.0)

        zd_l = float(np.interp(1.0, tau_l, z_l))
        zd_t = float(np.interp(1.0, tau_t, z_t))
        dz_d = zd_t - zd_l

        rd_l = calcular_rd(zd_l, "LCDM")
        rd_t_fijo = calcular_rd(zd_l, "TDE")
        rd_t_auto = calcular_rd(zd_t, "TDE")

        drd_H = rd_t_fijo - rd_l
        drd_zd = rd_t_auto - rd_t_fijo
        drd_tot = rd_t_auto - rd_l

        print(f" CASO: {etiqueta}")
        print(f"   z_d (LCDM) = {zd_l:.6f} | z_d (TDE) = {zd_t:.6f} | Delta z_d = {dz_d:+.4e}")
        print(f"   r_d (LCDM)               = {rd_l:.8f} Mpc")
        print(f"   r_d (TDE, z_d fijo)      = {rd_t_fijo:.8f} Mpc  [Efecto H(z)  : {drd_H:+.4e} Mpc]")
        print(f"   r_d (TDE, z_d resuelto)  = {rd_t_auto:.8f} Mpc  [Efecto Delta z_d: {drd_zd:+.4e} Mpc]")
        print(f"   Diferencia total Delta r_d = {drd_tot:+.4e} Mpc (relativa: {drd_tot/rd_l:+.4e})")
        print("-" * 92)

if __name__ == "__main__":
    ejecutar_analisis_arrastre()