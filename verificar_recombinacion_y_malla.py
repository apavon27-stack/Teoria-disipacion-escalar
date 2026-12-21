import os
import numpy as np
import camb
from camb.dark_energy import DarkEnergyPPF

# ==============================================================================
# VERIFICACIÓN RÁPIDA (3 SEGUNDOS): DISTANCIAS DE RECOMBINACIÓN (1000 * DAstar)
# Y CONVERGENCIA DIRECTA DE LA ECUACIÓN IMPLÍCITA H(z) (TABLA 4000 vs 12000)
# ==============================================================================

ALPHA_INV = 137.035999
LN_ALPHA_INV = np.log(ALPHA_INV)
T_P = 5.391247e-44
MPC_TO_KM = 3.085677581491367e19
NT0 = 28.509830
NB = 0.5
DELTA_B = LN_ALPHA_INV - 3.0 * NB
H0_TDE = MPC_TO_KM / (T_P * (ALPHA_INV ** NT0))
h_tde = H0_TDE / 100.0
OMEGA_L0_TDE = np.log(NT0 + DELTA_B) / LN_ALPHA_INV
T_CMB = 2.72548
N_EFF = 3.044
MNU_EV = 0.06

def resolver_E_implicito_directo(z_arr, omR0, omM0, om_nu_norm_arr):
    E_out = np.zeros_like(z_arr)
    for i, z in enumerate(z_arr):
        if z == 0.0:
            E_out[i] = 1.0
            continue
        base = omR0 * ((1.0 + z) ** 4) + omM0 * ((1.0 + z) ** 3) + om_nu_norm_arr[i]
        E = np.sqrt(base + OMEGA_L0_TDE)
        for _ in range(35):
            nt_z = NT0 - np.log(E) / LN_ALPHA_INV
            omL_z = np.log(nt_z + DELTA_B) / LN_ALPHA_INV
            E = np.sqrt(base + omL_z)
        E_out[i] = E
    return E_out

def probar_tabla_tde(ombh2, omch2, n_tabla):
    pars_tmp = camb.CAMBparams()
    pars_tmp.set_cosmology(
        H0=H0_TDE, ombh2=ombh2, omch2=omch2, mnu=MNU_EV, omk=0.0,
        tau=0.060916, TCMB=T_CMB, nnu=N_EFF, num_massive_neutrinos=1
    )
    pars_tmp.DarkEnergy.set_params(w=-1.0)
    bg = camb.get_background(pars_tmp)
    omR0 = bg.get_Omega("photon", 0.0) + bg.get_Omega("neutrino", 0.0)
    omNu0 = bg.get_Omega("nu", 0.0)
    omM0 = 1.0 - OMEGA_L0_TDE - omR0 - omNu0

    a_grid = np.logspace(-6, 0, n_tabla)
    z_grid = (1.0 / a_grid) - 1.0
    H_ref = bg.hubble_parameter(z_grid)
    om_nu_norm = bg.get_Omega("nu", z_grid) * ((H_ref / H0_TDE) ** 2)
    E_grid = resolver_E_implicito_directo(z_grid, omR0, omM0, om_nu_norm)
    omL_grid = np.log(NT0 - np.log(E_grid) / LN_ALPHA_INV + DELTA_B) / LN_ALPHA_INV
    w_eff_grid = -1.0 - (1.0 / 3.0) * np.gradient(np.log(omL_grid), np.log(a_grid))

    pars = camb.CAMBparams()
    pars.set_cosmology(
        H0=H0_TDE, ombh2=ombh2, omch2=omch2, mnu=MNU_EV, omk=0.0,
        tau=0.060916, TCMB=T_CMB, nnu=N_EFF, num_massive_neutrinos=1
    )
    de = DarkEnergyPPF()
    de.set_w_a_table(a_grid, w_eff_grid)
    de.cs2 = 1.0
    pars.DarkEnergy = de
    pars.InitPower.set_params(As=2.1119e-9, ns=0.973119, pivot_scalar=0.05)
    pars.set_for_lmax(2550, lens_potential_accuracy=1)
    res = camb.get_results(pars)

    # Evaluación DIRECTA de la ecuación implícita en los 2000 nodos de contraste (sin interpolar E)
    z_check = np.geomspace(1e-5, 1100.0, 2000)
    z_check[0] = 0.0
    H_camb_check = res.hubble_parameter(z_check)
    H_ref_check = bg.hubble_parameter(z_check)
    om_nu_check = bg.get_Omega("nu", z_check) * ((H_ref_check / H0_TDE) ** 2)
    E_directo = resolver_E_implicito_directo(z_check, omR0, omM0, om_nu_check)
    H_tde_directo = H0_TDE * E_directo
    err_directo = float(np.max(np.abs(H_camb_check - H_tde_directo) / H_tde_directo))
    return res, err_directo

