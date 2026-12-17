import numpy as np
import camb
from camb.dark_energy import DarkEnergyPPF
from cobaya.model import get_model
from cobaya.theory import Theory

# ==============================================================================
# TEST 11 — VEROSIMILITUD OFICIAL DE PLANCK 2018 PR3
# Evalúa Commander (lowl TT) + SimAll (lowl EE) + plik_lite (TTTEEE) + Lensing
# Autor: Alejandro Pavón (2026) | Licencia MIT
# ==============================================================================

ALPHA_INV = 137.035999
LN_ALPHA_INV = np.log(ALPHA_INV)
T_P = 5.391247e-44
MPC_TO_KM = 3.085677581491367e19

NT0 = 28.509830
NB = 0.5
DELTA_B_PALATINI = LN_ALPHA_INV - 3.0 * NB          # 3.420244
H0_TDE = MPC_TO_KM / (T_P * (ALPHA_INV ** NT0))      # 68.685985 km/s/Mpc
h_tde = H0_TDE / 100.0

T_CMB = 2.72548
N_EFF = 3.044
OMEGA_B_H2_TDE = 0.02220
OMEGA_B_TDE = OMEGA_B_H2_TDE / (h_tde ** 2)

A_S = 2.100e-9
N_S = 0.9649
K_PIVOT = 0.05
TAU_REIO = 0.0544

ESTADO_CAMB = {"cls_raw": None, "lens_raw": None, "lmax": 2550}

class CambTDETheory(Theory):
    def get_can_provide(self):
        return ["Cl"]

    def get_allow_agnostic(self):
        return True

    def calculate(self, state, want_derived=True, **params_values_dict):
        lmax = ESTADO_CAMB["lmax"]
        ells = np.arange(lmax + 1)
        cls = ESTADO_CAMB["cls_raw"]
        lens = ESTADO_CAMB["lens_raw"]
        state["Cl"] = {
            "ell": ells,
            "tt": cls[:lmax + 1, 0],
            "ee": cls[:lmax + 1, 1],
            "bb": cls[:lmax + 1, 2],
            "te": cls[:lmax + 1, 3],
            "pp": lens[:lmax + 1, 0],
        }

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

def construir_tabla_w_eff(nt0, delta_b, omega_r, omega_m, omega_L0, n_pts=4000):
    a_grid = np.logspace(-6, 0, n_pts)
    z_grid = (1.0 / a_grid) - 1.0

    def E_tde(z):
        if z == 0.0:
            return 1.0
        E = np.sqrt(omega_r * (1.0 + z)**4 + omega_m * (1.0 + z)**3 + omega_L0)
        for _ in range(30):
            nt_z = nt0 - np.log(E) / LN_ALPHA_INV
            omL_z = np.log(nt_z + delta_b) / LN_ALPHA_INV
            E = np.sqrt(omega_r * (1.0 + z)**4 + omega_m * (1.0 + z)**3 + omL_z)
        return E

    omL_arr = np.array([np.log(nt0 - np.log(E_tde(z)) / LN_ALPHA_INV + delta_b) / LN_ALPHA_INV for z in z_grid])
    w_eff_arr = -1.0 - (1.0 / 3.0) * np.gradient(np.log(omL_arr), np.log(a_grid))
    return a_grid, w_eff_arr

