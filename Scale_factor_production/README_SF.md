A modular Python and PyROOT framework for merging Tag-and-Probe (TnP) photon efficiency outputs, computing Data/MC scale factors (SFs) with statistical and systematic uncertainties, and generating CMS TDR-formatted plots.

## Repository Structure

```text
.
├── merge_eff_advanced.py   # Merges nominal and Eta/R9-reweighted TnP efficiency files & updates PT_bins
├── master_sf_analyzer.py   # Computes SFs, systematic breakdown CSVs, summary files, and triggers plotting
├── plot_tools.py           # PyROOT TGraphErrors plotting routines for efficiencies and SFs
├── cms_plotting.py         # CMS TDR style and dynamic CMS_lumi banner macros
├── config.json             # Configuration for 2024 Low-Mass Preselection SFs
└── configmva.json          # Configuration for 2024 Low-Mass MVA ID SFs
```

## Prerequisites

- **Python 3**
- **ROOT / PyROOT**
- **NumPy** (`numpy`)
- **Pandas** (`pandas`)


## Configuration

All input paths, output directories, luminosity/energy labels, plot axis limits, and photon categories (`EBHR9`, `EBLR9`, `EEHR9`, `EELR9`) are controlled via JSON:

Key fields in each config file:
- `output_dir`: Directory where merged `.txt` files, uncertainty `.csv` tables, summary `.txt` files, and plots will be saved.
- `luminosity` & `energy`: Dynamically passed to `cms_plotting.update_lumi` for the CMS plot header.
- `categories.<CAT>.files`:
  - `files[0]`: Nominal + alternative signal/background fit efficiency file.
  - `files[1]`: $\eta$/$R_9$-reweighted efficiency file.
- `categories.<CAT>.PT_bins`: Automatically extracted from `files[0]` (capped at `200.0` GeV) and updated in-place by `merge_eff_advanced.py`.

## How to Run

The pipeline runs in **two steps**:
1. Merge the TnP efficiency files using `merge_eff_advanced.py`.
2. Compute scale factors, uncertainties, and plots using `master_sf_analyzer.py`.

> **Important:** Always keep `--mode` in `merge_eff_advanced.py` matched with `--method` in `master_sf_analyzer.py` (`standard` with `standard`, or `rms` with `rms`).

### 1. 2024 Low-Mass Preselection (`standard` method)

```bash
# Step 1: Merge efficiency files for all categories and auto-update PT_bins in config.json
python3 merge_eff_advanced.py all --mode standard --config config.json

# Step 2: Calculate SFs, uncertainty breakdowns, and generate CMS TDR plots
python3 master_sf_analyzer.py --method standard --config config.json
```

### 2. 2024 Low-Mass MVA ID (`standard` method)

```bash
# Step 1: Merge efficiency files for all categories and auto-update PT_bins in configmva.json
python3 merge_eff_advanced.py all --mode standard --config configmva.json

# Step 2: Calculate SFs, uncertainty breakdowns, and generate CMS TDR plots
python3 master_sf_analyzer.py --method standard --config configmva.json
```

### 3. Running a Single Category

To merge only one specific category (e.g., `EBHR9`) instead of `all`:

```bash
python3 merge_eff_advanced.py EBHR9 --mode standard --config config.json
```

### 4. Optional: RMS Uncertainty Mode

If your `files[0]` input includes the combined alternative signal+background fit (`AltSigBkg`, 7 trailing columns), you can run in RMS mode:

```bash
# Step 1: Merge efficiency files in RMS mode
python3 merge_eff_advanced.py all --mode rms --config config.json

# Step 2a: Compute SFs using the 4-fit mean as the central baseline (default)
python3 master_sf_analyzer.py --method rms --baseline central --config config.json

# Step 2b: Compute SFs keeping the nominal fit as the central baseline
python3 master_sf_analyzer.py --method rms --baseline nominal --config config.json
```

## Uncertainty Methodology

### Standard Mode (`--method standard`)
Uses the nominal Data/MC scale factor $\text{SF}_{\text{nom}} = \varepsilon_{\text{data}} / \varepsilon_{\text{MC}}$ and combines uncertainties in quadrature:
- **Statistical (`Delta_stat`)**: Data and MC statistical uncertainties propagated to the ratio.
- **Alternative Background (`Delta_AltBkg`)**: $|\text{SF}_{\text{altBkg}} - \text{SF}_{\text{nom}}|$.
- **Alternative Signal (`Delta_AltSig`)**: $|\text{SF}_{\text{altSig}} - \text{SF}_{\text{nom}}|$.
- **$\eta$/$R_9$ Reweighting (`Delta_EtaR9`)**: $|\text{SF}_{\eta R_9} - \text{SF}_{\text{nom}}|$.

### RMS Mode (`--method rms`)
Computes the mean $\text{SF}_{\text{central}}$ across the four fit variations (`Nom`, `AltBkg`, `AltSig`, `AltSigBkg`), evaluates the RMS spread scaled by $1/\sqrt{4}$, and combines it in quadrature with statistical uncertainties and $|\text{SF}_{\text{central}} - \text{SF}_{\eta R_9}|$.

## Outputs

All outputs are written to the `output_dir` specified in your config file:

- `<CAT>.txt`: 13-column merged efficiency file consumed by `master_sf_analyzer.py`.
- `category_bins.txt`: Log of the extracted $p_T$ bin edges per category.
- `<CAT>_<method>_uncertainties.csv`: Per-bin breakdown of statistical, systematic, and total uncertainties.
- `standard_sf_results.txt` (or `rms_central_results.txt` / `rms_nominal_results.txt`): Summary of final SF and total error arrays per category.
- `<CAT>_<suffix>_sf.{png,pdf}`: CMS Preliminary scale factor plots.
- `<CAT>_<method>_eff.{png,pdf}`: CMS Preliminary Data vs. MC efficiency plots.
