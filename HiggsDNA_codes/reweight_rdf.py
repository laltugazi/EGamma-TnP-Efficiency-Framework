import ROOT
import argparse
import os

def main(options):
    # 1. Enable pure C++ Multi-Threading (Scales automatically with Condor CPUs)
    ROOT.EnableImplicitMT()

    # 2. Inject the C++ logic directly into the ROOT interpreter
    # This completely eliminates the Python loop latency
    ROOT.gInterpreter.Declare("""
    #include <TFile.h>
    #include <TH2F.h>
    #include <cmath>

    TH2F* h_weight = nullptr;

    void load_histogram(const char* filepath) {
        TFile* f = TFile::Open(filepath, "READ");
        h_weight = (TH2F*)f->Get("R9_vs_eta");
        h_weight->SetDirectory(0); // Detach from file memory
        f->Close();
    }

    float get_mva_weight(float r9, float eta) {
        if (!h_weight) return 1.0;
        int bin = h_weight->FindBin(r9, std::abs(eta));
        return h_weight->GetBinContent(bin);
    }
    """)

    # Load the histogram into C++ memory once
    ROOT.load_histogram(options.weight)

    # 3. Setup XRootD streaming for EOS stability
    input_path = options.input
    if input_path.startswith("/eos/cms/"):
        input_path = "root://eoscms.cern.ch/" + input_path

    print(f"Processing massive dataset via pure C++ RDataFrame: {input_path}")

    # 4. Initialize RDataFrame
    df = ROOT.RDataFrame("PhotonToRECO/fitter_tree", input_path)

    # 5. Check if MC weight exists and mathematically Define the new branch
    cols = df.GetColumnNames()
    if "weight" in cols:
        df = df.Define("weight_new", "get_mva_weight(probe_r9, probe_eta) * weight")
    else:
        df = df.Define("weight_new", "get_mva_weight(probe_r9, probe_eta)")

    # 6. Generate output name (matching your classic script structure)
    outFile_name = options.input.split("/")[-1].split(".root")[0] + "mva0p9_EtaR9Reweighted.root"
    out_dir = os.path.dirname(options.input)
    outFile = os.path.join(out_dir, outFile_name) if out_dir else outFile_name

    print("Snapshotting reweighted tree to disk... (Running multi-threaded)")
    
    # 7. Snapshot saves ALL original branches + the newly defined 'weight_new'
    df.Snapshot("fitter_tree", outFile)
    
    print(f"SUCCESS! Ultra-fast reweighting complete: {outFile}")

if __name__ == "__main__":  
    parser = argparse.ArgumentParser()
    parser.add_argument("-w", "--weight", default="../data/r9_eta_weights.root")
    parser.add_argument("-i", "--input", required=True)
    options = parser.parse_args()
    main(options)
