import os
import json
import argparse
import logging
from pathlib import Path
from typing import Tuple, Dict, Any

import numpy as np
import pandas as pd

# ---------------------------------------------------------
# IMPORT FROM YOUR MODULAR FILES
# ---------------------------------------------------------
from cms_plotting import setTDRStyle, update_lumi
from plot_tools import plot_graph

# ==========================================
# 1. SETUP LOGGER
# ==========================================
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s", datefmt="%H:%M:%S")
logger = logging.getLogger(__name__)

# ==========================================
# 2. FILE I/O HELPERS
# ==========================================
def append_to_summary_txt(output_path: Path, source_path: Path, prefix: str, sf_arr: np.ndarray, err_arr: np.ndarray) -> None:
    parts = source_path.parts
    combined_name = "_".join(list(parts[-4:-1]) + [source_path.stem])
    try:
        sf_str = np.array2string(sf_arr, precision=6, separator=',')
        err_str = np.array2string(err_arr, precision=6, separator=',')
    except Exception as e:
        logger.error(f"Failed to format arrays for {combined_name}: {e}")
        return
    with output_path.open("a", encoding="utf-8") as f:
        f.write(f"Input file: {combined_name} ({prefix})\nSF: {sf_str}\nError: {err_str}\n\n")

# ==========================================
# 3. CORE MATH ENGINE
# ==========================================
def compute_uncertainties(df: pd.DataFrame, method: str) -> Tuple[pd.DataFrame, np.ndarray, Any, np.ndarray]:
    eff_data_nom, err_data_nom = df[0].values, df[1].values
    eff_mc_nom, err_mc_nom     = df[2].values, df[3].values
    eff_altbkg, eff_altsig     = df[4].values, df[5].values
    eff_altsigbkg              = df[6].values
    eff_data_etar9, eff_mc_etar9 = df[7].values, df[9].values

    sf_nom       = eff_data_nom / eff_mc_nom
    sf_altbkg    = eff_altbkg / eff_mc_nom
    sf_altsig    = eff_altsig / eff_mc_nom
    sf_altsigbkg = eff_altsigbkg / eff_mc_nom
    sf_etar9     = eff_data_etar9 / eff_mc_etar9

    delta_stat = err_data_nom / eff_mc_nom
    delta_mc   = (eff_data_nom * err_mc_nom) / np.square(eff_mc_nom)
    delta_stat_total = np.sqrt(np.square(delta_stat) + np.square(delta_mc))

    if method == "standard":
        delta_bkg   = np.abs(sf_altbkg - sf_nom)
        delta_sig   = np.abs(sf_altsig - sf_nom)
        delta_etar9 = np.abs(sf_etar9 - sf_nom)

        total_err = np.sqrt(np.square(delta_bkg) + np.square(delta_sig) + np.square(delta_etar9) + np.square(delta_stat) + np.square(delta_mc))

        matrix_data = np.column_stack((delta_stat_total,delta_bkg, delta_sig, delta_etar9, total_err))
        headers = ['Delta_stat','Delta_AltBkg', 'Delta_AltSig', 'Delta_EtaR9', 'Total_Error']
        return pd.DataFrame(matrix_data, columns=headers).round(6), sf_nom, None, total_err

    elif method == "rms":
        sf_central = (sf_nom + sf_altbkg + sf_altsig + sf_altsigbkg) / 4.0
        var_nom       = sf_nom - sf_central
        var_altbkg    = sf_altbkg - sf_central
        var_altsig    = sf_altsig - sf_central
        var_altsigbkg = sf_altsigbkg - sf_central

        rms = np.sqrt((np.square(var_nom) + np.square(var_altbkg) + np.square(var_altsig) + np.square(var_altsigbkg)) / 3.0)
        delta_sf = rms / np.sqrt(4.0)
        delta_sf_etar9 = sf_central - sf_etar9

        total_err = np.sqrt(np.square(delta_sf) + np.square(delta_sf_etar9) + np.square(delta_stat) + np.square(delta_mc))

        matrix_data = np.column_stack((delta_stat_total,var_nom, var_altbkg, var_altsig, var_altsigbkg, delta_sf, delta_sf_etar9, total_err))
        headers = ['Delta_stat','Var_Nom', 'Var_AltBkg', 'Var_AltSig', 'Var_AltSigBkg', 'deltaSF_RMS', 'deltaSF_EtaR9', 'Total_Error']
        return pd.DataFrame(matrix_data, columns=headers).round(6), sf_nom, sf_central, total_err

