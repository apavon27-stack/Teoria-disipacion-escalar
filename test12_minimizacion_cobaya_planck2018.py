import numpy as np
import camb
from camb.dark_energy import DarkEnergyPPF
from cobaya.run import run
from cobaya.theory import Theory

# ==============================================================================
# TEST 12 — MINIMIZACIÓN EN COBAYA CON PLANCK 2018 PR3 (SECTOR TDE RÍGIDO k=0)
# Mantiene fijos H0, Omega_L0 y Omega_m0 derivados por delta_b = 3.420244.
# Optimiza únicamente (logA, ns, tau_reio, ombh2, A_planck).
# Autor: Alex Pavón (2026) | Licencia MIT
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
LMAX = 2550

# Precalculamos la tabla de w_eff(a) una sola vez (el fondo oscuro es 100% fijo)
def precalcular_fondo_tde():
    omL0 = np.log(NT0 + DELTA_B_PALATINI) / LN_ALPHA_INV
    pars_tmp = camb.CAMBparams()
    pars_tmp.set_cosmology(H0=H0_TDE, ombh2=0.02220, omch2=0.12, mnu=0.0, omk=0.0, tau=0.0544, TCMB=T_CMB, nnu=N_EFF)
    bg = camb.get_background(pars_tmp)
    omR0 = bg.get_Omega("photon", 0.0) + bg.get_Omega("neutrino", 0.0)
    omM0 = 1.0 - omL0 - omR0

    a_grid = np.logspace(-6, 0, 4000)
    z_grid = (1.0 / a_grid) - 1.0

    def E_tde(z):
        if z == 0.0:
            return 1.0
        E = np.sqrt(omR0 * (1.0 + z)**4 + omM0 * (1.0 + z)**3 + omL0)
        for _ in range(30):
            nt_z = NT0 - np.log(E) / LN_ALPHA_INV
            omL_z = np.log(nt_z + DELTA_B_PALATINI) / LN_ALPHA_INV
            E = np.sqrt(omR0 * (1.0 + z)**4 + omM0 * (1.0 + z)**3 + omL_z)
        return E

    omL_arr = np.array([np.log(NT0 - np.log(E_tde(z)) / LN_ALPHA_INV + DELTA_B_PALATINI) / LN_ALPHA_INV for z in z_grid])
    w_eff_arr = -1.0 - (1.0 / 3.0) * np.gradient(np.log(omL_arr), np.log(a_grid))
    return omR0, omM0, omL0, a_grid, w_eff_arr

OM_R0, OM_M0, OM_L0, A_GRID, W_EFF_ARR = precalcular_fondo_tde()


