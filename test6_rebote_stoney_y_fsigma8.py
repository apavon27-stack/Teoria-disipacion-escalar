import numpy as np
from scipy.integrate import solve_ivp
import camb
from camb.dark_energy import DarkEnergyPPF

# ==============================================================================
# TEST 6 — REBOTE NO SINGULAR EN STONEY (n_b = 0.5) Y CRECIMIENTO f*sigma_8(z)
# Evalúa:
#   Parte A: Escala de rebote de Stoney, densidad crítica y fracción reliquia M_s
#   Parte B: EDO de crecimiento lineal delta_m(a), f(z), sigma_8(z) y contraste
#            estadístico chi^2 frente a 14 mediciones RSD (6dFGS, BOSS, eBOSS)
# Autor: Alejandro Pavón (2026) | Licencia MIT
# ==============================================================================

# 1. Constantes fundamentales (CODATA / SI) y calibración cerrada 1a (k = 0)
ALPHA_INV = 137.035999
ALPHA = 1.0 / ALPHA_INV
LN_ALPHA_INV = np.log(ALPHA_INV)
T_P = 5.391247e-44
L_P = 1.616255e-35
M_P = 2.176434e-8
C_M_S = 299792458.0
MPC_TO_KM = 3.085677581491367e19

NT0 = 28.509830
H0 = MPC_TO_KM / (T_P * (ALPHA_INV ** NT0))          # 68.68598505 km/s/Mpc
h = H0 / 100.0
OMEGA_L0 = np.log(NT0) / LN_ALPHA_INV               # 0.680911185124
T_CMB = 2.72548
N_EFF = 3.044
OMEGA_B_H2 = 0.02220
OMEGA_B = OMEGA_B_H2 / (h ** 2)

# Obtener Omega_r exacto de CAMB (CODATA + neutrinos) para coherencia total con Test 5
_pars_ref = camb.CAMBparams()
_pars_ref.set_cosmology(H0=H0, ombh2=OMEGA_B_H2, omch2=0.12, mnu=0.0, omk=0.0, TCMB=T_CMB, nnu=N_EFF)
_bg_ref = camb.get_background(_pars_ref)
OMEGA_R = _bg_ref.get_Omega("photon", 0.0) + _bg_ref.get_Omega("neutrino", 0.0)
OMEGA_M = 1.0 - OMEGA_L0 - OMEGA_R                  # 0.319000161518
OMEGA_DM = OMEGA_M - OMEGA_B                        # 0.27194422... (Remanentes M_s)
OMEGA_C_H2 = OMEGA_DM * (h ** 2)

A_S = 2.100e-9
N_S = 0.9649
K_PIVOT = 0.05
TAU_REIO = 0.0544

# ==============================================================================
# PARTE A: ESCALA DE REBOTE DE STONEY (n_b = 0.5) Y DENSIDAD DE REMANENTES M_s
# ==============================================================================
def analizar_rebote_stoney():
    n_b = 0.5
    M_s = np.sqrt(ALPHA) * M_P                      # Masa de Stoney (kg)
    L_s = np.sqrt(ALPHA) * L_P                      # Longitud de Stoney (m)
    t_s = np.sqrt(ALPHA) * T_P                      # Tiempo de Stoney (s)

    rho_P = M_P / (L_P ** 3)                        # Densidad de Planck (kg/m^3)
    rho_bounce = M_s / (L_s ** 3)                   # rho_bounce = alpha^-1 * rho_P
    H_bounce = 1.0 / t_s                            # Tasa máxima en el rebote (Palatini)

    # Densidad crítica hoy y densidad física de materia oscura (remanentes M_s)
    G_SI = 6.67430e-11
    H0_SI = H0 / MPC_TO_KM
    rho_c0 = 3.0 * (H0_SI ** 2) / (8.0 * np.pi * G_SI)
    rho_dm0 = OMEGA_DM * rho_c0
    n_Ms_0 = rho_dm0 / M_s                          # Número de remanentes M_s por m^3 hoy

    # Factor de dilución volumétrica desde el rebote (a_b) hasta hoy (a_0 = 1)
    # En la TDE, el factor de escala acumula (alpha^-1)^(nt0 - nb) pasos causales
    N_efolds_tot = (NT0 - n_b) * LN_ALPHA_INV
    a_bounce = np.exp(-N_efolds_tot)

    # Fracción inicial de energía en el rebote convertida en remanentes estables M_s
    # que tras diluirse como a^-3 reproduce exactamente Omega_DM,0 = 0.271944
    f_reliquia_bounce = (rho_dm0 * (a_bounce ** -3)) / rho_bounce
    a_nuc_min = (rho_dm0 / rho_bounce) ** (1.0 / 3.0)
    N_efolds_post_nuc = -np.log(a_nuc_min)
    N_efolds_inf = N_efolds_tot - N_efolds_post_nuc
    return {
        "n_b": n_b, "M_s": M_s, "L_s": L_s, "t_s": t_s,
        "rho_P": rho_P, "rho_bounce": rho_bounce, "H_bounce": H_bounce,
        "rho_dm0": rho_dm0, "n_Ms_0": n_Ms_0,
        "N_efolds_tot": N_efolds_tot, "a_bounce": a_bounce,
        "f_reliquia_bounce": f_reliquia_bounce,
        "a_nuc_min": a_nuc_min,
        "N_efolds_post_nuc": N_efolds_post_nuc,
        "N_efolds_inf": N_efolds_inf,
    }

