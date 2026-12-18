import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq

# ==============================================================================
# TEST 6A (ACTUALIZADO) — REBOTE PALATINI-EiBI EN LA FRONTERA DE STONEY (n_b = 0.5)
# Y EMPALME C^1 EXACTO EN EL NODO n_t = 1.0 CON UNA ÚNICA ECUACIÓN DE FONDO
# Autor: Alejandro Pavón (2026) | Licencia MIT
# ==============================================================================

# 1. Constantes físicas fundamentales (CODATA / Planck)
ALPHA_INV = 137.035999
ALPHA = 1.0 / ALPHA_INV
LN_ALPHA_INV = np.log(ALPHA_INV)

G = 6.67430e-11                     # m^3 kg^-1 s^-2
C = 2.99792458e8                    # m s^-1
HBAR = 1.054571817e-34              # J s
KB = 1.380649e-23                   # J K^-1
MPC_TO_KM = 3.085677581491367e19

# Escala de Planck (n_t = 0)
L_P = np.sqrt(HBAR * G / (C ** 3))  # 1.616255e-35 m
T_P = L_P / C                       # 5.391247e-44 s
M_P = np.sqrt(HBAR * C / G)         # 2.176434e-8 kg
RHO_P = M_P / (L_P ** 3)            # 5.15500e96 kg m^-3

# Escala de Stoney (n_b = 0.5)
NB = 0.5
M_S = M_P * np.sqrt(ALPHA)          # 1.859209e-9 kg
L_S = L_P * np.sqrt(ALPHA)          # 1.380678e-36 m
T_S = T_P * np.sqrt(ALPHA)          # 4.605448e-45 s
RHO_B = ALPHA_INV * RHO_P           # 7.06401e98 kg m^-3 (densidad crítica de rebote)

# Parámetros cosmológicos cerrados TDE (k = 0)
NT0 = 28.509830
DELTA_B = LN_ALPHA_INV - 3.0 * NB   # 3.420244
H0_TDE = MPC_TO_KM / (T_P * (ALPHA_INV ** NT0))  # 68.685985 km/s/Mpc
H0_SI = H0_TDE / MPC_TO_KM          # s^-1
RHO_CRIT_0 = 3.0 * (H0_SI ** 2) / (8.0 * np.pi * G)
OMEGA_R0 = 8.865336e-5
RHO_R0 = OMEGA_R0 * RHO_CRIT_0      # kg m^-3

# Grados de libertad relativistas efectivos (consistentes con Test 9)
G_STAR_REH = 106.75
G_STARS_REH = 106.75
G_STAR_0 = 3.362644
G_STARS_0 = 43.0 / 11.0
FACTOR_G_ALTO = (G_STAR_REH / G_STAR_0) * ((G_STARS_0 / G_STARS_REH) ** (4.0 / 3.0))

def H_eibi_exacta(rho):
    """
    Ecuación (00) exacta de Friedmann en la rama de rebote de Palatini-EiBI
    (acoplamiento determinantal negativo, |epsilon| = 3 * t_s^2) bajo radiación pura (w = 1/3):
        H^2(rho) = (8*pi*G / 3) * rho * (1 - x) * [(1 + x/3)^3 / (1 - x/3)^2]
    donde x = rho / rho_b in.
    """
    x = rho / RHO_B
    if x >= 1.0 or x <= 0.0:
        return 0.0
    factor_eibi = ((1.0 + x / 3.0) ** 3) / ((1.0 - x / 3.0) ** 2)
    H2 = (8.0 * np.pi * G / 3.0) * rho * (1.0 - x) * factor_eibi
    return np.sqrt(H2)

def dH_dt_eibi_exacta(rho):
    """
    Derivada temporal exacta dH/dt = (dH^2 / drho) * (-4 * rho) / 2
    evaluada en cualquier densidad rho in (0, rho_b].
    """
    x = rho / RHO_B
    pref = (8.0 * np.pi * G / 3.0) * RHO_B
    # Derivada analítica respecto a x de f(x) = x*(1-x)*(1+x/3)^3 / (1-x/3)^2
    num = (1.0 + x / 3.0) ** 3
    den = (1.0 - x / 3.0) ** 2
    df_dx = (
        (1.0 - 2.0 * x) * (num / den)
        + x * (1.0 - x) * (
            ((1.0 + x / 3.0) ** 2) / den
            + (2.0 / 3.0) * num / ((1.0 - x / 3.0) ** 3)
        )
    )
    dH2_drho = pref * df_dx / RHO_B
    return -2.0 * rho * dH2_drho

def factor_escala_desde_densidad(rho):
    """
    Normalización única del factor de escala (a_0 = 1 hoy) incluyendo la evolución
    de grados de libertad relativistas g_*(T) y g_{*s}(T) en el régimen radiativo:
        rho_r(a) = rho_{r,0} * a^{-4} * (g_*/g_{*,0}) * (g_{*s,0}/g_{*s})^{4/3}
    """
    return ((RHO_R0 * FACTOR_G_ALTO) / rho) ** 0.25

