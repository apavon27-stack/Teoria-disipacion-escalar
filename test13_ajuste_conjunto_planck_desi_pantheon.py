import os
import glob
import numpy as np
from scipy.linalg import cho_factor, cho_solve
import camb
from camb.dark_energy import DarkEnergyPPF
from cobaya.run import run
from cobaya.theory import Theory

BASE_DIR = r"C:\Users\Ing. Daniel Cuadra\Desktop\simulador-pavon HZ"
PACKAGES_DIR = os.path.join(BASE_DIR, "packages_planck")

ALPHA_INV = 137.035999
LN_ALPHA_INV = np.log(ALPHA_INV)
T_P = 5.391247e-44
MPC_TO_KM = 3.085677581491367e19
C_KMS = 299792.458

NT0 = 28.509830
NB = 0.5
DELTA_B = LN_ALPHA_INV - 3.0 * NB                  # 3.420244
H0_TDE = MPC_TO_KM / (T_P * (ALPHA_INV ** NT0))      # 68.685985 km/s/Mpc
h_tde = H0_TDE / 100.0
OMEGA_L0_TDE = np.log(NT0 + DELTA_B) / LN_ALPHA_INV # 0.703938

T_CMB = 2.72548
N_EFF = 3.044
MNU_EV = 0.06
LMAX = 2550

def cargar_desi_dr2():
    mean_files = glob.glob(os.path.join(BASE_DIR, "**", "*desi*2024*gaussian*bao*mean*.txt"), recursive=True)
    if not mean_files:
        mean_files = glob.glob(os.path.join(BASE_DIR, "**", "*desi*bao*mean*.txt"), recursive=True)
    cov_files = glob.glob(os.path.join(BASE_DIR, "**", "*desi*2024*gaussian*bao*cov*.txt"), recursive=True)
    if not cov_files:
        cov_files = glob.glob(os.path.join(BASE_DIR, "**", "*desi*bao*cov*.txt"), recursive=True)

    if mean_files and cov_files:
        z_list, val_list, tipo_list = [], [], []
        with open(mean_files[0], "r", encoding="utf-8") as f:
            for line in f:
                s = line.strip()
                if not s or s.startswith("#"):
                    continue
                parts = s.split()
                z_list.append(float(parts[0]))
                val_list.append(float(parts[1]))
                tipo_list.append(parts[2])
        cov = np.loadtxt(cov_files[0])
        return np.array(z_list), np.array(val_list), tipo_list, np.linalg.inv(cov)

    raise FileNotFoundError("No se encontraron los archivos DESI DR2 mean/cov en el directorio local.")

def cargar_pantheon_plus():
    dat_files = glob.glob(os.path.join(BASE_DIR, "**", "Pantheon+SH0ES.dat"), recursive=True)
    cov_files = glob.glob(os.path.join(BASE_DIR, "**", "Pantheon+SH0ES_STAT+SYS.cov"), recursive=True)
    if not dat_files or not cov_files:
        raise FileNotFoundError("No se encontraron Pantheon+SH0ES.dat y Pantheon+SH0ES_STAT+SYS.cov.")

    with open(dat_files[0], "r", encoding="utf-8") as f:
        header = f.readline().strip().split()
        idx_zhd = header.index("zHD")
        idx_zhel = header.index("zHEL")
        idx_mb = header.index("m_b_corr")
        rows = [line.split() for line in f if line.strip() and not line.startswith("#")]

    z_hd = np.array([float(r[idx_zhd]) for r in rows])
    z_hel = np.array([float(r[idx_zhel]) for r in rows])
    m_b = np.array([float(r[idx_mb]) for r in rows])

    with open(cov_files[0], "r", encoding="utf-8") as f:
        n_tot = int(f.readline().strip())
        cov_flat = np.fromfile(f, sep=" ")
    cov_full = cov_flat.reshape((n_tot, n_tot))

    mask = z_hd > 0.01
    cov_cut = cov_full[np.ix_(mask, mask)]
    c_fac = cho_factor(cov_cut, lower=True)
    ones = np.ones(np.sum(mask))
    cinv_ones = cho_solve(c_fac, ones)
    denom_mb = float(np.dot(ones, cinv_ones))
    return z_hd[mask], z_hel[mask], m_b[mask], c_fac, cinv_ones, denom_mb