# ==============================================================================
# PARTE B: DINÁMICA H_TDE(z) Y CRECIMIENTO LINEAL DE ESTRUCTURAS f*sigma_8(z)
# ==============================================================================
def E_TDE(z):
    if z == 0.0:
        return 1.0
    E = np.sqrt(OMEGA_R * (1.0 + z)**4 + OMEGA_M * (1.0 + z)**3 + OMEGA_L0)
    for _ in range(30):
        nt_z = NT0 - np.log(E) / LN_ALPHA_INV
        omega_L_z = np.log(nt_z) / LN_ALPHA_INV
        E = np.sqrt(OMEGA_R * (1.0 + z)**4 + OMEGA_M * (1.0 + z)**3 + omega_L_z)
    return E

def E_LCDM(z):
    return np.sqrt(OMEGA_R * (1.0 + z)**4 + OMEGA_M * (1.0 + z)**3 + OMEGA_L0)

def obtener_sigma8_0_camb():
    """Calcula sigma_8(z=0) exacto en CAMB bajo calibración 1a (TDE PPF vs LCDM)."""
    a_grid = np.logspace(-6, 0, 4000)
    z_grid = (1.0 / a_grid) - 1.0
    omL_arr = np.array([np.log(NT0 - np.log(E_TDE(z)) / LN_ALPHA_INV) / LN_ALPHA_INV for z in z_grid])
    w_eff_arr = -1.0 - (1.0 / 3.0) * np.gradient(np.log(omL_arr), np.log(a_grid))

    sig8_vals = {}
    for label, usar_tde in [("LCDM", False), ("TDE", True)]:
        pars = camb.CAMBparams()
        pars.set_cosmology(H0=H0, ombh2=OMEGA_B_H2, omch2=OMEGA_C_H2, mnu=0.0, omk=0.0, tau=TAU_REIO, TCMB=T_CMB, nnu=N_EFF)
        pars.InitPower.set_params(As=A_S, ns=N_S, pivot_scalar=K_PIVOT)
        pars.set_matter_power(redshifts=[0.0], kmax=2.0)
        if usar_tde:
            de = DarkEnergyPPF()
            de.set_w_a_table(a_grid, w_eff_arr)
            de.cs2 = 1.0
            pars.DarkEnergy = de
        res = camb.get_results(pars)
        sig8_vals[label] = float(res.get_sigma8_0())
    return sig8_vals["LCDM"], sig8_vals["TDE"]

def resolver_crecimiento_lineal(model="TDE"):
    """Integra d^2 delta / d(ln a)^2 + (2 + d ln H / d ln a) d delta / d(ln a) - 1.5 Omega_m(a) delta = 0."""
    E_fn = E_TDE if model == "TDE" else E_LCDM

    def dlnE_dlna(lna):
        eps = 1e-5
        a_p, a_m = np.exp(lna + eps), np.exp(lna - eps)
        Ep = E_fn(1.0 / a_p - 1.0)
        Em = E_fn(1.0 / a_m - 1.0)
        return (np.log(Ep) - np.log(Em)) / (2.0 * eps)

    def rhs(lna, y):
        delta, ddelta = y
        a = np.exp(lna)
        z = (1.0 / a) - 1.0
        E = E_fn(z)
        om_m_a = (OMEGA_M * (a ** -3)) / (E ** 2)
        d2delta = -(2.0 + dlnE_dlna(lna)) * ddelta + 1.5 * om_m_a * delta
        return [ddelta, d2delta]

    lna_ini = np.log(1e-3)  # z_ini = 999 (inicio de dominación de materia)
    lna_eval = np.linspace(lna_ini, 0.0, 5000)
    sol = solve_ivp(rhs, [lna_ini, 0.0], [1e-3, 1e-3], t_eval=lna_eval, rtol=1e-11, atol=1e-13)

    a_arr = np.exp(sol.t)
    z_arr = (1.0 / a_arr) - 1.0
    D_arr = sol.y[0] / sol.y[0, -1]          # Factor de crecimiento normalizado D(z=0) = 1
    f_arr = sol.y[1] / sol.y[0]              # Tasa de crecimiento f(z) = d ln D / d ln a
    return z_arr[::-1], D_arr[::-1], f_arr[::-1]

