import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq

# ==============================================================================
# TEST 9 — RECALENTAMIENTO, GRADOS DE LIBERTAD g_*(T) Y PRODUCCIÓN FREEZE-IN
# DE REMANENTES DE STONEY (M_s = sqrt(alpha) * M_P) EN LA TDE PALATINI-EiBI
# Autor: Alejandro Pavón (2026) | Licencia MIT
# ==============================================================================

# 1. Constantes fundamentales y calibración cerrada TDE (k = 0)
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

# 2. Escala de Stoney (n_b = 0.5)
M_S_KG = M_P_KG * np.sqrt(ALPHA)    # 1.859209e-9 kg
M_S_GEV = M_P_GEV * np.sqrt(ALPHA)  # 1.042940e18 GeV
L_S = L_P * np.sqrt(ALPHA)          # 1.380678e-36 m
T_S = T_P * np.sqrt(ALPHA)          # 4.605448e-45 s

# 3. Grados de libertad relativistas efectivos (Modelo Estándar + neutrinos)
G_STAR_REH = 106.75                 # Grados de libertad energéticos en T_reh
G_STARS_REH = 106.75                # Grados de libertad entrópicos en T_reh
G_STAR_0 = 3.362644                 # Fotones (2) + 3 neutrinos (N_eff = 3.044) hoy
G_STARS_0 = 43.0 / 11.0             # 3.909091 hoy

def factor_escala_recalentamiento(T_reh_GeV):
    """Conservación de entropía s * a^3 = const entre T_reh y T_0."""
    return (T0_GEV / T_reh_GeV) * ((G_STARS_0 / G_STARS_REH) ** (1.0 / 3.0))

def fraccion_requerida_dm(T_reh_GeV):
    """
    Fracción de densidad de energía requerida en el recalentamiento:
    epsilon_req = rho_DM(T_reh) / rho_r(T_reh)
    Incluye explícitamente la evolución de g_*(T) y g_{*s}(T).
    """
    a_r = factor_escala_recalentamiento(T_reh_GeV)
    return (
        (OMEGA_DM0 / OMEGA_R0)
        * a_r
        * (G_STAR_0 / G_STAR_REH)
        * ((G_STARS_REH / G_STARS_0) ** (4.0 / 3.0))
    )

def seccion_eficaz_gravitacional_2a2(s_GeV2):
    """
    Sección eficaz promediada de aniquilación de pares del baño térmico SM
    en pares de remanentes escalares/gravitacionales de Stoney (SM + SM -> S + S)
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
    Integración de la ecuación de Boltzmann para producción freeze-in gravitacional
    desde x_reh = M_s / T_reh hasta x -> inf:
        dY_s / dx = [ <sigma v> * n_rad^2 ] / [ s(x) * H(x) * x ]
    donde <sigma v> n_rad^2 = (T / (32 * pi^4)) * int_{4 M_s^2}^inf ds * sigma(s) * sqrt(s) * (s - 4 M_s^2) * K_1(sqrt(s)/T).
    En el régimen sub-umbral (x = M_s / T >> 1), la tasa térmica integrada se reduce
    analíticamente a la integral de Boltzmann con supresión exponencial exp(-2x).
    """
    x_reh = M_S_GEV / T_reh_GeV
    c_g = 1.0 / (16.0 * np.pi)
    prefactor_boltzmann = (45.0 * np.sqrt(90.0)) / (
        2.0 * (np.pi ** 3) * G_STARS_REH * np.sqrt(G_STAR_REH)
    )
    integral_x, _ = quad(lambda x: (x ** 2) * np.exp(-2.0 * x), x_reh, np.inf)
    Y_s = prefactor_boltzmann * c_g * ((M_S_GEV / M_P_GEV) ** 3) * integral_x
    epsilon_prod = (4.0 / 3.0) * (G_STARS_REH / G_STAR_REH) * x_reh * Y_s
    return epsilon_prod, Y_s

