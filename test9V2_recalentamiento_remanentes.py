import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.special import k1e
from numpy.polynomial.laguerre import laggauss as leggauss

# ==============================================================================
# TEST 9 (ACTUALIZADO) — RECALENTAMIENTO, GRADOS DE LIBERTAD g_*(T) Y PRODUCCIÓN
# FREEZE-IN DE REMANENTES DE STONEY (INTEGRAL EXACTA DE GONDOLO-GELMINI CON K_1)
# Autor: Alejandro Pavón (2026) | Licencia MIT
# ==============================================================================

ALPHA_INV = 137.035999
ALPHA = 1.0 / ALPHA_INV
LN_ALPHA_INV = np.log(ALPHA_INV)
T_P = 5.391247e-44                  # s
M_P_KG = 2.176434e-8                # kg
M_P_GEV = 1.220890e19               # GeV
L_P = 1.616255e-35                  # m
MPC_TO_KM = 3.085677581491367e19
KB_EV = 8.617333262e-5              # eV / K

NT0 = 28.509830
NB = 0.5
DELTA_B = LN_ALPHA_INV - 3.0 * NB   # 3.420244
H0_TDE = MPC_TO_KM / (T_P * (ALPHA_INV ** NT0))  # 68.685985 km/s/Mpc
h_tde = H0_TDE / 100.0

T_CMB_K = 2.72548
T0_GEV = T_CMB_K * KB_EV * 1e-9

OMEGA_B_H2 = 0.02220
OMEGA_B0 = OMEGA_B_H2 / (h_tde ** 2)
OMEGA_L0 = np.log(NT0 + DELTA_B) / LN_ALPHA_INV   # 0.703938
OMEGA_R0 = 8.865336e-5
OMEGA_M0 = 1.0 - OMEGA_L0 - OMEGA_R0              # 0.295973
OMEGA_DM0 = OMEGA_M0 - OMEGA_B0                   # 0.248917

# Escala de Stoney (n_b = 0.5)
M_S_KG = M_P_KG * np.sqrt(ALPHA)    # 1.859209e-9 kg
M_S_GEV = M_P_GEV * np.sqrt(ALPHA)  # 1.042940e18 GeV
L_S = L_P * np.sqrt(ALPHA)          # 1.380678e-36 m
T_S = T_P * np.sqrt(ALPHA)          # 4.605448e-45 s

# Grados de libertad relativistas efectivos
G_STAR_REH = 106.75
G_STARS_REH = 106.75
G_STAR_0 = 3.362644
G_STARS_0 = 43.0 / 11.0

# Nodos y pesos de Gauss-Laguerre de 32 puntos para integrar exp(-y) exactamente
LAG_X, LAG_W = leggauss(32)

def factor_escala_recalentamiento(T_reh_GeV):
    return (T0_GEV / T_reh_GeV) * ((G_STARS_0 / G_STARS_REH) ** (1.0 / 3.0))

def fraccion_requerida_dm(T_reh_GeV):
    a_r = factor_escala_recalentamiento(T_reh_GeV)
    return (
        (OMEGA_DM0 / OMEGA_R0)
        * a_r
        * (G_STAR_0 / G_STAR_REH)
        * ((G_STARS_REH / G_STARS_0) ** (4.0 / 3.0))
    )

def seccion_eficaz_gravitacional_2a2(s_GeV2):
    """
    Sección eficaz de aniquilación gravitacional mínima (SM + SM -> S + S)
    mediada por intercambio de gravitón en canal s:
        sigma(s) = (1 / (16 * pi * M_P^4)) * s * (1 - 4 * M_s^2 / s)^(3/2)
    """
    umbral = 4.0 * (M_S_GEV ** 2)
    if s_GeV2 <= umbral:
        return 0.0
    beta_s = np.sqrt(1.0 - umbral / s_GeV2)
    return (s_GeV2 / (16.0 * np.pi * (M_P_GEV ** 4))) * (beta_s ** 3)