# ==========================================
# 4. MAIN ORCHESTRATION
# ==========================================
def main():
    parser = argparse.ArgumentParser(description="Master SF script: Calculates and Plots in one go.")
    parser.add_argument("--method", type=str, choices=["standard", "rms"], required=True, help="Choose uncertainty logic.")
    # NEW ARGUMENT: Allows user to choose which SF gets saved and plotted
    parser.add_argument("--baseline", type=str, choices=["central", "nominal"], default="central", 
                        help="Choose which SF baseline to plot and save (Only used with --method rms). Default is central.")
    parser.add_argument("--config", type=str, default="config.json")
    args = parser.parse_args()

    setTDRStyle()
    config_path = Path(args.config)
    
    if not config_path.exists():
        logger.critical(f"Config file not found.")
        return

    with config_path.open("r") as f:
        config = json.load(f)

    out_dir = Path(config.get("output_dir", "./"))
    out_dir.mkdir(parents=True, exist_ok=True)
    
    update_lumi(config.get("luminosity", "20.1 fb^{-1}"), config.get("energy", "13.6 TeV"))
    plot_limits = config.get("plot_limits", {})

    logger.info(f"=== Starting Master Analysis | Mode: {args.method.upper()} | Baseline: {args.baseline.upper()} ===")

    for cat_name, cat_data in config.get("categories", {}).items():
        input_file = out_dir / cat_data.get("merged_filename", f"{cat_name}.txt")
        if not input_file.exists(): continue
            
        logger.info(f"Processing: {cat_name}")
        df_raw = pd.read_csv(input_file, header=None)
        
        df_syst, sf_nom, sf_cen, total_err = compute_uncertainties(df_raw, args.method)
        
        # Save the detailed CSV spreadsheet for both methods
        df_syst.to_csv(out_dir / f"{cat_name}_{args.method}_uncertainties.csv", index=False)

        # Output Selection Logic
        if args.method == "standard":
            # Standard always uses Nominal
            append_to_summary_txt(out_dir / f"standard_sf_results.txt", input_file, "Standard_Nominal", sf_nom, total_err)
            plot_graph("sf", cat_name, out_dir, cat_data["PT_bins"], cat_data["R9_label"], [sf_nom], [total_err], plot_limits, "standard_nominal")
            
        elif args.method == "rms":
            # Check user preference for RMS output
            if args.baseline == "central":
                append_to_summary_txt(out_dir / f"rms_central_results.txt", input_file, "RMS_Central", sf_cen, total_err)
                plot_graph("sf", cat_name, out_dir, cat_data["PT_bins"], cat_data["R9_label"], [sf_cen], [total_err], plot_limits, "rms_central")
            elif args.baseline == "nominal":
                append_to_summary_txt(out_dir / f"rms_nominal_results.txt", input_file, "RMS_Nominal", sf_nom, total_err)
                plot_graph("sf", cat_name, out_dir, cat_data["PT_bins"], cat_data["R9_label"], [sf_nom], [total_err], plot_limits, "rms_nominal")

        # Always plot raw efficiencies
        eff_vals, eff_errs = [df_raw[0].values, df_raw[2].values], [df_raw[1].values, df_raw[3].values]
        plot_graph("eff", cat_name, out_dir, cat_data["PT_bins"], cat_data["R9_label"], eff_vals, eff_errs, plot_limits, args.method)

    logger.info("=== Pipeline Complete! ===")

if __name__ == "__main__":
    main()
