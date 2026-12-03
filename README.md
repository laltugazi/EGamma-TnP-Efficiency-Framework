# EGamma TnP Efficiency Framework for CMS H→γγ

A ROOT- and RooFit-based Tag-and-Probe (TnP) framework for measuring photon preselection and photon IDMVA efficiencies in the CMS H→γγ analysis.

## 1. Installation and Setup

### Requirements

- CMSSW environment
- ROOT with RooFit
- Compatible Python and C++ compiler
- GNU Make
- Cython (required only when regenerating the C++ source)

**Tested environment:**
- CMSSW: `CMSSW_10_6_8`
- ROOT: `6.14.09`

### Set up CMSSW

```bash
cmsrel CMSSW_10_6_8
cd CMSSW_10_6_8/src
cmsenv
```

### Clone the repository

```bash
git clone https://github.com/laltugazi/EGamma-TnP-Efficiency-Framework.git
cd EGamma-TnP-Efficiency-Framework
```

### Compile the histogram utility

```bash
make
```

This compiles the Cython-based histogram utility using the existing generated C++ source.

If you modify `libPython/histUtils.pyx` and need to regenerate the C++ source, run:

```bash
make cython-build
```

**Note:** The custom RooFit models in `libCpp/` are compiled and loaded automatically through ROOT ACLiC during execution. No separate manual compilation is required for these files.

Run all commands from the repository's top-level directory.

## 2. Framework Structure and Configuration

The main Python fitter is:

```text
tnpEGM_fitter.py
```

The user interacts with the fitter through the settings file supplied as a command-line argument.

| File / Directory | Description |
|---|---|
| `tnpEGM_fitter.py` | Main fitter script |
| `etc/config/` | Analysis settings and selection definitions |
| `etc/inputs/` | Data and MC sample definitions |
| `libPython/` | Python and Cython utilities |
| `libCpp/` | C++ fitting functions and custom RooFit models |

For the H→γγ analysis, the modified configuration files are:

- **Settings:** `etc/config/settings_Hgg_UL_TnP_200423.py`
- **Input samples:** `etc/inputs/tnpSampleDef_Hgg_TnP.py`

These files define the input samples, selection criteria, binning and fitting configuration. Modify them according to your analysis requirements.

## 3. Tag-and-Probe Workflow

The following commands illustrate the complete workflow for measuring photon preselection efficiency.

**Configuration file:** `etc/config/settings_Hgg_UL_TnP_200423.py`

**Selection flag:** `passingPresel`

### Step 1. Check η–R9 bins

```bash
python tnpEGM_fitter.py etc/config/settings_Hgg_UL_TnP_200423.py --flag passingPresel --checkBins
```

### Step 2. Create binning

```bash
python tnpEGM_fitter.py etc/config/settings_Hgg_UL_TnP_200423.py --flag passingPresel --createBins
```

### Step 3. Create pass/fail histograms

```bash
python tnpEGM_fitter.py etc/config/settings_Hgg_UL_TnP_200423.py --flag passingPresel --createHists
```

### Step 4. Perform nominal fit

```bash
python tnpEGM_fitter.py etc/config/settings_Hgg_UL_TnP_200423.py --flag passingPresel --doFit
```

### Step 5. Alternate signal fit

```bash
python tnpEGM_fitter.py etc/config/settings_Hgg_UL_TnP_200423.py --flag passingPresel --doFit --altSig
```

### Step 6. Alternate background fit

```bash
python tnpEGM_fitter.py etc/config/settings_Hgg_UL_TnP_200423.py --flag passingPresel --doFit --altBkg
```

### Step 7. Summarize results

```bash
python tnpEGM_fitter.py etc/config/settings_Hgg_UL_TnP_200423.py --flag passingPresel --sumUp
```

## 4. Loose Photon IDMVA Efficiency

To measure the loose photon IDMVA efficiency, repeat the same workflow using:

```bash
--flag passingIDMVA
```

For example:

```bash
python tnpEGM_fitter.py etc/config/settings_Hgg_UL_TnP_200423.py --flag passingIDMVA --doFit
```

Replace `passingPresel` with `passingIDMVA` in the other workflow commands as well.

## 5. Additional Options

**Tag photon pT systematic uncertainty:** Modify the additional selection criteria in the settings file and repeat the workflow using the modified configuration.

**Rerun a failed fitting bin:** Use `--iBin` followed by the bin index:

```bash
python tnpEGM_fitter.py etc/config/settings_Hgg_UL_TnP_200423.py --flag passingPresel --doFit --iBin 5
```

Replace `5` with the index of the bin to be refitted.

## 6. Notes

- Run the commands from the repository's top-level directory.
- Ensure that all input Data and MC ROOT files are accessible.
- Perform the histogram production before fitting.
- Run nominal and alternate fits before using `--sumUp`.
- Keep separate configurations and output directories for systematic variations.
- Input ROOT files and analysis outputs are not included in this repository.

## Acknowledgements

This framework is based on an existing CMS EGamma Tag-and-Probe efficiency framework. Please preserve the original authorship, attribution and applicable licensing information when using or modifying the code.