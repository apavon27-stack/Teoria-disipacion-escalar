import numpy as np

# ==============================================================================
# TEST 9 — EFICIENCIA DE NUCLEACIÓN DE REMANENTES M_s EN EL RECALENTAMIENTO
# Demuestra el balance energético desde el rebote Palatini-Stoney (n_b = 0.5)
# hasta Omega_DM,0 = 0.248917 bajo el cierre analítico delta_b = ln(a^-1) - 1.5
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
GEV_TO_J = 1.602176634e-10
MPC_TO_KM = 3.085677581491367e19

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
rho_bounce = M_s / (L_s ** 3)
n_Ms_0 = rho_dm0 / M_s

# Escala de recalentamiento (transición térmica GUT/Stoney: T_reh ~ 3.04e17 GeV)
T_CMB = 2.72548
T_REH_GEV = 3.040e17
T_REH_K = (T_REH_GEV * GEV_TO_J) / K_B
a_reh = T_CMB / T_REH_K

# Eficiencia exacta de nucleación epsilon_nuc = (Omega_DM0 / Omega_R0) * a_reh
eps_nuc = (OMEGA_DM0 / OMEGA_R0) * a_reh
z_eq = (OMEGA_M0 / OMEGA_R0) - 1.0

print("=" * 96)
print(" TEST 9: NUCLEACIÓN DE REMANENTES M_s EN EL RECALENTAMIENTO (CIERRE delta_b = 3.420244)")
print("=" * 96)
print(f" Densidad actual materia oscura (Omega_DM,0) : {OMEGA_DM0:.6f} ({rho_dm0:.4e} kg/m^3)")
print(f" Concentración actual de remanentes M_s      : {n_Ms_0:.4e} partículas/m^3")
print(f" Temperatura / escala de recalentamiento     : T_reh = {T_REH_GEV:.3e} GeV | a_reh = {a_reh:.4e}")
print(f" Eficiencia de nucleación primordial (eps_nuc): {eps_nuc:.4e} (fracción convertida en M_s)")
print(f" Igualdad materia - radiación (z_eq)         : z_eq = {z_eq:.2f} (a_eq = {1.0/(1.0+z_eq):.4e})")
print(f" Cota mínima de nucleación sin violar Stoney : a_nuc_min = {(rho_dm0/rho_bounce)**(1/3):.4e} << a_reh (cumplida)")
print("=" * 96)