def ejecutar_verificacion():
    modelos = [
        ("TDE Palatini-Stoney (k_geom=0)", "TDE", H0_TDE, 0.022458, 0.116536, 2.1119e-9, 0.973119, 0.060916),
        ("Control LCDM w=-1 (dens. delta_b)", "CTRL", H0_TDE, 0.022468, 0.116526, 2.1161e-9, 0.972873, 0.061918),
        ("Lambda-CDM Global (7 param. libres)", "LCDM", 68.314513, 0.022537, 0.117868, 2.1135e-9, 0.970023, 0.059083),
    ]

    print("=" * 126)
    print(" VERIFICACIÓN GEOMETRÍA DE RECOMBINACIÓN (D_M = 1000 * DAstar) Y MALLA DIRECTA H(z) (z <= 1100)")
    print("=" * 126)
    for nombre, tag, H0_v, ombh2_v, omch2_v, As_v, ns_v, tau_v in modelos:
        if tag == "TDE":
            res_4k, err_4k = probar_tabla_tde(ombh2_v, omch2_v, 4000)
            res, err_12k = probar_tabla_tde(ombh2_v, omch2_v, 12000)
        else:
            pars = camb.CAMBparams()
            pars.set_cosmology(
                H0=H0_v, ombh2=ombh2_v, omch2=omch2_v, mnu=MNU_EV, omk=0.0,
                tau=tau_v, TCMB=T_CMB, nnu=N_EFF, num_massive_neutrinos=1
            )
            pars.DarkEnergy.set_params(w=-1.0)
            pars.InitPower.set_params(As=As_v, ns=ns_v, pivot_scalar=0.05)
            pars.set_for_lmax(2550, lens_potential_accuracy=1)
            res = camb.get_results(pars)

        der = res.get_derived_params()
        r_drag = float(der["rdrag"])
        th100 = float(der["thetastar"])
        z_star = float(der["zstar"])
        rs_star = float(der["rstar"])
        dm_star = 1000.0 * float(der["DAstar"])   # DAstar en CAMB está en Gpc -> Mpc
        da_star = dm_star / (1.0 + z_star)        # Distancia angular física D_A(z_*) [Mpc]
        th100_check = 100.0 * rs_star / dm_star
        assert np.isclose(th100, th100_check, rtol=1e-6), f"Discrepancia 100*theta_*: {th100} vs {th100_check}"

        print(
            f" {nombre:<34} | 100*th_* = {th100:.6f} (100*rs/DM={th100_check:.6f}) | "
            f"r_drag = {r_drag:.4f} | z_* = {z_star:.3f} | r_s(z_*) = {rs_star:.4f} | "
            f"D_A(z_*) = {da_star:.4f} Mpc | D_M(z_*) = {dm_star:.2f} Mpc"
        )
        if tag == "TDE":
            print(f"    -> Evaluación DIRECTA ecuación implícita H(z) en N=2000 nodos (z <= 1100): tabla 4.000 err = {err_4k:.2e} | tabla 12.000 err = {err_12k:.2e}")
    print("=" * 126)

if __name__ == "__main__":
    ejecutar_verificacion()