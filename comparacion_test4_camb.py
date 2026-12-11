import numpy as np
import camb
from scipy.integrate import quad
import test4_arrastre_barionico_recfast as t4

# 1. Configurar CAMB/RECFAST con los mismos parámetros exactos (Calibración 1a)
pars = camb.CAMBparams()
pars.set_cosmology(
    H0=t4.H0,
    ombh2=t4.OMEGA_B_H2,
    omch2=(t4.OMEGA_M - t4.OMEGA_B) * (t4.h ** 2),
    mnu=0.0,
    omk=0.0,
    tau=0.0544,
    TCMB=t4.T_CMB,
    nnu=t4.N_EFF,
    YHe=t4.Y_P
)
pars.Recomb.RECFAST_fudge = 1.14
res_camb = camb.get_results(pars)
der_camb = res_camb.get_derived_params()

zd_camb = der_camb["zdrag"]
rd_camb = der_camb["rdrag"]

# 2. Extraer x_e(z) de CAMB y de Test 4 (EDO hidrógeno puro)
z_t4, xe_t4 = t4.resolver_recombinacion_recfast("TDE")
z_check = np.array([1800.0, 1500.0, 1300.0, 1100.0, 1060.78, 1059.94, 800.0, 500.0, 100.0])
xe_camb_vals = res_camb.get_background_redshift_evolution(z_check, vars=["x_e"], format="dict")["x_e"]
xe_t4_vals = np.interp(z_check, z_t4, xe_t4)

# 3. Calcular r_d en Test 4 y evaluar la cola z > 10^7
rd_t4_1e7 = t4.calcular_rd(1060.784757, "TDE")
rd_cola_1e7, _ = quad(
    lambda z: (t4.C_KM_S / np.sqrt(3.0 * (1.0 + t4.R0 / (1.0 + z)))) / (t4.H0 * t4.E_TDE(z)),
    1e7, np.inf, epsabs=1e-12, epsrel=1e-12
)
rd_t4_inf = rd_t4_1e7 + rd_cola_1e7

print("=" * 88)
print(" COMPARACIÓN DIRECTA TEST 4 (EDO H-PURO) vs. CAMB/RECFAST (CALIBRACIÓN 1a)")
print("=" * 88)
print(f" {'z':>8} | {'x_e (CAMB/RECFAST)':>20} | {'x_e (Test 4 EDO H)':>20} | {'Delta x_e':>14}")
print("-" * 88)
for z, xc, xt in zip(z_check, xe_camb_vals, xe_t4_vals):
    print(f" {z:8.2f} | {xc:20.8f} | {xt:20.8f} | {xt - xc:+14.6e}")
print("-" * 88)
print(f" z_drag : CAMB/RECFAST = {zd_camb:.6f} | Test 4 (sin reio) = 1060.784757 (Delta z_d = {1060.784757 - zd_camb:+.6f})")
print(f" r_drag : Test 4 (corte z=10^7)  = {rd_t4_1e7:.6f} Mpc")
print(f"          Cola temprana z > 10^7  = +{rd_cola_1e7:.6f} Mpc")
print(f"          Test 4 (límite z -> inf)= {rd_t4_inf:.6f} Mpc")
print(f"          CAMB/RECFAST oficial    = {rd_camb:.6f} Mpc (Diferencia residual He/fondo = {rd_camb - rd_t4_inf:+.6f} Mpc)")
print("=" * 88)