import os
import json
import glob
import hashlib
import platform
import numpy as np
import scipy
from scipy.linalg import cho_factor, cho_solve
import camb
from camb.dark_energy import DarkEnergyPPF
import cobaya
from cobaya.model import get_model
from cobaya.run import run
from cobaya.theory import Theory

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PACKAGES_DIR = os.environ.get("COBAYA_PACKAGES_PATH", os.path.join(BASE_DIR, "packages_planck"))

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
OMEGA_L0_TDE = np.log(NT0 + DELTA_B) / LN_ALPHA_INV # 0.70393837

T_CMB = 2.72548
N_EFF = 3.044
MNU_EV = 0.06
LMAX = 2550
SEED_FIJA = 202604

def sha256_completo(ruta):
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(65536), b""):
            h.update(bloque)
    return h.hexdigest()

def cargar_desi_verificado():
    mean_path = os.path.join(BASE_DIR, "desi_gaussian_bao_ALL_GCcomb_mean.txt")
    cov_path = os.path.join(BASE_DIR, "desi_gaussian_bao_ALL_GCcomb_cov.txt")
    if not os.path.exists(mean_path) or not os.path.exists(cov_path):
        raise FileNotFoundError(f"Faltan desi_gaussian_bao_ALL_GCcomb_mean.txt / _cov.txt en {BASE_DIR}")

    tipos_validos = {"DM_over_rs", "DH_over_rs", "DV_over_rs"}
    z_list, val_list, tipo_list = [], [], []
    with open(mean_path, "r", encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if not s or s.startswith("#"):
                continue
            parts = s.split()
            if len(parts) < 3:
                raise ValueError(f"Línea mal formada en DESI mean: {s}")
            tipo = parts[2]
            if tipo not in tipos_validos:
                raise ValueError(f"Observable BAO desconocido '{tipo}' en {mean_path}")
            z_list.append(float(parts[0]))
            val_list.append(float(parts[1]))
            tipo_list.append(tipo)

    cov = np.loadtxt(cov_path)
    n_obs = len(z_list)
    if n_obs != 13 or cov.shape != (n_obs, n_obs):
        raise ValueError(f"Dimensión inesperada en DESI: N={n_obs}, cov={cov.shape}")
    if not np.allclose(cov, cov.T, rtol=1e-10, atol=1e-12):
        raise ValueError("La matriz de covarianza DESI no es simétrica.")

    meta = {
        "mean_file": os.path.basename(mean_path),
        "cov_file": os.path.basename(cov_path),
        "sha_mean": sha256_completo(mean_path),
        "sha_cov": sha256_completo(cov_path),
    }
    return np.array(z_list), np.array(val_list), tipo_list, np.linalg.inv(cov), meta

def cargar_pantheon_plus_verificado():
    dat_files = sorted(glob.glob(os.path.join(BASE_DIR, "**", "Pantheon+SH0ES.dat"), recursive=True))
    cov_files = sorted(glob.glob(os.path.join(BASE_DIR, "**", "Pantheon+SH0ES_STAT+SYS.cov"), recursive=True))
    if not dat_files or not cov_files:
        raise FileNotFoundError("No se encontraron Pantheon+SH0ES.dat y Pantheon+SH0ES_STAT+SYS.cov.")

    dat_path, cov_path = dat_files[0], cov_files[0]
    with open(dat_path, "r", encoding="utf-8") as f:
        header = f.readline().strip().split()
        idx_zhd = header.index("zHD")
        idx_zhel = header.index("zHEL")
        idx_mb = header.index("m_b_corr")
        rows = [line.split() for line in f if line.strip() and not line.startswith("#")]

    z_hd = np.array([float(r[idx_zhd]) for r in rows])
    z_hel = np.array([float(r[idx_zhel]) for r in rows])
    m_b = np.array([float(r[idx_mb]) for r in rows])

    with open(cov_path, "r", encoding="utf-8") as f:
        n_tot = int(f.readline().strip())
        cov_flat = np.fromfile(f, sep=" ")
    cov_full = cov_flat.reshape((n_tot, n_tot))

    mask = z_hd > 0.01
    if int(np.sum(mask)) != 1590:
        raise ValueError(f"Corte zHD > 0.01 produjo {np.sum(mask)} curvas (se esperaban 1590).")
    cov_cut = cov_full[np.ix_(mask, mask)]
    c_fac = cho_factor(cov_cut, lower=True)
    ones = np.ones(1590)
    cinv_ones = cho_solve(c_fac, ones)
    denom_mb = float(np.dot(ones, cinv_ones))
    meta = {
        "dat_file": os.path.basename(dat_path),
        "cov_file": os.path.basename(cov_path),
        "sha_dat": sha256_completo(dat_path),
        "sha_cov": sha256_completo(cov_path),
    }
    return z_hd[mask], z_hel[mask], m_b[mask], c_fac, denom_mb, meta

Z_DESI, VAL_DESI, TIPO_DESI, INV_COV_DESI, META_DESI = cargar_desi_verificado()
Z_HD, Z_HEL, M_B_OBS, C_FAC_SN, DENOM_MB_SN, META_SN = cargar_pantheon_plus_verificado()
def evaluar_observables_desde_resultados(res):
    der = res.get_derived_params()
    r_drag = float(der["rdrag"])
    th100 = float(der["thetastar"])
    z_star = float(der["zstar"])
    rs_star = float(der["rstar"])
    dm_star = 1000.0 * float(der["DAstar"])
    da_star = dm_star / (1.0 + z_star)
    assert np.isclose(th100, 100.0 * rs_star / dm_star, rtol=1e-6)

    pred_desi = np.zeros(len(Z_DESI))
    for i, (z, tipo) in enumerate(zip(Z_DESI, TIPO_DESI)):
        D_M = res.angular_diameter_distance(z) * (1.0 + z)
        D_H = C_KMS / res.hubble_parameter(z)
        if tipo == "DM_over_rs":
            pred_desi[i] = D_M / r_drag
        elif tipo == "DH_over_rs":
            pred_desi[i] = D_H / r_drag
        elif tipo == "DV_over_rs":
            pred_desi[i] = ((z * (D_M ** 2) * D_H) ** (1.0 / 3.0)) / r_drag
        else:
            raise ValueError(f"Observable BAO no soportado: {tipo}")

    diff_bao = VAL_DESI - pred_desi
    chi2_bao = float(diff_bao @ INV_COV_DESI @ diff_bao)

    d_A = res.angular_diameter_distance(Z_HD)
    d_L = (1.0 + Z_HD) * (1.0 + Z_HEL) * d_A
    mu_th = 5.0 * np.log10(d_L) + 25.0
    delta_m = M_B_OBS - mu_th
    cinv_dm = cho_solve(C_FAC_SN, delta_m)
    num_mb = float(np.dot(np.ones_like(delta_m), cinv_dm))
    chi2_sn = float(np.dot(delta_m, cinv_dm) - (num_mb ** 2) / DENOM_MB_SN)

    geom_rec = {
        "r_drag": r_drag,
        "th100": th100,
        "z_star": z_star,
        "rs_star": rs_star,
        "da_star": da_star,
        "dm_star": dm_star,
    }
    return chi2_bao, chi2_sn, geom_rec

MODO_ACTUAL = "TDE_PALATINI"

def construir_w_eff_tde(ombh2, omch2):
    pars_tmp = camb.CAMBparams()
    pars_tmp.set_cosmology(
        H0=H0_TDE, ombh2=ombh2, omch2=omch2, mnu=MNU_EV, omk=0.0,
        tau=0.0544, TCMB=T_CMB, nnu=N_EFF, num_massive_neutrinos=1
    )
    pars_tmp.DarkEnergy.set_params(w=-1.0)
    bg = camb.get_background(pars_tmp)

    omR0 = bg.get_Omega("photon", 0.0) + bg.get_Omega("neutrino", 0.0)
    omNu0 = bg.get_Omega("nu", 0.0)
    omM0 = 1.0 - OMEGA_L0_TDE - omR0 - omNu0

    a_grid = np.logspace(-6, 0, 4000)
    z_grid = (1.0 / a_grid) - 1.0

    H_ref_z = bg.hubble_parameter(z_grid)
    om_nu_z_norm = bg.get_Omega("nu", z_grid) * ((H_ref_z / H0_TDE) ** 2)

    E_arr = np.zeros_like(z_grid)
    omL_arr = np.zeros_like(z_grid)
    for idx, z in enumerate(z_grid):
        if z == 0.0:
            E_arr[idx] = 1.0
            omL_arr[idx] = OMEGA_L0_TDE
            continue
        base_no_de = omR0 * ((1.0 + z) ** 4) + omM0 * ((1.0 + z) ** 3) + om_nu_z_norm[idx]
        E = np.sqrt(base_no_de + OMEGA_L0_TDE)
        for _ in range(30):
            nt_z = NT0 - np.log(E) / LN_ALPHA_INV
            omL_z = np.log(nt_z + DELTA_B) / LN_ALPHA_INV
            E = np.sqrt(base_no_de + omL_z)
        E_arr[idx] = E
        omL_arr[idx] = np.log(NT0 - np.log(E) / LN_ALPHA_INV + DELTA_B) / LN_ALPHA_INV

    w_eff_arr = -1.0 - (1.0 / 3.0) * np.gradient(np.log(omL_arr), np.log(a_grid))
    return a_grid, w_eff_arr, z_grid, E_arr

def ejecutar_camb_estado(modo, params, verificar_malla_densa=False):
    As = np.exp(params["logA"]) * 1e-10
    ns = params["ns"]
    tau = params["tau"]
    ombh2 = params["ombh2"]

    pars = camb.CAMBparams()
    err_H_1000 = 0.0
    err_H_2000 = 0.0

    if modo == "LCDM_REF":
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
        om_nu0 = bg.get_Omega("nu", 0.0)
        omch2_val = (1.0 - OMEGA_L0_TDE - om_rel0 - om_nu0) * (h_tde ** 2) - ombh2

        pars.set_cosmology(
            H0=H0_val, ombh2=ombh2, omch2=omch2_val, mnu=MNU_EV, omk=0.0,
            tau=tau, TCMB=T_CMB, nnu=N_EFF, num_massive_neutrinos=1
        )
        if modo == "CTRL_W_MINUS_1":
            pars.DarkEnergy.set_params(w=-1.0)
        else:
            a_grid, w_eff_arr, z_grid, E_arr = construir_w_eff_tde(ombh2, omch2_val)
            de = DarkEnergyPPF()
            de.set_w_a_table(a_grid, w_eff_arr)
            de.cs2 = 1.0
            pars.DarkEnergy = de

    pars.InitPower.set_params(As=As, ns=ns, pivot_scalar=0.05)
    pars.set_for_lmax(LMAX, lens_potential_accuracy=1)
    res = camb.get_results(pars)

    if modo != "LCDM_REF":
        assert np.isclose(res.get_Omega("de", 0.0), OMEGA_L0_TDE, rtol=1e-7)

    if modo == "TDE_PALATINI" and verificar_malla_densa:
        for n_malla in (1000, 2000):
            z_malla = np.geomspace(1e-5, 1100.0, n_malla)
            z_malla[0] = 0.0
            H_camb_m = res.hubble_parameter(z_malla)
            E_interp = np.interp(np.log1p(z_malla), np.log1p(z_grid[::-1]), E_arr[::-1])
            H_tde_m = H0_TDE * E_interp
            err_max = float(np.max(np.abs(H_camb_m - H_tde_m) / H_tde_m))
            if n_malla == 1000:
                err_H_1000 = err_max
            else:
                err_H_2000 = err_max
        assert err_H_2000 < 5e-5, f"Error H(z) malla 2000 hasta z=1100: {err_H_2000}"

    return pars, res, H0_val, omch2_val, err_H_1000, err_H_2000
class CambJointTheory(Theory):
    def get_can_provide(self):
        return ["Cl", "chi2_ext"]

    def get_allow_agnostic(self):
        return True

    def calculate(self, state, want_derived=True, **params):
        pars, res, _, _, _, _ = ejecutar_camb_estado(MODO_ACTUAL, params, verificar_malla_densa=False)
        cls_raw = res.get_cmb_power_spectra(pars, CMB_unit="muK", raw_cl=True)["total"]
        lens_raw = res.get_lens_potential_cls(lmax=LMAX, CMB_unit="muK", raw_cl=True)
        c_bao, c_sn, _ = evaluar_observables_desde_resultados(res)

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

def construir_info_cobaya(modo, punto_pulido=None, best_of=5, max_evals=450, rhoend=1e-5, seed=SEED_FIJA):
    if punto_pulido is None:
        params_dict = {
            "logA": {"prior": {"min": 2.8, "max": 3.3}, "ref": {"dist": "norm", "loc": 3.045, "scale": 0.015}, "proposal": 0.01},
            "ns": {"prior": {"min": 0.92, "max": 1.00}, "ref": {"dist": "norm", "loc": 0.968, "scale": 0.005}, "proposal": 0.003},
            "tau": {"prior": {"min": 0.02, "max": 0.12}, "ref": {"dist": "norm", "loc": 0.054, "scale": 0.008}, "proposal": 0.005},
            "ombh2": {"prior": {"min": 0.020, "max": 0.025}, "ref": {"dist": "norm", "loc": 0.0223, "scale": 0.0002}, "proposal": 0.00015},
            "A_planck": {
                "prior": {"dist": "norm", "loc": 1.0, "scale": 0.0025},
                "ref": {"dist": "norm", "loc": 1.0, "scale": 0.002},
                "proposal": 0.0015,
            },
        }
        if modo == "LCDM_REF":
            params_dict["H0"] = {"prior": {"min": 60.0, "max": 76.0}, "ref": {"dist": "norm", "loc": 67.8, "scale": 0.6}, "proposal": 0.4}
            params_dict["omch2"] = {"prior": {"min": 0.10, "max": 0.14}, "ref": {"dist": "norm", "loc": 0.119, "scale": 0.002}, "proposal": 0.001}
    else:
        params_dict = {
            "logA": {"prior": {"min": 2.8, "max": 3.3}, "ref": {"dist": "norm", "loc": punto_pulido["logA"], "scale": 0.001}, "proposal": 0.001},
            "ns": {"prior": {"min": 0.92, "max": 1.00}, "ref": {"dist": "norm", "loc": punto_pulido["ns"], "scale": 0.0003}, "proposal": 0.0003},
            "tau": {"prior": {"min": 0.02, "max": 0.12}, "ref": {"dist": "norm", "loc": punto_pulido["tau"], "scale": 0.0005}, "proposal": 0.0005},
            "ombh2": {"prior": {"min": 0.020, "max": 0.025}, "ref": {"dist": "norm", "loc": punto_pulido["ombh2"], "scale": 0.00002}, "proposal": 0.00002},
            "A_planck": {
                "prior": {"dist": "norm", "loc": 1.0, "scale": 0.0025},
                "ref": {"dist": "norm", "loc": punto_pulido["A_planck"], "scale": 0.0002},
                "proposal": 0.0002,
            },
        }
        if modo == "LCDM_REF":
            params_dict["H0"] = {"prior": {"min": 60.0, "max": 76.0}, "ref": {"dist": "norm", "loc": punto_pulido["H0"], "scale": 0.04}, "proposal": 0.04}
            params_dict["omch2"] = {"prior": {"min": 0.10, "max": 0.14}, "ref": {"dist": "norm", "loc": punto_pulido["omch2"], "scale": 0.0001}, "proposal": 0.0001}

    input_p = ["logA", "ns", "tau", "ombh2"] + (["H0", "omch2"] if modo == "LCDM_REF" else [])

    return {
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
                "ignore_prior": False,
                "max_evals": max_evals,
                "best_of": best_of,
                "override_bobyqa": {"rhoend": rhoend},
                "seed": seed,
            }
        },
    }