def calcular_espectros_camb(modo, lmax=2550):
    pars = camb.CAMBparams()
    if modo == "PLANCK_REF":
        pars.set_cosmology(H0=67.36, ombh2=0.02237, omch2=0.1200, mnu=0.06, omk=0.0, tau=TAU_REIO, TCMB=2.7255, nnu=N_EFF)
        pars.DarkEnergy.set_params(w=-1.0)
    else:
        db = 0.0 if modo == "TDE_1A" else DELTA_B_PALATINI
        omL0 = np.log(NT0 + db) / LN_ALPHA_INV
        pars_tmp = camb.CAMBparams()
        pars_tmp.set_cosmology(H0=H0_TDE, ombh2=OMEGA_B_H2_TDE, omch2=0.12, mnu=0.0, omk=0.0, tau=TAU_REIO, TCMB=T_CMB, nnu=N_EFF)
        bg = camb.get_background(pars_tmp)
        omR0 = bg.get_Omega("photon", 0.0) + bg.get_Omega("neutrino", 0.0)
        omM0 = 1.0 - omL0 - omR0
        omch2 = (omM0 - OMEGA_B_TDE) * (h_tde ** 2)

        pars.set_cosmology(H0=H0_TDE, ombh2=OMEGA_B_H2_TDE, omch2=omch2, mnu=0.0, omk=0.0, tau=TAU_REIO, TCMB=T_CMB, nnu=N_EFF)
        if modo == "CTRL_W_MINUS_1":
            pars.DarkEnergy.set_params(w=-1.0)
        else:
            a_grid, w_eff_arr = construir_tabla_w_eff(NT0, db, omR0, omM0, omL0)
            de = DarkEnergyPPF()
            de.set_w_a_table(a_grid, w_eff_arr)
            de.cs2 = 1.0
            pars.DarkEnergy = de

    pars.InitPower.set_params(As=A_S, ns=N_S, pivot_scalar=K_PIVOT)
    pars.set_for_lmax(lmax, lens_potential_accuracy=1)
    res = camb.get_results(pars)
    th100 = res.get_derived_params()["thetastar"]

    cls_raw = res.get_cmb_power_spectra(pars, CMB_unit="muK", raw_cl=True)["total"]
    lens_raw = res.get_lens_potential_cls(lmax=lmax, CMB_unit="muK", raw_cl=True)
    return th100, cls_raw, lens_raw

def ejecutar_test11():
    info = {
        "packages_path": r"C:\Users\Ing. Daniel Cuadra\Desktop\simulador-pavon HZ\packages_planck",
        "likelihood": {
            "planck_2018_lowl.TT": None,
            "planck_2018_lowl.EE": None,
            "planck_2018_highl_plik.TTTEEE_lite": None,
            "planck_2018_lensing.native": None,
        },
        "theory": {
            "camb_tde": {
                "external": CambTDETheory,
                "input_params": ["modelo_id"],
            }
        },
        "params": {
            "A_planck": {
                "prior": {"min": 0.9, "max": 1.1},
                "ref": 1.0005,
            },
            "modelo_id": {
                "prior": {"min": 0, "max": 10},
                "ref": 1,
            },
        },
    }

    model = get_model(info)

    print("=" * 124)
    print(" TEST 11: VEROSIMILITUD OFICIAL PLANCK 2018 PR3 (Commander + SimAll + plik_lite_TTTEEE + Lensing)")
    print("=" * 124)
    print(f" {'Modelo':<34} | {'100*theta_*':>11} | {'lowl.TT':>9} | {'lowl.EE':>9} | {'plik_lite':>10} | {'Lensing':>9} | {'chi2_Planck':>12}")
    print("-" * 124)

    modelos = [
        ("Lambda-CDM Ref (Planck 2018)", "PLANCK_REF"),
        ("TDE Base 1a (delta_b = 0, k=0)", "TDE_1A"),
        ("Control LCDM w=-1 (Palatini dens)", "CTRL_W_MINUS_1"),
        ("TDE Palatini (delta_b=3.4202, k=0)", "TDE_PALATINI"),
    ]

    for idx, (nombre, clave) in enumerate(modelos, start=1):
        th, cls_raw, lens_raw = calcular_espectros_camb(clave, lmax=ESTADO_CAMB["lmax"])
        ESTADO_CAMB["cls_raw"] = cls_raw
        ESTADO_CAMB["lens_raw"] = lens_raw

        loglikes = model.loglikes({"modelo_id": idx, "A_planck": 1.0005})[0]
        c_dict = {k: -2.0 * v for k, v in zip(model.likelihood.keys(), loglikes)}
        c_tot = sum(c_dict.values())
        print(
            f" {nombre:<34} | {th:11.6f} | "
            f"{c_dict['planck_2018_lowl.TT']:9.2f} | "
            f"{c_dict['planck_2018_lowl.EE']:9.2f} | "
            f"{c_dict['planck_2018_highl_plik.TTTEEE_lite']:10.2f} | "
            f"{c_dict['planck_2018_lensing.native']:9.2f} | "
            f"{c_tot:12.2f}"
        )
    print("=" * 124)

if __name__ == "__main__":
    ejecutar_test11()