def fraccion_producida_freeze_in(T_reh_GeV):
    """
    Integración exacta de Boltzmann (Gondolo-Gelmini) llamando explícitamente a
    seccion_eficaz_gravitacional_2a2(s) con K_1(sqrt(s)/T) mediante cuadratura de
    Gauss-Laguerre (factorizando analíticamente exp(-u_min) sin desbordamiento).
    """
    s_min = 4.0 * (M_S_GEV ** 2)
    x_reh = M_S_GEV / T_reh_GeV

    def tasa_reducida_sin_exp(x):
        # x = M_s / T  =>  u_min = 2 * x; u = u_min + y
        T = M_S_GEV / x
        u_min = 2.0 * x
        suma = 0.0
        for y_i, w_i in zip(LAG_X, LAG_W):
            u = u_min + y_i
            s_val = (u * T) ** 2
            sig = seccion_eficaz_gravitacional_2a2(s_val)
            # Integral sin el factor exp(-u_min)
            term = sig * (u * T) * (s_val - s_min) * k1e(u) * (2.0 * u * (T ** 2))
            suma += w_i * term
        tasa_no_exp = (T / (32.0 * (np.pi ** 4))) * suma
        s_ent = (2.0 * (np.pi ** 2) / 45.0) * G_STARS_REH * (T ** 3)
        H_T = np.sqrt((np.pi ** 2) * G_STAR_REH / 90.0) * (T ** 2) / M_P_GEV
        return tasa_no_exp / (s_ent * H_T * x)

    # Integramos en x = M_s / T desde x_reh hasta x_reh + 30 (donde exp(-2x) cae 26 órdenes de magnitud)
    def integrando_x(x):
        return tasa_reducida_sin_exp(x) * np.exp(-2.0 * (x - x_reh))

    Y_s_sin_exp, _ = quad(integrando_x, x_reh, x_reh + 30.0, epsabs=0.0, epsrel=1e-7)
    Y_s = Y_s_sin_exp * np.exp(-2.0 * x_reh)
    epsilon_prod = (4.0 / 3.0) * (G_STARS_REH / G_STAR_REH) * x_reh * Y_s
    return epsilon_prod, Y_s

def temperatura_hawking_tde(M_kg):
    if M_kg <= M_S_KG:
        return 0.0
    hbar = 1.054571817e-34
    c = 2.99792458e8
    G = 6.67430e-11
    kB = 1.380649e-23
    T_GR = (hbar * (c ** 3)) / (8.0 * np.pi * G * kB * M_kg)
    return T_GR * (1.0 - (M_S_KG / M_kg) ** 2)

def ejecutar_test9():
    print("=" * 98)
    print(" TEST 9 (ACTUALIZADO): RECALENTAMIENTO, g_*(T) Y PRODUCCIÓN FREEZE-IN EXACTA (BESSEL K_1)")
    print("=" * 98)
    print(f"  Masa de Stoney (n_b = 0.5)     : M_s = {M_S_KG:.6e} kg = {M_S_GEV:.6e} GeV")
    print(f"  Densidad DM derivada (k = 0)   : Omega_DM,0 = {OMEGA_DM0:.6f} (Omega_m,0 = {OMEGA_M0:.6f})")
    print("-" * 98)

    T_ref_alto = 3.040e17
    eps_req_alto = fraccion_requerida_dm(T_ref_alto)
    eps_prod_alto, _ = fraccion_producida_freeze_in(T_ref_alto)
    print(" [A] Diagnóstico con T_reh = 3.040e+17 GeV:")
    print(f"     x_reh = M_s / T_reh         = {M_S_GEV / T_ref_alto:.4f}")
    print(f"     epsilon_req (con g_*)       = {eps_req_alto:.4e}")
    print(f"     epsilon_prod (K_1 exacta)   = {eps_prod_alto:.4e}  --> Sobreproducción térmica")
    print("-" * 98)

    def residuo_log(T_val):
        ep, _ = fraccion_producida_freeze_in(T_val)
        er = fraccion_requerida_dm(T_val)
        return np.log10(max(ep, 1e-300)) - np.log10(er)

    T_reh_opt = brentq(residuo_log, 2.0e16, 1.5e17)
    a_reh_opt = factor_escala_recalentamiento(T_reh_opt)
    eps_opt, Y_s_opt = fraccion_producida_freeze_in(T_reh_opt)
    z_eq = (OMEGA_M0 / OMEGA_R0) - 1.0

    print(" [B] Estimación Condicionada a la Tasa Gravitacional 2->2 (epsilon_prod = epsilon_req):")
    print(f"     Temperatura recalentamiento : T_reh = {T_reh_opt:.6e} GeV")
    print(f"     Cociente cinemático umbral  : x_reh = M_s / T_reh = {M_S_GEV / T_reh_opt:.4f}")
    print(f"     Factor de escala en T_reh   : a_reh = {a_reh_opt:.6e}")
    print(f"     Abundancia comóvil (n_s/s)  : Y_s   = {Y_s_opt:.6e}")
    print(f"     Fracción energética inicial : epsilon_prod = epsilon_req = {eps_opt:.6e}")
    print(f"     Igualdad materia-radiación  : z_eq  = {z_eq:.2f}")
    print("-" * 98)

    print(" [C] Estabilidad frente a Evaporación de Hawking (Saturación Palatini-EiBI):")
    for mult in [10.0, 2.0, 1.01, 1.0]:
        M_test = mult * M_S_KG
        T_H = temperatura_hawking_tde(M_test)
        print(f"     M = {mult:5.2f} M_s  -->  T_H^TDE = {T_H:.4e} K")
    print("=" * 98)

if __name__ == "__main__":
    ejecutar_test9()