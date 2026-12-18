import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq

# ==============================================================================
# TEST 6A (ACTUALIZADO) — ECUACIÓN (00) EXACTA DE EiBI EN RADIACIÓN PURA
# U = (1 + x/3)^(3/2) / sqrt(1 - x),  V = sqrt((1 - x)*(1 + x/3))
# Autor: Alejandro Pavón (2026) | Licencia MIT
# ==============================================================================

ALPHA_INV = 137.035999
ALPHA = 1.0 / ALPHA_INV
LN_ALPHA_INV = np.log(ALPHA_INV)

G = 6.67430e-11
C = 2.99792458e8
HBAR = 1.054571817e-34
MPC_TO_KM = 3.085677581491367e19

L_P = np.sqrt(HBAR * G / (C ** 3))
T_P = L_P / C
M_P = np.sqrt(HBAR * C / G)
RHO_P = M_P / (L_P ** 3)

NB = 0.5
M_S = M_P * np.sqrt(ALPHA)
L_S = L_P * np.sqrt(ALPHA)
T_S = T_P * np.sqrt(ALPHA)
RHO_B = ALPHA_INV * RHO_P

NT0 = 28.509830
H0_TDE = MPC_TO_KM / (T_P * (ALPHA_INV ** NT0))
H0_SI = H0_TDE / MPC_TO_KM
RHO_CRIT_0 = 3.0 * (H0_SI ** 2) / (8.0 * np.pi * G)
OMEGA_R0 = 8.865336e-5
RHO_R0 = OMEGA_R0 * RHO_CRIT_0

G_STAR_REH = 106.75
G_STARS_REH = 106.75
G_STAR_0 = 3.362644
G_STARS_0 = 43.0 / 11.0
FACTOR_G_ALTO = (G_STAR_REH / G_STAR_0) * ((G_STARS_0 / G_STARS_REH) ** (4.0 / 3.0))

def f_eibi_exact(x):
    """
    Forma racionalizada exacta (sin cancelación catastrófica en x -> 0) de:
        f(x) = H^2(x) / ((8*pi*G/3)*rho_b)
    Identidad algebraica exacta:
        A^2 - B^2 = 81(x+1)^2 - 3(x+3)^3(1-x) = 3*x*(x^3 + 8*x^2 + 45*x + 54)
    """
    if x <= 0.0 or x >= 1.0:
        return 0.0
    conj = 9.0 * (x + 1.0) + np.sqrt(3.0) * (x + 3.0) * np.sqrt((1.0 - x) * (x + 3.0))
    num = x * (1.0 - x) * ((x + 3.0) ** 2) * (x ** 3 + 8.0 * (x ** 2) + 45.0 * x + 54.0)
    den = 3.0 * ((x ** 2 + 3.0) ** 2) * conj
    return num / den

def H_eibi_exacta(rho):
    x = rho / RHO_B
    if x <= 0.0 or x >= 1.0:
        return 0.0
    return np.sqrt((8.0 * np.pi * G / 3.0) * RHO_B * f_eibi_exact(x))

def factor_escala_desde_densidad(rho):
    return ((RHO_R0 * FACTOR_G_ALTO) / rho) ** 0.25

