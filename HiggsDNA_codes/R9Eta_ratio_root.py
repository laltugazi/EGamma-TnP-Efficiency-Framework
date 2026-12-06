import glob
import awkward as ak
import uproot
import numpy as np
import hist

# --- lxplus specific plotting setup ---
import matplotlib
matplotlib.use('Agg') # Forces matplotlib to not use any Xwindows backend
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm 

# ==========================================
# 1. Configuration: Set your directories and limits here
# ==========================================
dy_dir = "/eos/cms/store/group/phys_higgs/cmshgg/lgazi/2024_lowmass_final_2/EtaR9/DY_low_reweight/"
ggh_dir = "/eos/cms/store/group/phys_higgs/cmshgg/lgazi/2024_lowmass_final_2/EtaR9/GGH_low_reweight/"
tree_name = "Variables_Distribution"

# Specify how many files you want to read. 
# Set to None if you want to read ALL files in the directory.
num_dy_files_to_read = 100 
num_ggh_files_to_read = 25 

# ==========================================
# 2. Helper Function to grab files
# ==========================================
def get_file_paths(directory, tree, max_files=None):
    """Finds .root files in a directory and formats them for uproot."""
    search_path = f"{directory}/*.root"
    found_files = glob.glob(search_path)
    found_files.sort()
    
    if max_files is not None:
        found_files = found_files[:max_files]
        
    print(f"Found {len(found_files)} files in {directory}")
    return [f"{filepath}:{tree}" for filepath in found_files]

# ==========================================
# 3. Execution
# ==========================================
dy_files = get_file_paths(dy_dir, tree_name, max_files=num_dy_files_to_read)
ggh_files = get_file_paths(ggh_dir, tree_name, max_files=num_ggh_files_to_read)

branches = ["pt", "eta", "r9", "totWeight", "is_from_Z", "pdgId"]

print("\nLoading DY files...")
events1 = uproot.concatenate(dy_files, branches, library="np")

print("Loading GGH files...")
events2 = uproot.concatenate(ggh_files, branches, library="np")

# Filter the arrays
mask1 = events1["is_from_Z"] == True
print(events1["is_from_Z"][100:150])
R9_1 = events1["r9"][mask1]
Sc_Eta1 = events1["eta"][mask1]
totWeight1 = events1["totWeight"][mask1]
print(f"DY events BEFORE filter: {len(events1['r9'])}")
print(f"DY events AFTER filter:  {len(R9_1)}")

mask2 = events2["is_from_Z"] == True
R9_2 = events2["r9"][mask2]
Sc_Eta2 = events2["eta"][mask2]
totWeight2 = events2["totWeight"][mask2]
print(f"GGH events BEFORE filter: {len(events2['r9'])}")
print(f"GGH events AFTER filter:  {len(R9_2)}")

# Define bins and calculate Histograms
r9_bins = [0., 0.5, 0.55, 0.6, 0.65, 0.7, 0.74, 0.76, 0.78, 0.8, 0.82, 0.84, 0.86, 0.88, 0.9, 0.91, 0.92, 0.93, 0.94, 0.95, 0.96, 0.97, 0.98, 0.99, 1.05, 2.0]
eta_bins = [0., 0.1, 0.2, 0.3, 0.4, 0.6, 0.8, 1.0, 1.2, 1.4442, 1.566, 1.7, 1.8, 2., 2.2, 2.3, 2.5]

histogram1, r9_edges1, eta_edges1 = np.histogram2d(
    R9_1, np.abs(Sc_Eta1), bins=[r9_bins, eta_bins], density=True, weights=totWeight1
)
histogram2, r9_edges2, eta_edges2 = np.histogram2d(
    R9_2, np.abs(Sc_Eta2), bins=[r9_bins, eta_bins], density=True, weights=totWeight2
)

# Calculate Ratio
etaR9_ratio = histogram2 / histogram1
etaR9_ratio[np.isnan(etaR9_ratio)] = 1
etaR9_ratio[np.isinf(etaR9_ratio)] = 1 

# Fill Hist package object
# ==========================================
# Calculate Ratio (Your original perfect math)
# ==========================================
etaR9_ratio = histogram2 / histogram1
etaR9_ratio[np.isnan(etaR9_ratio)] = 1
etaR9_ratio[np.isinf(etaR9_ratio)] = 1 

# ==========================================
# Save Directly to ROOT (The Fix)
# ==========================================
output_root_path = "/eos/user/l/lgazi/SF_production/EtaR9_reweight_2025/2024Lowmass_R9_vs_eta_ratio_mvaID0p9_final.root"

with uproot.recreate(output_root_path) as file:
    # Uproot natively converts a (values, x_edges, y_edges) tuple into a perfect TH2D!
    file["R9_vs_eta"] = (etaR9_ratio, r9_edges1, eta_edges1)

print(f"\nROOT Histogram saved successfully to {output_root_path}")

# ==========================================
# 4. Plotting and Saving the Figure
# ==========================================
x_centers = 0.5 * (r9_edges1[:-1] + r9_edges1[1:])
y_centers = 0.5 * (eta_edges1[:-1] + eta_edges1[1:])
X, Y = np.meshgrid(x_centers, y_centers)

fig, (ax0, ax1, ax2) = plt.subplots(1, 3, figsize=(15,5))

c0 = ax0.pcolormesh(X, Y, histogram2.T, cmap='plasma')
ax0.set_title('GGH Samples')
ax0.set_xlabel("R9")
ax0.set_ylabel("Eta")
fig.colorbar(c0, ax=ax0)

c1 = ax1.pcolormesh(X, Y, histogram1.T, cmap='plasma')
ax1.set_title('DYJetstoEE Samples')
ax1.set_xlabel("R9")
ax1.set_ylabel("Eta")
fig.colorbar(c1, ax=ax1)

c2 = ax2.pcolormesh(X, Y, etaR9_ratio.T, cmap='plasma')
ax2.set_title('Eta-R9 ratio')
ax2.set_xlabel("R9")
ax2.set_ylabel("Eta")
fig.colorbar(c2, ax=ax2)

fig.tight_layout()

# Save the plot to the current working directory instead of showing it
output_plot_path = "EtaR9_Ratio_Plot_2024LowMassmvaID0p9.png"
plt.savefig(output_plot_path, dpi=300, bbox_inches='tight')
print(f"Plot saved successfully to current directory as: {output_plot_path}")