Z_DESI, VAL_DESI, TIPO_DESI, INV_COV_DESI = cargar_desi_dr2()
Z_HD, Z_HEL, M_B_OBS, C_FAC_SN, CINV_ONES_SN, DENOM_MB_SN = cargar_pantheon_plus()

def chi2_desi_y_pantheon(res):
    r_drag = res.get_derived_params()["rdrag"]

    pred_desi = np.zeros(len(Z_DESI))
    for i, (z, tipo) in enumerate(zip(Z_DESI, TIPO_DESI)):
        D_M = res.angular_diameter_distance(z) * (1.0 + z)
        H_z = res.hubble_parameter(z)
        D_H = C_KMS / H_z
        if tipo == "DM_over_rs":
            pred_desi[i] = D_M / r_drag
        elif tipo == "DH_over_rs":
            pred_desi[i] = D_H / r_drag
        elif tipo == "DV_over_rs":
            D_V = (z * (D_M ** 2) * D_H) ** (1.0 / 3.0)
            pred_desi[i] = D_V / r_drag
    diff_bao = VAL_DESI - pred_desi
    chi2_bao = float(diff_bao @ INV_COV_DESI @ diff_bao)

    d_A = res.angular_diameter_distance(Z_HD)
    d_L = (1.0 + Z_HD) * (1.0 + Z_HEL) * d_A
    mu_th = 5.0 * np.log10(d_L) + 25.0
    delta_m = M_B_OBS - mu_th
    cinv_dm = cho_solve(C_FAC_SN, delta_m)
    num_mb = float(np.dot(np.ones_like(delta_m), cinv_dm))
    chi2_sn = float(np.dot(delta_m, cinv_dm) - (num_mb ** 2) / DENOM_MB_SN)

    return chi2_bao, chi2_sn
MODO_ACTUAL = "TDE_PALATINI"
ULTIMO_CHI2_EXT = {"bao": 0.0, "sn": 0.0, "rdrag": 0.0, "th100": 0.0}

def construir_w_eff_tde(ombh2, omch2):
    pars_tmp = camb.CAMBparams()
    pars_tmp.set_cosmology(
        H0=H0_TDE, ombh2=ombh2, omch2=omch2, mnu=MNU_EV, omk=0.0,
        tau=0.0544, TCMB=T_CMB, nnu=N_EFF, num_massive_neutrinos=1
    )
    bg = camb.get_background(pars_tmp)
    omR0 = bg.get_Omega("photon", 0.0) + bg.get_Omega("neutrino", 0.0)
    omM0 = 1.0 - OMEGA_L0_TDE - omR0

    a_grid = np.logspace(-6, 0, 3000)
    z_grid = (1.0 / a_grid) - 1.0

    def E_tde(z):
        if z == 0.0:
            return 1.0
        E = np.sqrt(omR0 * (1.0 + z)**4 + omM0 * (1.0 + z)**3 + OMEGA_L0_TDE)
        for _ in range(25):
            nt_z = NT0 - np.log(E) / LN_ALPHA_INV
            omL_z = np.log(nt_z + DELTA_B) / LN_ALPHA_INV
            E = np.sqrt(omR0 * (1.0 + z)**4 + omM0 * (1.0 + z)**3 + omL_z)
        return E

    omL_arr = np.array([np.log(NT0 - np.log(E_tde(z)) / LN_ALPHA_INV + DELTA_B) / LN_ALPHA_INV for z in z_grid])
    w_eff_arr = -1.0 - (1.0 / 3.0) * np.gradient(np.log(omL_arr), np.log(a_grid))
    return a_grid, w_eff_arr