class CambTDEOptTheory(Theory):
    def get_can_provide(self):
        return ["Cl"]

    def get_allow_agnostic(self):
        return True

    def calculate(self, state, want_derived=True, **params_values_dict):
        logA = params_values_dict["logA"]
        ns = params_values_dict["ns"]
        tau = params_values_dict["tau"]
        ombh2 = params_values_dict["ombh2"]

        As = np.exp(logA) * 1e-10
        omega_b = ombh2 / (h_tde ** 2)
        omch2 = (OM_M0 - omega_b) * (h_tde ** 2)

        pars = camb.CAMBparams()
        pars.set_cosmology(
            H0=H0_TDE,
            ombh2=ombh2,
            omch2=omch2,
            mnu=0.0,
            omk=0.0,
            tau=tau,
            TCMB=T_CMB,
            nnu=N_EFF,
        )
        de = DarkEnergyPPF()
        de.set_w_a_table(A_GRID, W_EFF_ARR)
        de.cs2 = 1.0
        pars.DarkEnergy = de

        pars.InitPower.set_params(As=As, ns=ns, pivot_scalar=0.05)
        pars.set_for_lmax(LMAX, lens_potential_accuracy=1)
        res = camb.get_results(pars)

        cls_raw = res.get_cmb_power_spectra(pars, CMB_unit="muK", raw_cl=True)["total"]
        lens_raw = res.get_lens_potential_cls(lmax=LMAX, CMB_unit="muK", raw_cl=True)

        ells = np.arange(LMAX + 1)
        state["Cl"] = {
            "ell": ells,
            "tt": cls_raw[:LMAX + 1, 0],
            "ee": cls_raw[:LMAX + 1, 1],
            "bb": cls_raw[:LMAX + 1, 2],
            "te": cls_raw[:LMAX + 1, 3],
            "pp": lens_raw[:LMAX + 1, 0],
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


def ejecutar_test12():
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
                "external": CambTDEOptTheory,
                "input_params": ["logA", "ns", "tau", "ombh2"],
            }
        },
        "params": {
            "logA": {
                "prior": {"min": 2.8, "max": 3.3},
                "ref": 3.0445,
                "proposal": 0.01,
            },
            "ns": {
                "prior": {"min": 0.92, "max": 1.00},
                "ref": 0.9649,
                "proposal": 0.003,
            },
            "tau": {
                "prior": {"min": 0.02, "max": 0.12},
                "ref": 0.0544,
                "proposal": 0.005,
            },
            "ombh2": {
                "prior": {"min": 0.020, "max": 0.025},
                "ref": 0.02220,
                "proposal": 0.00015,
            },
            "A_planck": {
                "prior": {"min": 0.98, "max": 1.02},
                "ref": 1.0005,
                "proposal": 0.002,
            },
        },
        "sampler": {
            "minimize": {
                "method": "bobyqa",
                "ignore_prior": True,
                "max_evals": 120,
                "best_of": 1,
            }
        },
    }

    print("=" * 100)
    print(" TEST 12: MINIMIZACIÓN EN COBAYA (PLANCK 2018 PR3) — SECTOR TDE PALATINI RIGIDO (k=0)")
    print(f" Fijos exactos: H0={H0_TDE:.6f} | Omega_L0={OM_L0:.6f} | Omega_m0={OM_M0:.6f}")
    print("=" * 100)

    updated_info, sampler = run(info)
    min_res = sampler.products()["minimum"]
    bf = min_res.bestfit()

    # Extraer exclusivamente el chi2 de los datos (sin la constante de normalización de priors)
    chi2_datos = float(bf["chi2"])
    chi2_ref_planck = 1012.00     # Punto fijo de referencia Lambda-CDM (Test 11)
    chi2_ctrl_opt = 1019.00       # Control w = -1 optimizado con los mismos 5 parámetros
    delta_chi2_ref = chi2_datos - chi2_ref_planck
    delta_chi2_ctrl = chi2_datos - chi2_ctrl_opt

    As_opt = np.exp(bf["logA"]) * 1e-10
    omch2_opt = (OM_M0 - bf["ombh2"] / (h_tde ** 2)) * (h_tde ** 2)

    print("\n" + "=" * 100)
    print(" RESULTADOS ÓPTIMOS (PARÁMETROS PRIMORDIALES Y BARIÓNICOS LIBRES)")
    print("-" * 100)
    print(f"  log(10^10 As) = {bf['logA']:.6f}  -->  As = {As_opt:.4e}")
    print(f"  ns            = {bf['ns']:.6f}")
    print(f"  tau_reio      = {bf['tau']:.6f}")
    print(f"  ombh2         = {bf['ombh2']:.6f}  -->  omch2 (derivado) = {omch2_opt:.6f}")
    print(f"  A_planck      = {bf['A_planck']:.6f}")
    print("-" * 100)
    print(f"  chi2_Planck datos (TDE Palatini)  = {chi2_datos:.2f}  (antes: 1046.73)")
    print(f"  chi2_Planck datos (Control w=-1)  = {chi2_ctrl_opt:.2f}  --> Contraste directo w(a): {delta_chi2_ctrl:+.2f}")
    print(f"  Delta_chi2 vs. punto fijo Test 11 = {delta_chi2_ref:+.2f}")
    print("=" * 100)


if __name__ == "__main__":
    ejecutar_test12()