# Autor: [Tu Nombre Completo] (apavon27-stack)
# Teoría de Disipación Escalar (TDE) - Copyright (c) 2026 - Licencia MIT
import urllib.request
import os
import numpy as np
import camb

# ==============================================================================
# TEST 2: CONTRASTE BAO DESI DR2 CON CAMB - TEORÍA DE DISIPACIÓN ESCALAR (TDE)
# Ejecución única y reproducible: parámetros fijos, r_d, vector y chi^2 activos
# ==============================================================================

# 1. Conjunto único cerrado de parámetros de la TDE
alpha_inv = 137.035999
tP = 5.391247e-44
MPC_TO_KM = 3.085677581491367e19
nt0 = 28.509830

H0 = MPC_TO_KM / (tP * (alpha_inv ** nt0))        # 68.685985 km/s/Mpc
h = H0 / 100.0
Omega_L = np.log(nt0) / np.log(alpha_inv)        # 0.680911
ombh2 = 0.02220                                  # Prior BBN pura (deuterio)
T_cmb = 2.72548                                  # Temperatura CMB observada [K]
Neff = 3.044                                     # 3.044 neutrinos relativistas

Omega_gamma = (2.469e-5) / (h ** 2)
Omega_r = Omega_gamma * (1.0 + 0.2271073 * Neff) # 8.851e-5
Omega_m = 1.0 - Omega_L - Omega_r                # 0.319000
omch2 = Omega_m * (h ** 2) - ombh2               # Densidad física CDM

# 2. Configuración y ejecución de CAMB (recombinación estándar + neutrinos relativistas)
pars = camb.CAMBparams()
pars.set_cosmology(
    H0=H0,
    ombh2=ombh2,
    omch2=omch2,
    mnu=0.0,
    omk=0.0,
    TCMB=T_cmb,
    nnu=Neff,
    num_massive_neutrinos=0
)
pars.Recomb.recombination_model = 'RECFAST'
results = camb.get_background(pars)
r_d = results.get_derived_params()['rdrag']      # 145.16 Mpc

# 3. Construcción del vector teórico de 13 componentes en el orden exacto de DESI DR2
c_kms = 299792.458
z_bgs = 0.295
DM_bgs = results.comoving_radial_distance(z_bgs)
DH_bgs = c_kms / results.hubble_parameter(z_bgs)
DV_bgs = (z_bgs * (DM_bgs ** 2) * DH_bgs) ** (1.0 / 3.0)

v_TDE = [DV_bgs / r_d]
for z in [0.510, 0.706, 0.934, 1.321, 1.484]:
    DM_z = results.comoving_radial_distance(z)
    DH_z = c_kms / results.hubble_parameter(z)
    v_TDE.extend([DM_z / r_d, DH_z / r_d])

# Lyman-alpha (z = 2.330): orden oficial DESI DR2 (1.o D_H/r_d, 2.o D_M/r_d)
z_lya = 2.330
DH_lya = c_kms / results.hubble_parameter(z_lya)
DM_lya = results.comoving_radial_distance(z_lya)
v_TDE.extend([DH_lya / r_d, DM_lya / r_d])
v_TDE = np.array(v_TDE)

# 4. Descarga automática (si no existen localmente) y carga activa de datos DESI DR2
base_url = "https://raw.githubusercontent.com/CobayaSampler/bao_data/master/desi_bao_dr2/"

mean_file = "desi_gaussian_bao_ALL_GCcomb_mean.txt"
cov_file = "desi_gaussian_bao_ALL_GCcomb_cov.txt"

for fname in (mean_file, cov_file):
    if not os.path.exists(fname):
        urllib.request.urlretrieve(base_url + fname, fname)

v_obs = np.loadtxt(mean_file, usecols=1)
C_cov = np.loadtxt(cov_file)

# 5. Evaluación activa del chi^2 con matriz de covarianza completa
diff = v_obs - v_TDE
chi2_TDE = float(diff @ np.linalg.solve(C_cov, diff))

print("=== RESULTADOS EJECUCIÓN ÚNICA TDE - DESI DR2 (CAMB) ===")
print(f"H0 = {H0:.3f} km/s/Mpc | Omega_L = {Omega_L:.5f} | Omega_m = {Omega_m:.5f} | Omega_r = {Omega_r:.3e}")
print(f"Horizonte sonoro r_d = {r_d:.2f} Mpc")
print("Vector v_TDE (13 obs):", np.round(v_TDE, 4).tolist())
print(f"chi^2_BAO (13 observables DESI DR2) = {chi2_TDE:.2f}")