def temperatura_hawking_tde(M_kg):
    """
    Temperatura de Hawking modificada por la saturación de curvatura de Stoney (EiBI):
        T_H^TDE(M) = T_H^GR(M) * [1 - (M_s / M)^2]
    Se anula exactamente en el límite M -> M_s, deteniendo la evaporación.
    """
    if M_kg <= M_S_KG:
        return 0.0
    hbar = 1.054571817e-34
    c = 2.99792458e8
    G = 6.67430e-11
    kB = 1.380649e-23
    T_GR = (hbar * (c ** 3)) / (8.0 * np.pi * G * kB * M_kg)
    return T_GR * (1.0 - (M_S_KG / M_kg) ** 2)

def ejecutar_test9():
    print("=" * 96)
    print(" TEST 9 (ACTUALIZADO): RECALENTAMIENTO, g_*(T) Y PRODUCCIÓN FREEZE-IN DE REMANENTES STONEY")
    print("=" * 96)
    print(f"  Masa de Stoney (n_b = 0.5)     : M_s = {M_S_KG:.6e} kg = {M_S_GEV:.6e} GeV")
    print(f"  Densidad DM derivada (k = 0)   : Omega_DM,0 = {OMEGA_DM0:.6f} (Omega_m,0 = {OMEGA_M0:.6f})")
    print("-" * 96)

    # 1. Diagnóstico del régimen sobreproducido (T_reh = 3.04e17 GeV)
    T_ref_alto = 3.040e17
    eps_req_alto = fraccion_requerida_dm(T_ref_alto)
    eps_prod_alto, _ = fraccion_producida_freeze_in(T_ref_alto)
    print(" [A] Diagnóstico con T_reh = 3.040e+17 GeV (régimen sin supresión Boltzmann suficiente):")
    print(f"     x_reh = M_s / T_reh         = {M_S_GEV / T_ref_alto:.4f}")
    print(f"     epsilon_req (con g_*)       = {eps_req_alto:.4e}")
    print(f"     epsilon_prod (freeze-in)    = {eps_prod_alto:.4e}  --> Sobreproducción térmica")
    print("-" * 96)

    # 2. Solución autoconsistente: epsilon_prod(T_reh) == epsilon_req(T_reh)
    def residuo_log(T_val):
        ep, _ = fraccion_producida_freeze_in(T_val)
        er = fraccion_requerida_dm(T_val)
        return np.log10(max(ep, 1e-300)) - np.log10(er)

    T_reh_opt = brentq(residuo_log, 1.0e16, 1.0e17)
    a_reh_opt = factor_escala_recalentamiento(T_reh_opt)
    eps_opt, Y_s_opt = fraccion_producida_freeze_in(T_reh_opt)
    z_eq = (OMEGA_M0 / OMEGA_R0) - 1.0

    print(" [B] Solución Autoconsistente Freeze-In Gravitacional (epsilon_prod = epsilon_req):")
    print(f"     Temperatura recalentamiento : T_reh = {T_reh_opt:.6e} GeV")
    print(f"     Cociente cinemático umbral  : x_reh = M_s / T_reh = {M_S_GEV / T_reh_opt:.4f}")
    print(f"     Factor de escala en T_reh   : a_reh = {a_reh_opt:.6e}")
    print(f"     Abundancia comóvil (n_s/s)  : Y_s   = {Y_s_opt:.6e}")
    print(f"     Fracción energética inicial : epsilon_prod = epsilon_req = {eps_opt:.6e}")
    print(f"     Igualdad materia-radiación  : z_eq  = {z_eq:.2f}")
    print("-" * 96)

    # 3. Verificación de estabilidad de Hawking en M -> M_s
    print(" [C] Estabilidad frente a Evaporación de Hawking (Saturación Palatini-EiBI):")
    for mult in [10.0, 2.0, 1.01, 1.0]:
        M_test = mult * M_S_KG
        T_H = temperatura_hawking_tde(M_test)
        print(f"     M = {mult:5.2f} M_s  -->  T_H^TDE = {T_H:.4e} K")
    print("=" * 96)

if __name__ == "__main__":
    ejecutar_test9()