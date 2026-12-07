#!/usr/bin/env python3
"""
TEST 2 DEFINITIVO — Teoría de Disipación Escalar (TDE) vs. ΛCDM (DESI DR2 BAO)
Autor: Álex Pavón
Repositorio: https://github.com

Archivos oficiales DESI DR2 utilizados (CobayaSampler/bao_data -> desi_bao_dr2):
  - Vector de medias (13 observables BAO): desi_gaussian_bao_ALL_GCcomb_mean.txt
  - Matriz de covarianza (13x13):         desi_gaussian_bao_ALL_GCcomb_cov.txt

Nota técnica sobre T_CMB en CAMB:
  En todas las filas evaluadas en CAMB se mantiene explícita la temperatura
  radiativa de entrada predeterminada TCMB = 2.7255 K para el cálculo del
  horizonte sonoro r_d. En la fila 1b («Sensibilidad a la calibración con Fixsen»),
  el anclaje en T_Fixsen = 2.72548 K fija el exponente n_{t,0} = 28.511433,
  determinando H0 = 68.146 km/s/Mpc y Omega_m = 0.31899.
"""

import os
import urllib.request
import numpy as np
import camb

BASE_URL = "https://githubusercontent.com"
ARCHIVO_MEAN = "desi_gaussian_bao_ALL_GCcomb_mean.txt"
ARCHIVO_COV = "desi_gaussian_bao_ALL_GCcomb_cov.txt"
TCMB_CAMB = 2.7255  # Temperatura de entrada predeterminada en CAMB [K]


