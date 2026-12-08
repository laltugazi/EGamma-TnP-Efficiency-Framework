# R9 vs. |η| Ratio Generator (`R9Eta_ratio_root.py`)

Computes the 2D normalized density ratio (`GGH / DY`) in photon $R_9$ vs. $|\eta|$ from HiggsDNA ROOT outputs, exports the ratio histogram (`R9_vs_eta`) to a ROOT file for downstream Tag-and-Probe reweighting, and saves a 3-panel diagnostic plot.

## Prerequisites

* Python 3 (tested on CERN `lxplus` with headless plotting via the `Agg` backend)
* Required Python packages:
  ```bash
  pip install uproot awkward numpy hist matplotlib
  ```
* Read access to the input EOS directories and write access to the target EOS output directory (valid Kerberos/VOMS credentials if running on `lxplus`).

## Input Requirements

The script expects `.root` files containing a TTree named `Variables_Distribution` with the following branches:
* `pt`, `eta`, `r9`
* `totWeight`
* `is_from_Z` (boolean filter: only events with `is_from_Z == True` are used)
* `pdgId`

## Configuration

`R9Eta_ratio_root.py` does not take command-line arguments. Before running, update these variables in the script to match your paths and sample limits:

| Variable | Current Value | Purpose |
| :--- | :--- | :--- |
| `dy_dir` | `/eos/cms/.../EtaR9/DY_low_reweight/` | Directory of DY `.root` files |
| `ggh_dir` | `/eos/cms/.../EtaR9/GGH_low_reweight/` | Directory of GGH `.root` files |
| `tree_name` | `"Variables_Distribution"` | Input TTree name |
| `num_dy_files_to_read` | `100` | Max DY files to load (`None` = all files) |
| `num_ggh_files_to_read` | `25` | Max GGH files to load (`None` = all files) |
| `output_root_path` | `/eos/user/.../2024Lowmass_R9_vs_eta_ratio_mvaID0p9_final.root` | Output ROOT file path |
| `output_plot_path` | `"EtaR9_Ratio_Plot_2024LowMassmvaID0p9.png"` | Output PNG plot filename (saved in current directory) |

## How to Run

```bash
python3 R9Eta_ratio_root.py
```

## Outputs

1. **ROOT weight file** (`output_root_path`): Contains a 2D histogram (`TH2D`) named `R9_vs_eta` storing the normalized density ratio `GGH / DY` (`NaN` and `Inf` bins are set to `1`).
2. **Diagnostic plot** (`EtaR9_Ratio_Plot_2024LowMassmvaID0p9.png`): A 3-panel figure saved in the current working directory showing the GGH distribution, DYJetsToEE distribution, and the resulting $R_9$–$|\eta|$ ratio.