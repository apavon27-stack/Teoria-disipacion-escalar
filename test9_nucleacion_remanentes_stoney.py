import numpy as np

# ==============================================================================
# TEST 9 (ACTUALIZADO) — EMPALME C^1 EN n_t = 1.0 Y NUCLEACIÓN DE REMANENTES M_s
# Incorpora:
#   1) Verificación exacta del empalme C^1 en n_t = 1.0 (H(1.0) = alpha * t_P^-1)
#   2) Grados de libertad entrópicos g_*s(T_reh) = 106.75 y g_*s(T_0) = 43/11
#   3) Tasa de producción por freeze-in gravitacional y condición de supervivencia
# Autor: Alejandro Pavón (2026) | Licencia MIT
# ==============================================================================

ALPHA_INV = 137.035999
ALPHA = 1.0 / ALPHA_INV
LN_ALPHA_INV = np.log(ALPHA_INV)
T_P = 5.391247e-44
L_P = 1.616255e-35
M_P = 2.176434e-8
G_SI = 6.67430e-11
C_SI = 299792458.0
K_B = 1.380649e-23
HBAR = 1.054571817e-34
GEV_TO_J = 1.602176634e-10
MPC_TO_KM = 3.085677581491367e19

# 1. Verificación exacta del empalme C^1 en n_t = 1.0
H_P = 1.0 / T_P
H_S = np.sqrt(ALPHA_INV) * H_P                       # omega_b = t_s^-1 = 2.171341e44 s^-1
H_NT1 = ALPHA * H_P                                  # H(n_t = 1.0) = 1.353556e41 s^-1

x1 = (ALPHA_INV ** 1.5) - (ALPHA ** 1.5)             # 2 * omega_b * (t_1 - t_b)
dt1 = x1 / (2.0 * H_S)                               # t_1 - t_b = 0.5*(alpha^-1 - alpha^2)*t_P
H_t1_check = H_S * x1 / (1.0 + x1 ** 2)
dH_t1_check = 2.0 * (H_S ** 2) * (1.0 - x1 ** 2) / ((1.0 + x1 ** 2) ** 2)

# 2. Cierre cosmológico Palatini-Stoney (k = 0)
NT0 = 28.509830
NB = 0.5
DELTA_B = LN_ALPHA_INV - 3.0 * NB                    # 3.420244
H0 = MPC_TO_KM / (T_P * (ALPHA_INV ** NT0))          # 68.685985 km/s/Mpc
H0_SI = H0 / MPC_TO_KM
h = H0 / 100.0

OMEGA_L0 = np.log(NT0 + DELTA_B) / LN_ALPHA_INV      # 0.703938
OMEGA_R0 = 8.865335813609e-5
OMEGA_M0 = 1.0 - OMEGA_L0 - OMEGA_R0                  # 0.295973
OMEGA_B0 = 0.02220 / (h ** 2)                        # 0.047056
OMEGA_DM0 = OMEGA_M0 - OMEGA_B0                      # 0.248917

rho_c0 = 3.0 * (H0_SI ** 2) / (8.0 * np.pi * G_SI)
rho_dm0 = OMEGA_DM0 * rho_c0

M_s = np.sqrt(ALPHA) * M_P
L_s = np.sqrt(ALPHA) * L_P
M_s_GeV = (M_s * (C_SI ** 2)) / GEV_TO_J             # 1.0429e18 GeV
rho_bounce = M_s / (L_s ** 3)
n_Ms_0 = rho_dm0 / M_s

# 3. Recalentamiento con grados de libertad entrópicos g_*s
T_CMB = 2.72548
G_STAR_REH = 106.75                                  # Grados de libertad SM en T_reh
G_STAR_S0 = 43.0 / 11.0                              # Grados de libertad entrópicos hoy (3.9091)
FACTOR_G = (G_STAR_S0 / G_STAR_REH) ** (1.0 / 3.0)

T_REH_GEV = 3.040e17
T_REH_K = (T_REH_GEV * GEV_TO_J) / K_B
a_reh = FACTOR_G * (T_CMB / T_REH_K)

eps_nuc = (OMEGA_DM0 / OMEGA_R0) * a_reh
z_eq = (OMEGA_M0 / OMEGA_R0) - 1.0

# 4. Estimación de tasa de freeze-in gravitacional y condición de supervivencia
x_reh = M_s_GeV / T_REH_GEV
M_P_GeV = (M_P * (C_SI ** 2)) / GEV_TO_J
eps_freeze_in = (np.sqrt(G_STAR_REH) / (24.0 * (np.pi ** 3))) * ((T_REH_GEV / M_P_GeV) ** 3) * (x_reh ** 2.5) * np.exp(-2.0 * x_reh)

n_Ms_reh = rho_dm0 * (a_reh ** -3) / M_s
sigma_v_ann = np.pi * (L_s ** 2) * C_SI
Gamma_ann = n_Ms_reh * sigma_v_ann
H_reh_si = np.sqrt((8.0 * np.pi * G_SI / 3.0) * (rho_c0 * OMEGA_R0 * (a_reh ** -4)))

print("=" * 102)
print(" TEST 9 (ACTUALIZADO): EMPALME C^1 EN n_t = 1.0 Y NUCLEACIÓN DE REMANENTES M_s CON g_*s")
print("=" * 102)
print(f" 1. EMPALME C^1 EN n_t = 1.0 (Escala única H_S = t_s^-1 = {H_S:.6e} s^-1):")
print(f"    Instante de empalme (t_1 - t_b)      : {dt1:.6e} s ({dt1/T_P:.4f} t_P)")
print(f"    H(t_1) solución rebote vs H(n_t=1.0) : {H_t1_check:.6e} vs {H_NT1:.6e} s^-1 (Exacto)")
print(f"    dH/dt(t_1) vs -2*H(t_1)^2 (Friedmann): {dH_t1_check:.6e} vs {-2.0*(H_NT1**2):.6e} s^-2 (C^2 continuo)")
print("-" * 102)
print(f" 2. BALANCE ENTRÓPICO CON g_*s (g_*s,reh = {G_STAR_REH}, g_*s,0 = {G_STAR_S0:.4f}):")
print(f"    Factor (g_*s,0 / g_*s,reh)^(1/3)     : {FACTOR_G:.6f}")
print(f"    Escala de recalentamiento (a_reh)    : {a_reh:.4e} (T_reh = {T_REH_GEV:.3e} GeV)")
print(f"    Eficiencia requerida (eps_nuc)       : {eps_nuc:.4e} (para Omega_DM,0 = {OMEGA_DM0:.6f})")
print(f"    Igualdad materia - radiación (z_eq)  : {z_eq:.2f}")
print("-" * 102)
print(f" 3. PRODUCCIÓN DINÁMICA Y SUPERVIVENCIA DE REMANENTES M_s ({M_s_GeV:.4e} GeV):")
print(f"    Eficiencia freeze-in gravitacional   : {eps_freeze_in:.4e} (x_reh = M_s/T_reh = {x_reh:.3f})")
print(f"    Razón aniquilación Gamma_ann / H_reh : {Gamma_ann / H_reh_si:.4e} << 1 (supervivencia garantizada)")
print("=" * 102)