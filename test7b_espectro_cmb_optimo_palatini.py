import numpy as np
import camb
from camb.dark_energy import DarkEnergyPPF

# ==============================================================================
# TEST 7B — ESPECTRO COMPLETO CMB (TT, TE, EE, phi-phi) EN EL PUNTO ÓPTIMO
# Evalúa la mejora en Delta chi^2_3x3 frente a Planck 2018 al incorporar el
# desplazamiento de curvatura delta_b = 3.418495 con n_t0 = 28.509894
# Autor: Alejandro Pavón (2026) | Licencia MIT
# ==============================================================================

ALPHA_INV = 137.035999
LN_ALPHA_INV = np.log(ALPHA_INV)
T_P = 5.391247e-44
MPC_TO_KM = 3.085677581491367e19

T_CMB = 2.72548
N_EFF = 3.044
OMEGA_B_H2 = 0.02220
A_S = 2.100e-9
N_S = 0.9649
K_PIVOT = 0.05
TAU_REIO = 0.0544

def ruido_planck_2018(ell):
    arcmin_to_rad = np.pi / (180.0 * 60.0)
    sigma_b = (7.0 * arcmin_to_rad) / np.sqrt(8.0 * np.log(2.0))
    w_T_inv = (33.0 * arcmin_to_rad) ** 2
    w_P_inv = (70.0 * arcmin_to_rad) ** 2
    beam_inv = np.exp(ell * (ell + 1.0) * (sigma_b ** 2))
    pref = ell * (ell + 1.0) / (2.0 * np.pi)
    return pref * w_T_inv * beam_inv, pref * w_P_inv * beam_inv

def correr_tde_cmb(nt0, delta_b, lmax=2500):
    H0 = MPC_TO_KM / (T_P * (ALPHA_INV ** nt0))
    h = H0 / 100.0
    omega_L0 = np.log(nt0 + delta_b) / LN_ALPHA_INV
    omega_b = OMEGA_B_H2 / (h ** 2)

    pars = camb.CAMBparams()
    pars.set_cosmology(H0=H0, ombh2=OMEGA_B_H2, omch2=0.12, mnu=0.0, omk=0.0, tau=TAU_REIO, TCMB=T_CMB, nnu=N_EFF)
    bg = camb.get_background(pars)
    omega_r = bg.get_Omega("photon", 0.0) + bg.get_Omega("neutrino", 0.0)
    omega_m = 1.0 - omega_L0 - omega_r
    omch2 = (omega_m - omega_b) * (h ** 2)

    def E_tde(z):
        if z == 0.0:
            return 1.0
        E = np.sqrt(omega_r * (1.0 + z)**4 + omega_m * (1.0 + z)**3 + omega_L0)
        for _ in range(30):
            nt_z = nt0 - np.log(E) / LN_ALPHA_INV
            omL_z = np.log(max(nt_z + delta_b, 1.0001)) / LN_ALPHA_INV
            E = np.sqrt(omega_r * (1.0 + z)**4 + omega_m * (1.0 + z)**3 + omL_z)
        return E

    a_grid = np.logspace(-6, 0, 4000)
    z_grid = (1.0 / a_grid) - 1.0
    omL_arr = np.array([np.log(max(nt0 - np.log(E_tde(z)) / LN_ALPHA_INV + delta_b, 1.0001)) / LN_ALPHA_INV for z in z_grid])
    w_eff_arr = -1.0 - (1.0 / 3.0) * np.gradient(np.log(omL_arr), np.log(a_grid))

    pars.set_cosmology(H0=H0, ombh2=OMEGA_B_H2, omch2=omch2, mnu=0.0, omk=0.0, tau=TAU_REIO, TCMB=T_CMB, nnu=N_EFF)
    pars.InitPower.set_params(As=A_S, ns=N_S, pivot_scalar=K_PIVOT)
    de = DarkEnergyPPF()
    de.set_w_a_table(a_grid, w_eff_arr)
    de.cs2 = 1.0
    pars.DarkEnergy = de
    pars.set_for_lmax(lmax, lens_potential_accuracy=1)

    res = camb.get_results(pars)
    der = res.get_derived_params()
    cls = res.get_cmb_power_spectra(pars, CMB_unit="muK")["total"]
    lens = res.get_lens_potential_cls(lmax=lmax, CMB_unit="muK")
    return der, cls, lens

