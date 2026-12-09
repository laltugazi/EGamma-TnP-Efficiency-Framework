import ROOT as rt
from pathlib import Path

# Import the CMS macro from your style file
from cms_plotting import CMS_lumi

def plot_graph(mode: str, category: str, out_dir: Path, pt_binning: list, r9_label: list, y_vals: list, y_errs: list, limits: dict, suffix: str):
    """Generates ROOT canvases and saves them with highly distinguishable names."""
    
    # E.g., EBHR9_standard_sf.png or EBHR9_rms_central_sf.png
    plot_name = f"{category}_{suffix}_{mode}"
    c = rt.TCanvas(f"c_{plot_name}", f"c_{plot_name}", 800, 600)
    
    c.SetTopMargin(0.06); c.SetBottomMargin(0.14) 
    c.SetLeftMargin(0.16); c.SetRightMargin(0.04)

    leg = rt.TLegend(0.45, 0.70, 0.9, 0.9)
    leg.SetFillColor(0); leg.SetBorderSize(0)

    xMin, xMax = limits.get("x_min", 20), limits.get("x_max", 200)

    if mode == "sf":
        y_title = "Scale Factor"
        effiMin, effiMax = limits.get("sf_y_min", 0.9), limits.get("sf_y_max", 1.1)
        labels = [f'{r9_label[0]} < R_{{9}} < {r9_label[1]}']
    else:
        y_title = "Efficiency"
        effiMin, effiMax = limits.get("eff_y_min", 0.75), limits.get("eff_y_max", 1.1)
        labels = ["Data", "MC"]

    grOut = {}
    for i in range(len(y_vals)):
        grOut[i] = rt.TGraphErrors(len(pt_binning)-1)
        for pt_bin in range(len(pt_binning)-1):
            x = (pt_binning[pt_bin] + pt_binning[pt_bin+1]) / 2.
            xerr = (pt_binning[pt_bin+1] - pt_binning[pt_bin]) / 2.
            grOut[i].SetPoint(pt_bin, x, y_vals[i][pt_bin])
            grOut[i].SetPointError(pt_bin, xerr, y_errs[i][pt_bin])

        grOut[i].SetLineColor(2 * (1 + i))
        grOut[i].SetMarkerColor(2 * (1 + i))
        grOut[i].SetMarkerStyle(20 + i)
        grOut[i].SetLineWidth(2)

        hist = grOut[i].GetHistogram()
        hist.SetMinimum(effiMin); hist.SetMaximum(effiMax)
        hist.GetXaxis().SetLimits(xMin, xMax)
        hist.GetXaxis().SetTitle("p_{T} [GeV]")
        hist.GetYaxis().SetTitle(y_title)

        leg.AddEntry(grOut[i], labels[i], "PL")
        if i == 0: grOut[i].Draw("AP")
        else: grOut[i].Draw("P SAME")

    leg.Draw()
    
    # Calls the imported CMS_lumi macro
    CMS_lumi(c, 4, 10) 
    
    c.SaveAs(str(out_dir / f"{plot_name}.png"))
    c.SaveAs(str(out_dir / f"{plot_name}.pdf"))