def optimizar_dos_etapas(modo, nombre):
    global MODO_ACTUAL
    MODO_ACTUAL = modo

    info_1 = construir_info_cobaya(modo, punto_pulido=None, best_of=5, max_evals=450, rhoend=1e-5, seed=SEED_FIJA)
    _, samp_1 = run(info_1)
    bf_1 = samp_1.products()["minimum"].bestfit()
    p1 = {k: float(bf_1[k]) for k in (["logA", "ns", "tau", "ombh2", "A_planck"] + (["H0", "omch2"] if modo == "LCDM_REF" else []))}

    info_2 = construir_info_cobaya(modo, punto_pulido=p1, best_of=3, max_evals=600, rhoend=1e-7, seed=SEED_FIJA + 100)
    _, samp_2 = run(info_2)
    bf_2 = samp_2.products()["minimum"].bestfit()
    bf_params = {k: float(bf_2[k]) for k in p1.keys()}

    _, res_opt, H0_opt, omch2_opt, err_1000, err_2000 = ejecutar_camb_estado(modo, bf_params, verificar_malla_densa=True)
    c_bao_opt, c_sn_opt, geom = evaluar_observables_desde_resultados(res_opt)
    om_de_opt = float(res_opt.get_Omega("de", 0.0))

    model_eval = get_model(info_2)
    ll_opt = model_eval.loglikes(bf_params)[0]
    chi2_dict = {k: -2.0 * float(v) for k, v in zip(model_eval.likelihood.keys(), ll_opt)}
    chi2_cmb_datos = (
        chi2_dict["planck_2018_lowl.TT"]
        + chi2_dict["planck_2018_lowl.EE"]
        + chi2_dict["planck_2018_highl_plik.TTTEEE_lite"]
        + chi2_dict["planck_2018_lensing.native"]
    )
    chi2_calib = ((bf_params["A_planck"] - 1.0) / 0.0025) ** 2
    chi2_eff_tot = chi2_cmb_datos + c_bao_opt + c_sn_opt + chi2_calib
    assert np.isclose(chi2_dict["desi_pantheon"], c_bao_opt + c_sn_opt, rtol=1e-7)

    return {
        "nombre": nombre,
        "k_libres": len(bf_params),
        "params": bf_params,
        "H0": H0_opt,
        "omch2": omch2_opt,
        "om_de": om_de_opt,
        "err_1000": err_1000,
        "err_2000": err_2000,
        "geom": geom,
        "lowl_TT": chi2_dict["planck_2018_lowl.TT"],
        "lowl_EE": chi2_dict["planck_2018_lowl.EE"],
        "plik_lite": chi2_dict["planck_2018_highl_plik.TTTEEE_lite"],
        "lensing": chi2_dict["planck_2018_lensing.native"],
        "chi2_cmb": chi2_cmb_datos,
        "chi2_desi": c_bao_opt,
        "chi2_sn": c_sn_opt,
        "chi2_calib": chi2_calib,
        "chi2_eff": chi2_eff_tot,
    }