def ejecutar_test6A():
    print("=" * 100)
    print(" TEST 6A (ACTUALIZADO): REBOTE PALATINI-EiBI (n_b = 0.5) Y EMPALME C^1 EN n_t = 1.0")
    print("=" * 100)

    # 1. Magnitudes en la frontera de Stoney (rebote en x = rho / rho_b = 1)
    H_bounce = H_eibi_exacta(RHO_B)
    dH_dt_bounce = dH_dt_eibi_exacta(RHO_B)
    dH_dt_teorico = 8.0 / (T_S ** 2)
    a_bounce = factor_escala_desde_densidad(RHO_B)
    N_tot = -np.log(a_bounce)

    print(" [1] Condiciones Exactas en el Rebote de Stoney (n_b = 0.5, tilde_rho = 1):")
    print(f"     Masa de Stoney (M_s)           = {M_S:.6e} kg")
    print(f"     Longitud de Stoney (L_s)       = {L_S:.6e} m")
    print(f"     Tiempo de Stoney (t_s)         = {T_S:.6e} s")
    print(f"     Densidad crítica (rho_b)       = {RHO_B:.6e} kg m^-3  (rho_b / rho_P = {RHO_B / RHO_P:.6f})")
    print(f"     Tasa de expansión H(t_b)       = {H_bounce:.6e} s^-1  (Punto de retorno exacto)")
    print(f"     Aceleración dH/dt(t_b)         = {dH_dt_bounce:.6e} s^-2  (Teórico 8/t_s^2 = {dH_dt_teorico:.6e} s^-2)")
    print(f"     Factor de escala a(t_b)        = {a_bounce:.6e}  (N_tot = {N_tot:.4f} e-folds hasta hoy)")
    print("-" * 100)

    # 2. Empalme C^1 en el nodo n_t = 1.0: H_discreta(n_t = 1) = alpha / t_P
    H_empalme_discreta = ALPHA / T_P  # 1.353556e41 s^-1

    # Raíz física en el régimen sub-saturado (x_1 << 1)
    x1 = brentq(lambda x: H_eibi_exacta(x * RHO_B) - H_empalme_discreta, 1e-12, 0.1)
    rho_1 = x1 * RHO_B
    H_empalme_continua = H_eibi_exacta(rho_1)
    a_1 = factor_escala_desde_densidad(rho_1)
    delta_N_empalme = np.log(a_1 / a_bounce)

    # 3. Tiempo transcurrido desde el rebote (t_b) hasta el empalme (t_1):
    # Cambio de variable x = sin^2(theta) para regularizar la raíz integrable (1 - x)^(-1/2) en x = 1
    def integrando_tiempo(theta):
        s = np.sin(theta)
        c = np.cos(theta)
        x = s ** 2
        if x <= x1:
            return 0.0
        # dx / (4 * x * sqrt(1 - x)) = 2 * sin(theta) * cos(theta) dtheta / (4 * sin^2(theta) * cos(theta))
        # = dtheta / (2 * sin(theta))
        factor_eibi = ((1.0 + x / 3.0) ** 3) / ((1.0 - x / 3.0) ** 2)
        pref_H = np.sqrt((8.0 * np.pi * G / 3.0) * RHO_B * x * factor_eibi)
        return 1.0 / (2.0 * s * pref_H)

    theta_1 = np.arcsin(np.sqrt(x1))
    dt_empalme_s, _ = quad(integrando_tiempo, theta_1, np.pi / 2.0, epsabs=1e-15, epsrel=1e-12)
    dt_empalme_tp = dt_empalme_s / T_P

    print(" [2] Empalme C^1 Exacto en el Nodo Discreto n_t = 1.0 (H = alpha / t_P):")
    print(f"     H_discreta(n_t = 1.0)          = {H_empalme_discreta:.6e} s^-1")
    print(f"     H_EiBI(t_1)                    = {H_empalme_continua:.6e} s^-1  (Diferencia = {abs(H_empalme_continua - H_empalme_discreta):.2e})")
    print(f"     Fracción densidad x_1=rho_1/rho_b = {x1:.6e}")
    print(f"     Densidad radiación rho(t_1)    = {rho_1:.6e} kg m^-3")
    print(f"     Factor de escala a(t_1)        = {a_1:.6e}  (a(t_1)/a(t_b) = {a_1 / a_bounce:.4f}, Delta_N = {delta_N_empalme:.4f})")
    print(f"     Tiempo desde rebote (t_1 - t_b)= {dt_empalme_tp:.6f} t_P = {dt_empalme_s:.6e} s")
    print("=" * 100)

if __name__ == "__main__":
    ejecutar_test6A()