def ejecutar_test7b():
    # 1. Referencia oficial Planck 2018 (mnu = 0.06 eV)
    pars_ref = camb.CAMBparams()
    pars_ref.set_cosmology(H0=67.36, ombh2=0.02237, omch2=0.1200, mnu=0.06, omk=0.0, tau=TAU_REIO, TCMB=2.7255, nnu=N_EFF)
    pars_ref.InitPower.set_params(As=A_S, ns=N_S, pivot_scalar=K_PIVOT)
    pars_ref.set_for_lmax(2500, lens_potential_accuracy=1)
    res_ref = camb.get_results(pars_ref)
    der_ref = res_ref.get_derived_params()
    cls_ref = res_ref.get_cmb_power_spectra(pars_ref, CMB_unit="muK")["total"]
    lens_ref = res_ref.get_lens_potential_cls(lmax=2500, CMB_unit="muK")

    # 2. TDE Calibración 1a (delta_b = 0) y TDE Extendido Óptimo (delta_b = 3.418495)
    der_1a, cls_1a, lens_1a = correr_tde_cmb(28.509830, 0.0)
    der_opt, cls_opt, lens_opt = correr_tde_cmb(28.509894, 3.418495)

    # 3. Evaluación de Delta chi^2_TT y Delta chi^2_3x3 (l = 2..2500, f_sky = 0.65)
    ell = np.arange(2, 2501)
    dof_l = (2.0 * ell + 1.0) * 0.65
    N_TT, N_EE = ruido_planck_2018(ell)

    def calc_chi2(cls_mod, lens_mod):
        c2_tt, c2_3x3 = 0.0, 0.0
        for i, l in enumerate(range(2, 2501)):
            T_r, E_r, TE_r = cls_ref[l, 0], cls_ref[l, 1], cls_ref[l, 3]
            dT = cls_mod[l, 0] - T_r
            dE = cls_mod[l, 1] - E_r
            dTE = cls_mod[l, 3] - TE_r

            T_tot = T_r + N_TT[i]
            E_tot = E_r + N_EE[i]
            var_tt = (2.0 / dof_l[i]) * (T_tot ** 2)
            c2_tt += (dT ** 2) / var_tt

            cov_l = (1.0 / dof_l[i]) * np.array([
                [2.0 * T_tot**2,    2.0 * T_tot * TE_r,     2.0 * TE_r**2],
                [2.0 * T_tot * TE_r, T_tot * E_tot + TE_r**2, 2.0 * E_tot * TE_r],
                [2.0 * TE_r**2,     2.0 * E_tot * TE_r,     2.0 * E_tot**2]
            ])
            vec = np.array([dT, dTE, dE])
            c2_3x3 += float(vec @ np.linalg.solve(cov_l, vec))

        mask_pp = (ell >= 8) & (ell <= 2048)
        rel_pp = float(np.mean((lens_mod[8:2049, 0] - lens_ref[8:2049, 0]) / lens_ref[8:2049, 0]))
        return c2_tt, c2_3x3, rel_pp

    tt_1a, c3x3_1a, pp_1a = calc_chi2(cls_1a, lens_1a)
    tt_opt, c3x3_opt, pp_opt = calc_chi2(cls_opt, lens_opt)

    print("=" * 116)
    print(" TEST 7B: ESPECTRO COMPLETO CMB (TT, TE, EE, phi-phi) EN EL PUNTO ÓPTIMO (n_t0 = 28.509894, delta_b = 3.418495)")
    print("=" * 116)
    print(f" {'Modelo':<34} | {'100*theta_*':>11} | {'r_drag [Mpc]':>12} | {'Delta chi2_TT':>14} | {'Delta chi2_3x3':>15} | {'Delta phi-phi':>13}")
    print("-" * 116)
    print(f" {'Lambda-CDM Ref (Planck 2018)':<34} | {der_ref['thetastar']:11.6f} | {der_ref['rdrag']:12.5f} | {'0.00':>14} | {'0.00':>15} | {'+0.000%':>13}")
    print(f" {'TDE + PPF (Calib. 1a, delta_b=0)':<34} | {der_1a['thetastar']:11.6f} | {der_1a['rdrag']:12.5f} | {tt_1a:14.2f} | {c3x3_1a:15.2f} | {pp_1a*100:+12.3f}%")
    print(f" {'TDE + PPF Óptimo (delta_b=3.4185)':<34} | {der_opt['thetastar']:11.6f} | {der_opt['rdrag']:12.5f} | {tt_opt:14.2f} | {c3x3_opt:15.2f} | {pp_opt*100:+12.3f}%")
    print("-" * 116)
    print(f" REDUCCIÓN DE TENSIÓN ESPECTRAL: Delta chi2_3x3 pasa de +{c3x3_1a:.2f} a +{c3x3_opt:.2f} (mejora de {c3x3_1a - c3x3_opt:+.2f} puntos)")
    print("-" * 116)
    print(f" {'l':>5} | {'D_l^TT Planck':>13} | {'D_l^TT TDE-Opt':>14} | {'Delta TT (%)':>13} | {'Delta TE [uK^2]':>15} | {'Delta EE (%)':>13} | {'Delta phiphi (%)':>16}")
    print("-" * 116)

    for l in (2, 10, 30, 100, 220, 540, 815, 1100, 1500, 2000, 2500):
        d_tt = ((cls_opt[l, 0] - cls_ref[l, 0]) / cls_ref[l, 0]) * 100.0
        d_te = cls_opt[l, 3] - cls_ref[l, 3]
        d_ee = ((cls_opt[l, 1] - cls_ref[l, 1]) / cls_ref[l, 1]) * 100.0
        d_pp = ((lens_opt[l, 0] - lens_ref[l, 0]) / lens_ref[l, 0]) * 100.0
        print(f" {l:5d} | {cls_ref[l, 0]:13.4f} | {cls_opt[l, 0]:14.4f} | {d_tt:+12.4e}% | {d_te:+15.6f} | {d_ee:+12.4e}% | {d_pp:+15.4e}%")
    print("=" * 116)

if __name__ == "__main__":
    ejecutar_test7b()