def obtener_datos_desi_dr2():
    for fname in (ARCHIVO_MEAN, ARCHIVO_COV):
        if not os.path.exists(fname):
            urllib.request.urlretrieve(BASE_URL + fname, fname)

    z_list, val_list, tipo_list = [], [], []
    with open(ARCHIVO_MEAN, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split()
            z_list.append(float(parts[0]))
            val_list.append(float(parts[1]))
            tipo_list.append(parts[2])

    cov = np.loadtxt(ARCHIVO_COV)
    inv_cov = np.linalg.inv(cov)
    return np.array(z_list), np.array(val_list), tipo_list, cov, inv_cov


def evaluar_modelo_camb(nombre, H0, ombh2, omch2, mnu, z_arr, obs_arr, tipos, inv_cov):
    pars = camb.CAMBparams()
    pars.set_cosmology(
        H0=H0,
        ombh2=ombh2,
        omch2=omch2,
        mnu=mnu,
        omk=0.0,
        tau=0.0544,
        TCMB=TCMB_CAMB
    )
    pars.Recomb.recombination_model = "RECFAST"
    pars.InitPower.set_params(As=2.1e-9, ns=0.9649)
    pars.set_matter_power(redshifts=[0.0], kmax=2.0)

    results = camb.get_results(pars)
    derived = results.get_derived_params()
    rd = derived["rdrag"]
    c_kms = 299792.458

    pred = np.zeros_like(obs_arr)
    for i, (z, tipo) in enumerate(zip(z_arr, tipos)):
        DM = results.comoving_radial_distance(z)
        Hz = results.hubble_parameter(z)
        DH = c_kms / Hz
        DV = (z * (DM ** 2) * DH) ** (1.0 / 3.0)

        if tipo == "DV_over_rs":
            pred[i] = DV / rd
        elif tipo == "DM_over_rs":
            pred[i] = DM / rd
        elif tipo == "DH_over_rs":
            pred[i] = DH / rd
        else:
            raise ValueError(f"Tipo de observable DESI desconocido: {tipo}")

    diff = obs_arr - pred
    chi2 = float(diff.T @ inv_cov @ diff)

    h = H0 / 100.0
    Omega_m = (ombh2 + omch2 + (mnu / 93.14)) / (h ** 2)

    return {
        "nombre": nombre,
        "H0": H0,
        "ombh2": ombh2,
        "mnu": mnu,
        "Omega_m": Omega_m,
        "rd": rd,
        "chi2": chi2,
        "pred": pred,
        "diff": diff
    }


def imprimir_detalle_tde(titulo, z_arr, tipos, obs_arr, res):
    print(f"\n{titulo} (H0 = {res['H0']:.3f} km/s/Mpc, r_d = {res['rd']:.2f} Mpc, χ² = {res['chi2']:.2f}):")
    print(f"{'z_eff':>7} | {'Observable':<12} | {'DESI DR2':>10} | {'Predicho':>10} | {'Residuo':>10}")
    print("-" * 60)
    for z, t, o, p, d in zip(z_arr, tipos, obs_arr, res["pred"], res["diff"]):
        print(f"{z:>7.3f} | {t:<12} | {o:>10.4f} | {p:>10.4f} | {d:>+10.4f}")


def main():
    z_arr, obs_arr, tipos, cov, inv_cov = obtener_datos_desi_dr2()
    print("=" * 94)
    print(f"CONTRASTE BAO DESI DR2 (N = {len(obs_arr)}) — CAMB {camb.__version__} (RECFAST, TCMB = {TCMB_CAMB} K)")
    print(f"Vector de medias: {ARCHIVO_MEAN} | Matriz de covarianza: {ARCHIVO_COV} ({cov.shape[0]}x{cov.shape[1]})")
    print("=" * 94)

    # 1a. Configuración TDE adoptada (n_t,0 = 28.509830 -> H0 = 68.686, Omega_m = 0.31900, mnu = 0)
    H0_tde = 68.686
    ombh2_tde = 0.02220
    omch2_tde = 0.31900 * ((H0_tde / 100.0) ** 2) - ombh2_tde

    # 1b. Sensibilidad a la calibración con Fixsen (n_t,0 = 28.511433 -> H0 = 68.146, Omega_m = 0.31899, mnu = 0)
    H0_tde_fixsen = 68.146
    omch2_tde_fixsen = 0.31899 * ((H0_tde_fixsen / 100.0) ** 2) - ombh2_tde

    modelos = [
        ("1a. TDE (Configuración adoptada)", H0_tde, ombh2_tde, omch2_tde, 0.00),
        ("1b. TDE (Sensibilidad calibración Fixsen)", H0_tde_fixsen, ombh2_tde, omch2_tde_fixsen, 0.00),
        ("2a. ΛCDM DESI+BBN (Centrales publicados)", 68.510, 0.02218, 0.11730, 0.06),
        ("2b. ΛCDM DESI+BBN (Punto de referencia)", 68.530, 0.02218, 0.11710, 0.06),
        ("3.  ΛCDM Planck 2018 (Fijado desde CMB)", 67.360, 0.02237, 0.12000, 0.06),
    ]

    resultados = []
    for nombre, H0, ombh2, omch2, mnu in modelos:
        res = evaluar_modelo_camb(nombre, H0, ombh2, omch2, mnu, z_arr, obs_arr, tipos, inv_cov)
        resultados.append(res)

    print(f"{'Modelo':<42} | {'H0':>7} | {'Ωb h²':>7} | {'Σmν':>5} | {'Ωm':>7} | {'r_d [Mpc]':>9} | {'χ²_BAO':>7}")
    print("-" * 94)
    for r in resultados:
        print(f"{r['nombre']:<42} | {r['H0']:>7.3f} | {r['ombh2']:>7.5f} | {r['mnu']:>5.2f} | {r['Omega_m']:>7.5f} | {r['rd']:>9.2f} | {r['chi2']:>7.2f}")

    imprimir_detalle_tde("Detalle 1a — TDE (Configuración adoptada)", z_arr, tipos, obs_arr, resultados[0])
    imprimir_detalle_tde("Detalle 1b — TDE (Sensibilidad a la calibración con Fixsen)", z_arr, tipos, obs_arr, resultados[1])
    print("=" * 94)


if __name__ == "__main__":
    main()