def ejecutar_test13():
    print("=" * 136)
    print(" TEST 13 (PULIDO 2 ETAPAS): AJUSTE CONJUNTO PLANCK 2018 PR3 + DESI DR2 + PANTHEON+ | A_planck = 1.0 +/- 0.0025")
    print("=" * 136)
    print(f" Entorno : Python {platform.python_version()} | NumPy {np.__version__} | SciPy {scipy.__version__} | CAMB {camb.__version__} | Cobaya {cobaya.__version__}")
    print(f" Config  : mnu = {MNU_EV} eV (malla densa N=2000 hasta z=1100) | N_eff = {N_EFF} | Etapa 1 (best_of=5, 450 evals) + Etapa 2 pulido (best_of=3, 600 evals, rhoend=1e-7) | seed={SEED_FIJA}")
    print(f" DESI    : {META_DESI['mean_file']} (SHA256={META_DESI['sha_mean']})")
    print(f"           {META_DESI['cov_file']} (SHA256={META_DESI['sha_cov']})")
    print(f" SN Ia   : {META_SN['dat_file']} (SHA256={META_SN['sha_dat']})")
    print(f"           {META_SN['cov_file']} (SHA256={META_SN['sha_cov']})")
    print("=" * 136)

    res_tde = optimizar_dos_etapas("TDE_PALATINI", "TDE Palatini-Stoney (k_geom=0)")
    res_ctrl = optimizar_dos_etapas("CTRL_W_MINUS_1", "Control LCDM w=-1 (dens. delta_b)")
    res_lcdm = optimizar_dos_etapas("LCDM_REF", "Lambda-CDM Global (7 param. libres)")

    print("\n" + "=" * 136)
    print(" TABLA A: MEJOR PUNTO ENCONTRADO TRAS PULIDO EN 2 ETAPAS (VEROSIMILITUD EFECTIVA CON CALIBRACIÓN)")
    print("=" * 136)
    print(f" {'Modelo':<33} | {'k':>2} | {'100*theta_*':>11} | {'chi2_CMB':>8} | {'chi2_DESI':>9} | {'chi2_SN':>9} | {'chi2_cal':>8} | {'chi2_EFF':>9} | {'D_chi2':>7} | {'D_AIC':>7}")
    print("-" * 136)
    for r in (res_tde, res_ctrl, res_lcdm):
        dchi2 = r["chi2_eff"] - res_lcdm["chi2_eff"]
        daic = dchi2 + 2.0 * (r["k_libres"] - res_lcdm["k_libres"])
        print(
            f" {r['nombre']:<33} | {r['k_libres']:2d} | {r['geom']['th100']:11.6f} | "
            f"{r['chi2_cmb']:8.2f} | {r['chi2_desi']:9.4f} | {r['chi2_sn']:9.4f} | "
            f"{r['chi2_calib']:8.4f} | {r['chi2_eff']:9.2f} | {dchi2:+7.2f} | {daic:+7.2f}"
        )

    print("\n" + "=" * 136)
    print(" TABLA B: GEOMETRÍA DE RECOMBINACIÓN (r_drag, z_*, r_s(z_*), D_A(z_*), D_M(z_*)) Y CONVERGENCIA MALLA H(z)")
    print("=" * 136)
    for r in (res_tde, res_ctrl, res_lcdm):
        g = r["geom"]
        print(
            f" {r['nombre']:<33} | r_drag = {g['r_drag']:8.4f} Mpc | z_* = {g['z_star']:8.3f} | "
            f"r_s(z_*) = {g['rs_star']:8.4f} Mpc | D_A(z_*) = {g['da_star']:8.4f} Mpc | D_M(z_*) = {g['dm_star']:9.2f} Mpc"
        )
        if r["err_2000"] > 0:
            print(f"    -> Convergencia malla densa H_CAMB(z) vs H_TDE(z) hasta z=1100: N=1000 err={r['err_1000']:.2e} | N=2000 err={r['err_2000']:.2e}")

    print("\n" + "=" * 136)
    print(" TABLA C: PARÁMETROS ÓPTIMOS Y DESGLOSE INDIVIDUAL PLANCK 2018 PR3")
    print("=" * 136)
    for r in (res_tde, res_ctrl, res_lcdm):
        p = r["params"]
        As_val = np.exp(p["logA"]) * 1e-10
        print(f" >> {r['nombre']} (Omega_DE(0) = {r['om_de']:.8f}):")
        print(
            f"    Parámetros : H0 = {r['H0']:.6f} | ombh2 = {p['ombh2']:.6f} | omch2 = {r['omch2']:.6f} | "
            f"As = {As_val:.4e} | ns = {p['ns']:.6f} | tau = {p['tau']:.6f} | A_planck = {p['A_planck']:.6f}"
        )
        print(
            f"    Planck PR3 : lowl.TT = {r['lowl_TT']:.2f} | lowl.EE = {r['lowl_EE']:.2f} | "
            f"plik_lite = {r['plik_lite']:.2f} | Lensing = {r['lensing']:.2f} | Total_CMB_datos = {r['chi2_cmb']:.2f}"
        )
    print("=" * 136)
    import json
    export_v3 = {
        "n_tabla_opt": 4000,
        "modelos": {}
    }
    for tag, r in [("TDE", res_tde), ("CTRL", res_ctrl), ("LCDM", res_lcdm)]:
        p = r["params"]
        export_v3["modelos"][tag] = {
            "nombre": r["nombre"],
            "H0": float(r["H0"]),
            "ombh2": float(p["ombh2"]),
            "omch2": float(r["omch2"]),
            "As": float(np.exp(p["logA"]) * 1e-10),
            "ns": float(p["ns"]),
            "tau": float(p["tau"]),
            "A_planck": float(p["A_planck"]),
        }
    with open("optimos_test13_V3.json", "w", encoding="utf-8") as f:
        json.dump(export_v3, f, indent=2)
    print("\n [OK] Óptimos exactos (float64) guardados en: optimos_test13_V3.json")
if __name__ == "__main__":
    ejecutar_test13()