# Compilación observacional estándar RSD (14 mediciones independientes de f*sigma_8(z))
DATOS_RSD = [
    ("6dFGS",         0.067, 0.423, 0.055),
    ("SDSS MGS",      0.150, 0.490, 0.145),
    ("2MTF",          0.020, 0.314, 0.048),
    ("BOSS DR12 z1",  0.380, 0.497, 0.045),
    ("BOSS DR12 z2",  0.510, 0.458, 0.038),
    ("BOSS DR12 z3",  0.610, 0.436, 0.034),
    ("WiggleZ z1",    0.440, 0.413, 0.080),
    ("WiggleZ z2",    0.600, 0.390, 0.063),
    ("WiggleZ z3",    0.730, 0.437, 0.072),
    ("VIPERS PDR-2",  0.600, 0.550, 0.120),
    ("VIPERS PDR-2",  0.860, 0.400, 0.110),
    ("eBOSS LRG",     0.698, 0.473, 0.041),
    ("eBOSS ELG",     0.845, 0.415, 0.105),
    ("eBOSS QSO",     1.480, 0.462, 0.045),
]

def ejecutar_test6():
    st = analizar_rebote_stoney()
    sig8_l0, sig8_t0 = obtener_sigma8_0_camb()
    z_l, D_l, f_l = resolver_crecimiento_lineal("LCDM")
    z_t, D_t, f_t = resolver_crecimiento_lineal("TDE")

    print("=" * 98)
    print(" TEST 6A: FRONTERA DE REBOTE NO SINGULAR EN STONEY (n_b = 0.5) Y REMANENTES M_s")
    print(f" Dilución total desde n_b=0.5 (a^-3)       : {st['a_bounce']**-3:.4e} (exige nucleación post-inflacionaria)")
    print(f" Escala mínima nucleación M_s (f_rel <= 1) : a_nuc >= {st['a_nuc_min']:.4e} (N_post <= {st['N_efolds_post_nuc']:.2f} e-folds; N_inf >= {st['N_efolds_inf']:.2f})")
    print("=" * 98)
    print(f" Masa de Stoney (M_s = sqrt(alpha)*M_P)     : {st['M_s']:.6e} kg")
    print(f" Longitud de Stoney (L_s = sqrt(alpha)*L_P) : {st['L_s']:.6e} m")
    print(f" Tiempo de Stoney (t_s = sqrt(alpha)*t_P)   : {st['t_s']:.6e} s")
    print(f" Densidad crítica de rebote (rho_bounce)    : {st['rho_bounce']:.6e} kg/m^3 ({ALPHA_INV:.3f} * rho_Planck)")
    print(f" Tasa Hubble máxima en el rebote (H_bounce) : {st['H_bounce']:.6e} s^-1 (curvatura finita)")
    print(f" e-folds causales totales (n_t: 0.5->28.51) : {st['N_efolds_tot']:.4f} (a_bounce = {st['a_bounce']:.4e})")
    print(f" Densidad actual materia oscura (Omega_DM,0): {OMEGA_DM:.6f} ({st['rho_dm0']:.4e} kg/m^3)")
    print(f" Concentración actual de remanentes M_s     : {st['n_Ms_0']:.4e} partículas/m^3")
    print(f" Fracción reliquia requerida en el rebote   : {st['f_reliquia_bounce']:.4e} (a^-3 dilución exacta)")

    print("\n" + "=" * 98)
    print(" TEST 6B: CRECIMIENTO LINEAL DE ESTRUCTURAS f*sigma_8(z) vs. 14 MEDICIONES RSD (k = 0)")
    print("=" * 98)
    print(f" Normalización CAMB (z=0): sigma_8(LCDM 1a) = {sig8_l0:.6f} | sigma_8(TDE PPF) = {sig8_t0:.6f}")
    print("-" * 98)
    print(f" {'Cartografiado':<14} | {'z':>6} | {'fsig8 Obs':>10} | {'Sigma':>7} | {'LCDM (1a)':>10} | {'TDE':>10} | {'Pull TDE':>9}")
    print("-" * 98)

    chi2_l, chi2_t = 0.0, 0.0
    for nombre, z_obs, val_obs, err_obs in DATOS_RSD:
        fs8_l = float(np.interp(z_obs, z_l, f_l * D_l * sig8_l0))
        fs8_t = float(np.interp(z_obs, z_t, f_t * D_t * sig8_t0))
        chi2_l += ((fs8_l - val_obs) / err_obs) ** 2
        chi2_t += ((fs8_t - val_obs) / err_obs) ** 2
        pull = (fs8_t - val_obs) / err_obs
        print(f" {nombre:<14} | {z_obs:6.3f} | {val_obs:10.4f} | {err_obs:7.4f} | {fs8_l:10.4f} | {fs8_t:10.4f} | {pull:+8.3f}s")

    print("-" * 98)
    print(f" chi^2_RSD (N = 14, k = 0) Fondo LCDM (1a) : {chi2_l:.4f} (chi^2/dof = {chi2_l/14.0:.4f})")
    print(f" chi^2_RSD (N = 14, k = 0) Dinámica TDE    : {chi2_t:.4f} (chi^2/dof = {chi2_t/14.0:.4f}, Delta chi^2 = {chi2_t - chi2_l:+.4f})")
    print("=" * 98)

if __name__ == "__main__":
    ejecutar_test6()