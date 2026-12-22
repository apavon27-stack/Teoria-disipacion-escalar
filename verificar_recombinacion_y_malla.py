import os
import json
import numpy as np
import camb
from camb.dark_energy import DarkEnergyPPF

# ==============================================================================
# VERIFICACIÓN DE GEOMETRÍA DE RECOMBINACIÓN (D_M = 1000 * DAstar)
# DESDE LOS ÓPTIMOS EXACTOS GUARDADOS POR TEST 13 V3 (float64)
# ==============================================================================

ALPHA_INV = 137.035999
LN_ALPHA_INV = np.log(ALPHA_INV)
T_P = 5.391247e-44
MPC_TO_KM = 3.085677581491367e19
NT0 = 28.509830
NB = 0.5
DELTA_B = LN_ALPHA_INV - 3.0 * NB
H0_TDE = MPC_TO_KM / (T_P * (ALPHA_INV ** NT0))
OMEGA_L0_TDE = np.log(NT0 + DELTA_B) / LN_ALPHA_INV
T_CMB = 2.72548
N_EFF = 3.044
MNU_EV = 0.06

ARCHIVO_OPTIMOS = "optimos_test13_V3.json"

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

def evaluar_tde_camb(H0_v, ombh2, omch2, As_v, ns_v, tau_v, n_tabla):
    pars_tmp = camb.CAMBparams()
    pars_tmp.set_cosmology(
        H0=H0_v, ombh2=ombh2, omch2=omch2, mnu=MNU_EV, omk=0.0,
        tau=tau_v, TCMB=T_CMB, nnu=N_EFF, num_massive_neutrinos=1
    )
    pars_tmp.DarkEnergy.set_params(w=-1.0)
    bg = camb.get_background(pars_tmp)
    omR0 = bg.get_Omega("photon", 0.0) + bg.get_Omega("neutrino", 0.0)
    omNu0 = bg.get_Omega("nu", 0.0)
    omM0 = 1.0 - OMEGA_L0_TDE - omR0 - omNu0

    a_grid = np.logspace(-6, 0, n_tabla)
    z_grid = (1.0 / a_grid) - 1.0
    H_ref = bg.hubble_parameter(z_grid)
    om_nu_norm = bg.get_Omega("nu", z_grid) * ((H_ref / H0_v) ** 2)
    E_grid = resolver_E_implicito_directo(z_grid, omR0, omM0, om_nu_norm)
    omL_grid = np.log(NT0 - np.log(E_grid) / LN_ALPHA_INV + DELTA_B) / LN_ALPHA_INV
    w_eff_grid = -1.0 - (1.0 / 3.0) * np.gradient(np.log(omL_grid), np.log(a_grid))

    pars = camb.CAMBparams()
    pars.set_cosmology(
        H0=H0_v, ombh2=ombh2, omch2=omch2, mnu=MNU_EV, omk=0.0,
        tau=tau_v, TCMB=T_CMB, nnu=N_EFF, num_massive_neutrinos=1
    )
    de = DarkEnergyPPF()
    de.set_w_a_table(a_grid, w_eff_grid)
    de.cs2 = 1.0
    pars.DarkEnergy = de
    pars.InitPower.set_params(As=As_v, ns=ns_v, pivot_scalar=0.05)
    pars.set_for_lmax(2550, lens_potential_accuracy=1)
    res = camb.get_results(pars)

    z_check = np.geomspace(1e-5, 1100.0, 2000)
    z_check[0] = 0.0
    H_camb_check = res.hubble_parameter(z_check)
    H_ref_check = bg.hubble_parameter(z_check)
    om_nu_check = bg.get_Omega("nu", z_check) * ((H_ref_check / H0_v) ** 2)
    E_directo = resolver_E_implicito_directo(z_check, omR0, omM0, om_nu_check)
    H_tde_directo = H0_v * E_directo
    err_directo = float(np.max(np.abs(H_camb_check - H_tde_directo) / H_tde_directo))
    return res, err_directo

def extraer_metricas(res):
    der = res.get_derived_params()
    r_drag = float(der["rdrag"])
    th100 = float(der["thetastar"])
    z_star = float(der["zstar"])
    rs_star = float(der["rstar"])
    dm_star = 1000.0 * float(der["DAstar"])
    da_star = dm_star / (1.0 + z_star)
    th100_check = 100.0 * rs_star / dm_star
    assert np.isclose(th100, th100_check, rtol=1e-6), f"Discrepancia 100*theta_*: {th100} vs {th100_check}"
    return th100, r_drag, z_star, rs_star, da_star, dm_star

def ejecutar_verificacion():
    if not os.path.exists(ARCHIVO_OPTIMOS):
        raise FileNotFoundError(
            f"No existe '{ARCHIVO_OPTIMOS}'. Ejecuta primero test13_ajuste_conjunto_planck_desi_pantheonV3.py."
        )

    with open(ARCHIVO_OPTIMOS, "r", encoding="utf-8") as f:
        data = json.load(f)

    n_tabla_opt = int(data["n_tabla_opt"])
    modelos = data["modelos"]

    print("=" * 130)
    print(f" 1. REEVALUACIÓN EXACTA DEL ÓPTIMO V3 (float64) — RESOLUCIÓN BASE TDE: {n_tabla_opt} NODOS")
    print("=" * 130)

    for tag in ["TDE", "CTRL", "LCDM"]:
        m = modelos[tag]
        if tag == "TDE":
            res_opt, _ = evaluar_tde_camb(
                m["H0"], m["ombh2"], m["omch2"], m["As"], m["ns"], m["tau"], n_tabla_opt
            )
        else:
            pars = camb.CAMBparams()
            pars.set_cosmology(
                H0=m["H0"], ombh2=m["ombh2"], omch2=m["omch2"], mnu=MNU_EV, omk=0.0,
                tau=m["tau"], TCMB=T_CMB, nnu=N_EFF, num_massive_neutrinos=1
            )
            pars.DarkEnergy.set_params(w=-1.0)
            pars.InitPower.set_params(As=m["As"], ns=m["ns"], pivot_scalar=0.05)
            pars.set_for_lmax(2550, lens_potential_accuracy=1)
            res_opt = camb.get_results(pars)

        th100, r_drag, z_star, rs_star, da_star, dm_star = extraer_metricas(res_opt)
        print(
            f" {m['nombre']:<35} | 100*th_* = {th100:.6f} | "
            f"r_drag = {r_drag:.4f} | z_* = {z_star:.3f} | r_s(z_*) = {rs_star:.4f} | "
            f"D_A(z_*) = {da_star:.4f} Mpc | D_M(z_*) = {dm_star:.2f} Mpc"
        )

    print("\n" + "=" * 130)
    print(" 2. AUDITORÍA DE CONVERGENCIA DE MALLA TDE (MISMO ÓPTIMO float64: 4.000 vs 12.000 NODOS)")
    print("=" * 130)
    m_tde = modelos["TDE"]
    for n_res in (4000, 12000):
        res_n, err_n = evaluar_tde_camb(
            m_tde["H0"], m_tde["ombh2"], m_tde["omch2"], m_tde["As"], m_tde["ns"], m_tde["tau"], n_res
        )
        th100, r_drag, z_star, rs_star, da_star, dm_star = extraer_metricas(res_n)
        print(
            f" Malla {n_res:<5} nodos | err_max H(z) (N=2000) = {err_n:.2e} | 100*th_* = {th100:.6f} | "
            f"r_drag = {r_drag:.4f} | D_M(z_*) = {dm_star:.2f} Mpc"
        )
    print("=" * 130)

if __name__ == "__main__":
    ejecutar_verificacion()