class CambJointTheory(Theory):
    def get_can_provide(self):
        return ["Cl", "chi2_ext"]

    def get_allow_agnostic(self):
        return True

    def calculate(self, state, want_derived=True, **params):
        logA = params["logA"]
        ns = params["ns"]
        tau = params["tau"]
        ombh2 = params["ombh2"]
        As = np.exp(logA) * 1e-10

        pars = camb.CAMBparams()
        if MODO_ACTUAL == "LCDM_REF":
            H0_val = params["H0"]
            omch2_val = params["omch2"]
            pars.set_cosmology(
                H0=H0_val, ombh2=ombh2, omch2=omch2_val, mnu=MNU_EV, omk=0.0,
                tau=tau, TCMB=T_CMB, nnu=N_EFF, num_massive_neutrinos=1
            )
            pars.DarkEnergy.set_params(w=-1.0)
        else:
            H0_val = H0_TDE
            pars_bg = camb.CAMBparams()
            pars_bg.set_cosmology(
                H0=H0_val, ombh2=ombh2, omch2=0.12, mnu=MNU_EV, omk=0.0,
                tau=tau, TCMB=T_CMB, nnu=N_EFF, num_massive_neutrinos=1
            )
            bg = camb.get_background(pars_bg)
            om_rel0 = bg.get_Omega("photon", 0.0) + bg.get_Omega("neutrino", 0.0)
            omch2_val = (1.0 - OMEGA_L0_TDE - om_rel0) * (h_tde ** 2) - ombh2

            pars.set_cosmology(
                H0=H0_val, ombh2=ombh2, omch2=omch2_val, mnu=MNU_EV, omk=0.0,
                tau=tau, TCMB=T_CMB, nnu=N_EFF, num_massive_neutrinos=1
            )
            if MODO_ACTUAL == "CTRL_W_MINUS_1":
                pars.DarkEnergy.set_params(w=-1.0)
            else:
                a_grid, w_eff_arr = construir_w_eff_tde(ombh2, omch2_val)
                de = DarkEnergyPPF()
                de.set_w_a_table(a_grid, w_eff_arr)
                de.cs2 = 1.0
                pars.DarkEnergy = de

        pars.InitPower.set_params(As=As, ns=ns, pivot_scalar=0.05)
        pars.set_for_lmax(LMAX, lens_potential_accuracy=1)
        res = camb.get_results(pars)

        cls_raw = res.get_cmb_power_spectra(pars, CMB_unit="muK", raw_cl=True)["total"]
        lens_raw = res.get_lens_potential_cls(lmax=LMAX, CMB_unit="muK", raw_cl=True)

        c_bao, c_sn = chi2_desi_y_pantheon(res)
        ULTIMO_CHI2_EXT["bao"] = c_bao
        ULTIMO_CHI2_EXT["sn"] = c_sn
        ULTIMO_CHI2_EXT["rdrag"] = res.get_derived_params()["rdrag"]
        ULTIMO_CHI2_EXT["th100"] = res.get_derived_params()["thetastar"]

        ells = np.arange(LMAX + 1)
        state["Cl"] = {
            "ell": ells,
            "tt": cls_raw[:LMAX + 1, 0],
            "ee": cls_raw[:LMAX + 1, 1],
            "bb": cls_raw[:LMAX + 1, 2],
            "te": cls_raw[:LMAX + 1, 3],
            "pp": lens_raw[:LMAX + 1, 0],
        }
        state["chi2_ext"] = c_bao + c_sn

    def get_chi2_ext(self):
        return self.current_state["chi2_ext"]

    def get_Cl(self, ell_factor=False, units="FIRASmuK2"):
        cl_dict = {k: v.copy() for k, v in self.current_state["Cl"].items()}
        ells = cl_dict["ell"].astype(float)
        if ell_factor:
            f_cmb = ells * (ells + 1.0) / (2.0 * np.pi)
            f_pp = (ells * (ells + 1.0)) ** 2 / (2.0 * np.pi)
            for k in ("tt", "ee", "bb", "te"):
                cl_dict[k] *= f_cmb
            cl_dict["pp"] *= f_pp
        if units == "1":
            for k in ("tt", "ee", "bb", "te"):
                cl_dict[k] /= (2.7255e6) ** 2
        return cl_dict

def loglike_bao_sn(_self=None):
    return -0.5 * _self.provider.get_chi2_ext()

