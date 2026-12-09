import ROOT as rt

# ==========================================
# CMS PLOTTING MACROS
# ==========================================
cmsText      = "CMS"
cmsTextFont   = 61  
writeExtraText = True
extraText   = "Preliminary"
extraTextFont = 52 
lumiTextSize     = 0.6
lumiTextOffset   = 0.2
cmsTextSize      = 0.75
cmsTextOffset    = 0.1
relPosX    = 0.045
relPosY    = 0.035
relExtraDY = 1.2
extraOverCmsTextSize  = 0.76

# Default values (can be overridden by update_lumi)
lumi_13TeV = "20.1 fb^{-1}"
cme_13TeV  = "13 TeV" 
lumi_8TeV  = "19.7 fb^{-1}" 
lumi_7TeV  = "5.1 fb^{-1}"
lumi_sqrtS = ""
drawLogo   = False

def update_lumi(new_lumi, new_energy):
    """Allows dynamic updating of the luminosity and energy from a config file."""
    global lumi_13TeV, cme_13TeV
    lumi_13TeV = new_lumi
    cme_13TeV = new_energy

def CMS_lumi(pad, iPeriod, iPosX):
    outOfFrame = False
    if(iPosX/10==0): outOfFrame = True

    alignY_=3
    alignX_=2
    if( iPosX/10==0 ): alignX_=1
    if( iPosX==0    ): alignY_=1
    if( iPosX/10==1 ): alignX_=1
    if( iPosX/10==2 ): alignX_=2
    if( iPosX/10==3 ): alignX_=3
    align_ = 10*alignX_ + alignY_

    H = pad.GetWh()
    W = pad.GetWw()
    l = pad.GetLeftMargin()
    t = pad.GetTopMargin()
    r = pad.GetRightMargin()
    b = pad.GetBottomMargin()

    pad.cd()
    lumiText = ""
    if( iPeriod==1 ): lumiText += lumi_7TeV + " (7 TeV)"
    elif ( iPeriod==2 ): lumiText += lumi_8TeV + " (8 TeV)"
    elif( iPeriod==3 ): lumiText = lumi_8TeV + " (8 TeV) + " + lumi_7TeV + " (7 TeV)"
    
    # --- THIS NOW USES YOUR DYNAMIC VARIABLES ---
    elif ( iPeriod==4 ): lumiText += lumi_13TeV + f" ({cme_13TeV})"
    
    elif ( iPeriod==7 ):
        if( outOfFrame ): lumiText += "#scale[0.85]{"
        lumiText += lumi_13TeV + f" ({cme_13TeV}) + " + lumi_8TeV + " (8 TeV) + " + lumi_7TeV + " (7 TeV)"
        if( outOfFrame): lumiText += "}"
    elif ( iPeriod==12 ): lumiText += "8 TeV"
    elif ( iPeriod==0 ): lumiText += lumi_sqrtS
            
    latex = rt.TLatex()
    latex.SetNDC()
    latex.SetTextAngle(0)
    latex.SetTextColor(rt.kBlack)    
    extraTextSize = extraOverCmsTextSize*cmsTextSize
    latex.SetTextFont(42)
    latex.SetTextAlign(31) 
    latex.SetTextSize(lumiTextSize*t)    
    latex.DrawLatex(1-r,1-t+lumiTextOffset*t,lumiText)

    if( outOfFrame ):
        latex.SetTextFont(cmsTextFont)
        latex.SetTextAlign(11) 
        latex.SetTextSize(cmsTextSize*t)    
        latex.DrawLatex(l,1-t+lumiTextOffset*t,cmsText)
  
    pad.cd()
    posX_ = 0
    if( iPosX%10<=1 ): posX_ = l + relPosX*(1-l-r)
    elif( iPosX%10==2 ): posX_ = l + 0.5*(1-l-r)
    elif( iPosX%10==3 ): posX_ = 1-r - relPosX*(1-l-r)
    posY_ = 1-t - relPosY*(1-t-b)

    if( not outOfFrame ):
        latex.SetTextFont(cmsTextFont)
        latex.SetTextSize(cmsTextSize*t)
        latex.SetTextAlign(align_)
        latex.DrawLatex(posX_, posY_, cmsText)
        if( writeExtraText ) :
            latex.SetTextFont(extraTextFont)
            latex.SetTextAlign(align_)
            latex.SetTextSize(extraTextSize*t)
            latex.DrawLatex(posX_, posY_- relExtraDY*cmsTextSize*t, extraText)
    elif( writeExtraText ):
        if( iPosX==0):
            posX_ = l + relPosX*(1-l-r)
            posY_ = 1-t+lumiTextOffset*t
        latex.SetTextFont(extraTextFont)
        latex.SetTextSize(extraTextSize*t)
        latex.SetTextAlign(align_)
        latex.DrawLatex(posX_, posY_, extraText)      
    pad.Update()

