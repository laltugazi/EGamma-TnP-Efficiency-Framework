# R9–|η| Tag-and-Probe Reweighting (`reweight_rdf.py`)

Applies the 2D `R9_vs_eta` reweighting histogram to a Tag-and-Probe ROOT ntuple using multi-threaded `ROOT.RDataFrame` (`ROOT.EnableImplicitMT()`) and JIT-compiled C++ bin lookup. Produces a new ROOT file containing all original branches plus a `weight_new` branch.

## Prerequisites

* ROOT 6 with PyROOT enabled (e.g., via CMSSW `cmsenv` or an LCG release on `lxplus` / HTCondor)
* Standard Python libraries: `argparse`, `os`
* Valid grid proxy (`voms-proxy-init --voms cms`) if streaming inputs from `/eos/cms/` via XRootD

## Input Requirements

* **Input Tag-and-Probe file (`-i`):** A `.root` file containing the TTree `PhotonToRECO/fitter_tree` with branches `probe_r9` and `probe_eta` (and optionally `weight`).
* **Weight file (`-w`):** A `.root` file containing the 2D histogram named `R9_vs_eta` (produced by `R9Eta_ratio_root.py`).

## Command-Line Arguments

| Flag | Required | Default | Description |
| :--- | :--- | :--- | :--- |
| `-i`, `--input` | Yes | — | Path to the input Tag-and-Probe `.root` file. Paths starting with `/eos/cms/` are automatically streamed via `root://eoscms.cern.ch/`. |
| `-w`, `--weight` | No | `../data/r9_eta_weights.root` | Path to the ROOT file containing the `R9_vs_eta` 2D histogram. |

## How to Run

```bash
python3 reweight_rdf.py \
  -i /path/to/your_tnp_input.root \
  -w /path/to/2024Lowmass_R9_vs_eta_ratio_mvaID0p9_final.root
```

## Weighting Logic & Output

* If a `weight` branch exists in the input tree, the script defines:
  ```cpp
  weight_new = get_mva_weight(probe_r9, probe_eta) * weight
  ```
* If no `weight` branch exists, it sets `weight_new = get_mva_weight(probe_r9, probe_eta)`.
* **Output file:** Saved in the same directory as `--input` with the filename `<input_stem>mva0p9_EtaR9Reweighted.root`, containing the TTree `fitter_tree` with all original columns plus `weight_new`.