def optimizar_modelo(modo, nombre):
    global MODO_ACTUAL
    MODO_ACTUAL = modo

    params_dict = {
        "logA": {"prior": {"min": 2.8, "max": 3.3}, "ref": 3.045, "proposal": 0.01},
        "ns": {"prior": {"min": 0.92, "max": 1.00}, "ref": 0.968, "proposal": 0.003},
        "tau": {"prior": {"min": 0.02, "max": 0.12}, "ref": 0.054, "proposal": 0.005},
        "ombh2": {"prior": {"min": 0.020, "max": 0.025}, "ref": 0.0223, "proposal": 0.00015},
        "A_planck": {"prior": {"min": 0.98, "max": 1.02}, "ref": 1.001, "proposal": 0.002},
    }
    input_p = ["logA", "ns", "tau", "ombh2"]

    if modo == "LCDM_REF":
        params_dict["H0"] = {"prior": {"min": 60.0, "max": 76.0}, "ref": 67.8, "proposal": 0.4}
        params_dict["omch2"] = {"prior": {"min": 0.10, "max": 0.14}, "ref": 0.119, "proposal": 0.001}
        input_p.extend(["H0", "omch2"])

    info = {
        "packages_path": PACKAGES_DIR,
        "likelihood": {
            "planck_2018_lowl.TT": None,
            "planck_2018_lowl.EE": None,
            "planck_2018_highl_plik.TTTEEE_lite": None,
            "planck_2018_lensing.native": None,
            "desi_pantheon": {
                "external": loglike_bao_sn,
                "requires": {"chi2_ext": None},
            },
        },
        "theory": {
            "camb_joint": {
                "external": CambJointTheory,
                "input_params": input_p,
            }
        },
        "params": params_dict,
        "sampler": {
            "minimize": {
                "method": "bobyqa",
                "ignore_prior": True,
                "max_evals": 140,
                "best_of": 1,
            }
        },
    }

    _, sampler = run(info)
    bf = sampler.products()["minimum"].bestfit()
    chi2_tot = float(bf["chi2"])
    chi2_bao = float(bf["chi2__desi_pantheon"])
    chi2_cmb = chi2_tot - chi2_bao
    return {
        "nombre": nombre,
        "k_libres": len(params_dict),
        "chi2_cmb": chi2_cmb,
        "chi2_desi": ULTIMO_CHI2_EXT["bao"],
        "chi2_sn": ULTIMO_CHI2_EXT["sn"],
        "chi2_tot": chi2_tot,
        "th100": ULTIMO_CHI2_EXT["th100"],
        "rdrag": ULTIMO_CHI2_EXT["rdrag"],
        "bf": bf,
    }

def ejecutar_test13():
    print("=" * 124)
    print(" TEST 13: AJUSTE CONJUNTO CMB (PLANCK 2018 PR3) + BAO (DESI DR2) + SN (PANTHEON+) | mnu = 0.06 eV")
    print("=" * 124)

    res_tde = optimizar_modelo("TDE_PALATINI", "TDE Palatini-Stoney (k_geom=0)")
    res_ctrl = optimizar_modelo("CTRL_W_MINUS_1", "Control LCDM w=-1 (dens. delta_b)")
    res_lcdm = optimizar_modelo("LCDM_REF", "Lambda-CDM Global (7 param. libres)")

    print("\n" + "=" * 124)
    print(f" {'Modelo':<36} | {'k_opt':>5} | {'100*theta_*':>11} | {'r_drag':>9} | {'chi2_CMB':>10} | {'chi2_DESI':>9} | {'chi2_SN':>10} | {'chi2_TOTAL':>11} | {'Delta_chi2':>10}")
    print("-" * 124)
    for r in (res_tde, res_ctrl, res_lcdm):
        dchi2 = r["chi2_tot"] - res_lcdm["chi2_tot"]
        print(
            f" {r['nombre']:<36} | {r['k_libres']:5d} | {r['th100']:11.6f} | {r['rdrag']:9.4f} | "
            f"{r['chi2_cmb']:10.2f} | {r['chi2_desi']:9.4f} | {r['chi2_sn']:10.4f} | "
            f"{r['chi2_tot']:11.2f} | {dchi2:+10.2f}"
        )
    print("=" * 124)

if __name__ == "__main__":
    ejecutar_test13()