def setTDRStyle():
    tdrStyle = rt.TStyle("tdrStyle","Style for P-TDR")
    tdrStyle.SetCanvasBorderMode(0)
    tdrStyle.SetCanvasColor(rt.kWhite)
    tdrStyle.SetCanvasDefH(600) 
    tdrStyle.SetCanvasDefW(600) 
    tdrStyle.SetCanvasDefX(0)   
    tdrStyle.SetCanvasDefY(0)
    tdrStyle.SetPadBorderMode(0)
    tdrStyle.SetPadColor(rt.kWhite)
    tdrStyle.SetPadGridX(False)
    tdrStyle.SetPadGridY(False)
    tdrStyle.SetGridColor(0)
    tdrStyle.SetGridStyle(3)
    tdrStyle.SetGridWidth(1)
    tdrStyle.SetFrameBorderMode(0)
    tdrStyle.SetFrameBorderSize(1)
    tdrStyle.SetFrameFillColor(0)
    tdrStyle.SetFrameFillStyle(0)
    tdrStyle.SetFrameLineColor(1)
    tdrStyle.SetFrameLineStyle(1)
    tdrStyle.SetFrameLineWidth(1)
    tdrStyle.SetHistLineColor(1)
    tdrStyle.SetHistLineStyle(0)
    tdrStyle.SetHistLineWidth(1)
    tdrStyle.SetEndErrorSize(2)
    tdrStyle.SetMarkerStyle(20)
    tdrStyle.SetOptFit(1)
    tdrStyle.SetFitFormat("5.4g")
    tdrStyle.SetFuncColor(2)
    tdrStyle.SetFuncStyle(1)
    tdrStyle.SetFuncWidth(1)
    tdrStyle.SetOptDate(0)
    tdrStyle.SetOptFile(0)
    tdrStyle.SetOptStat(0) 
    tdrStyle.SetStatColor(rt.kWhite)
    tdrStyle.SetStatFont(42)
    tdrStyle.SetStatFontSize(0.025)
    tdrStyle.SetStatTextColor(1)
    tdrStyle.SetStatFormat("6.4g")
    tdrStyle.SetStatBorderSize(1)
    tdrStyle.SetStatH(0.1)
    tdrStyle.SetStatW(0.15)
    tdrStyle.SetPadTopMargin(0.05)
    tdrStyle.SetPadBottomMargin(0.13)
    tdrStyle.SetPadLeftMargin(0.16)
    tdrStyle.SetPadRightMargin(0.02)
    tdrStyle.SetOptTitle(0)
    tdrStyle.SetTitleFont(42)
    tdrStyle.SetTitleColor(1)
    tdrStyle.SetTitleTextColor(1)
    tdrStyle.SetTitleFillColor(10)
    tdrStyle.SetTitleFontSize(0.05)
    tdrStyle.SetTitleColor(1, "XYZ")
    tdrStyle.SetTitleFont(42, "XYZ")
    tdrStyle.SetTitleSize(0.06, "XYZ")
    tdrStyle.SetTitleXOffset(0.9)
    tdrStyle.SetTitleYOffset(1.25)
    tdrStyle.SetLabelColor(1, "XYZ")
    tdrStyle.SetLabelFont(42, "XYZ")
    tdrStyle.SetLabelOffset(0.007, "XYZ")
    tdrStyle.SetLabelSize(0.05, "XYZ")
    tdrStyle.SetAxisColor(1, "XYZ")
    tdrStyle.SetStripDecimals(True)
    tdrStyle.SetTickLength(0.03, "XYZ")
    tdrStyle.SetNdivisions(510, "XYZ")
    tdrStyle.SetPadTickX(1)  
    tdrStyle.SetPadTickY(1)
    tdrStyle.SetPaperSize(20.,20.)
    tdrStyle.SetHatchesLineWidth(5)
    tdrStyle.SetHatchesSpacing(0.05)
    rt.gROOT.SetStyle("tdrStyle")
    rt.gROOT.ForceStyle()