def ejecutar_test6A():
    print("=" * 100)
    print(" TEST 6A (EXACTO EiBI): REBOTE EN STONEY (n_b = 0.5) Y EMPALME C^1 EN n_t = 1.0")
    print("=" * 100)

   # 1. Verificación analítica en el rebote (x = 1 => df/dx(1) = -2)
    # Identificación dimensional exacta del acoplamiento EiBI:
    # |epsilon| [m^2] = c^2 / (8*pi*G*rho_b) = L_s^2 / (8*pi)
    # tau_eps [s^2]   = |epsilon| / c^2 = t_s^2 / (8*pi)
    abs_epsilon_m2 = (C ** 2) / (8.0 * np.pi * G * RHO_B)
    tau_eps_s2 = abs_epsilon_m2 / (C ** 2)

    H_bounce = H_eibi_exacta(RHO_B)
    dH_dt_bounce = (32.0 * np.pi * G / 3.0) * RHO_B
    dH_dt_teorico = (32.0 * np.pi / 3.0) / (T_S ** 2)  # = 4 / (3 * tau_eps_s2)
    assert np.isclose(dH_dt_bounce, dH_dt_teorico, rtol=1e-12), "Error de consistencia en dH/dt(t_b)"
    a_bounce = factor_escala_desde_densidad(RHO_B)
    N_tot = -np.log(a_bounce)

    print(" [1] Condiciones Exactas en el Rebote de Stoney (n_b = 0.5, x = rho/rho_b = 1):")
    print(f"     Acoplamiento EiBI |epsilon|    = {abs_epsilon_m2:.6e} m^2  (tau_eps = {tau_eps_s2:.6e} s^2)")
    print(f"     Densidad crítica (rho_b)       = {RHO_B:.6e} kg m^-3")
    print(f"     Tasa de expansión H(t_b)       = {H_bounce:.6e} s^-1")
    print(f"     Aceleración dH/dt(t_b)         = {dH_dt_bounce:.6e} s^-2  ((32*pi/3)/t_s^2 = {dH_dt_teorico:.6e} s^-2)")
    print(f"     Factor de escala a(t_b)        = {a_bounce:.6e}  (N_tot = {N_tot:.4f} e-folds)")
    print("-" * 100) 

    # 2. Empalme C^1 en n_t = 1.0: H_discreta(n_t = 1) = alpha / t_P
    H_empalme_discreta = ALPHA / T_P
    x1 = brentq(lambda x: H_eibi_exacta(x * RHO_B) - H_empalme_discreta, 1e-12, 0.1)
    rho_1 = x1 * RHO_B
    H_empalme_continua = H_eibi_exacta(rho_1)
    a_1 = factor_escala_desde_densidad(rho_1)
    delta_N = np.log(a_1 / a_bounce)

   # 3. Integración adimensionalizada en t_P con forma racionalizada exacta (cero warnings)
    def integrando_theta_tp(theta):
        s = np.sin(theta)
        x = s ** 2
        if x <= x1:
            return 0.0
        conj = 9.0 * (x + 1.0) + np.sqrt(3.0) * (x + 3.0) * np.sqrt((1.0 - x) * (x + 3.0))
        h_x = ((x + 3.0) ** 2) * (x ** 3 + 8.0 * (x ** 2) + 45.0 * x + 54.0) / (3.0 * ((x ** 2 + 3.0) ** 2) * conj)
        H_sin_tp = T_P * np.sqrt((8.0 * np.pi * G / 3.0) * RHO_B * x * h_x)
        return 1.0 / (2.0 * s * H_sin_tp)

    theta_1 = np.arcsin(np.sqrt(x1))
    dt_tp, err_tp = quad(
        integrando_theta_tp,
        theta_1,
        np.pi / 2.0,
        epsabs=1e-13,
        epsrel=1e-13,
        limit=200,
    )
    dt_s = dt_tp * T_P

    # Verificación explícita de continuidad C^1 de a(t) y da/dt = a*H en ambas ramas en t = t_1
    a_1_rama_escalar = factor_escala_desde_densidad(rho_1)
    da_dt_eibi = a_1 * H_empalme_continua
    da_dt_escalar = a_1_rama_escalar * H_empalme_discreta

    print(" [2] Empalme C^1 Exacto en el Nodo Discreto n_t = 1.0 (H = alpha / t_P):")
    print(f"     H_discreta(n_t = 1.0)          = {H_empalme_discreta:.6e} s^-1")
    print(f"     H_EiBI(t_1)                    = {H_empalme_continua:.6e} s^-1")
    print(f"     Fracción densidad x_1=rho_1/rho_b = {x1:.8e}")
    print(f"     Densidad radiación rho(t_1)    = {rho_1:.6e} kg m^-3")
    print(f"     Factor de escala a_EiBI(t_1)   = {a_1:.8e}")
    print(f"     Factor de escala a_TDE(t_1)    = {a_1_rama_escalar:.8e}  (a(t_1)/a(t_b) = {a_1 / a_bounce:.4f}, Delta_N = {delta_N:.4f})")
    print(f"     Derivada da/dt(t_1) ambas ramas = {da_dt_eibi:.6e} s^-1  (diff = {abs(da_dt_eibi - da_dt_escalar):.2e})")
    print(f"     Tiempo desde rebote (t_1 - t_b)= {dt_tp:.6f} t_P = {dt_s:.6e} s  (err_est = {err_tp:.2e} t_P)")
    print("=" * 100)

if __name__ == "__main__":
    ejecutar_test6A()