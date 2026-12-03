
import ROOT as rt
rt.gROOT.LoadMacro('./libCpp/histFitter.C+')
rt.gROOT.LoadMacro('./libCpp/RooCBExGaussShapeTNP.cc+')
rt.gROOT.LoadMacro('./libCpp/RooCMSShape.cc+')
rt.gROOT.LoadMacro('./libCpp/RooBernstein.cc+')
rt.gROOT.SetBatch(1)

from ROOT import tnpFitter

import re
import math


minPtForSwitch = 70

def ptMin( tnpBin ):
    ptmin = 1
    if tnpBin['name'].find('pt_') >= 0:
        ptmin = float(tnpBin['name'].split('pt_')[1].split('p')[0])
    elif tnpBin['name'].find('et_') >= 0:
        ptmin = float(tnpBin['name'].split('et_')[1].split('p')[0])
    return ptmin

def createWorkspaceForAltSig( sample, tnpBin, tnpWorkspaceParam ):

    ### tricky: use n < 0 for high pT bin (so need to remove param and add it back)
    cbNList = ['tailLeft']
    ptmin = ptMin(tnpBin)
    if ptmin >= 35 :
        for par in cbNList:
            for ip in range(len(tnpWorkspaceParam)):
                x=re.compile('%s.*?' % par)
                listToRM = filter(x.match, tnpWorkspaceParam)
                for ir in listToRM :
                    print '**** remove', ir
                    tnpWorkspaceParam.remove(ir)                    
            tnpWorkspaceParam.append( 'tailLeft[-1]' )

    if sample.isMC:
        return tnpWorkspaceParam

    
    fileref = sample.mcRef.altSigFit
    filemc  = rt.TFile(fileref,'read')

    from ROOT import RooFit,RooFitResult
    fitresP = filemc.Get( '%s_resP' % tnpBin['name']  )
    fitresF = filemc.Get( '%s_resF' % tnpBin['name'] )

    #listOfParam = ['nP','sigmaP_2',]
    #listOfParam = ['nF','alphaF']
    listOfParam = []
    #listOfParam = ['nF','alphaF','nP','alphaP','sigmaP','sigmaF','sigmaP_2','sigmaF_2','meanGF','sigmaGF', 'sigFracF']
    
    fitPar = fitresF.floatParsFinal()
    
    for ipar in range(len(fitPar)):
        pName = fitPar[ipar].GetName()
        print '%s[%2.3f]' % (pName,fitPar[ipar].getVal())
        for par in listOfParam:
            if pName == par:
                x=re.compile('%s.*?' % pName)
                listToRM = filter(x.match, tnpWorkspaceParam)
                for ir in listToRM :
                    tnpWorkspaceParam.remove(ir)                    
                tnpWorkspaceParam.append( '%s[%2.3f]' % (pName,fitPar[ipar].getVal()) )
                              
  
    fitPar = fitresP.floatParsFinal()
    for ipar in range(len(fitPar)):
        pName = fitPar[ipar].GetName()
        print '%s[%2.3f]' % (pName,fitPar[ipar].getVal())
        for par in listOfParam:
            if pName == par:
                x=re.compile('%s.*?' % pName)
                listToRM = filter(x.match, tnpWorkspaceParam)
                for ir in listToRM :
                    tnpWorkspaceParam.remove(ir)
                tnpWorkspaceParam.append( '%s[%2.3f]' % (pName,fitPar[ipar].getVal()) )

    filemc.Close()

    return tnpWorkspaceParam


#############################################################
########## nominal fitter
#############################################################
def histFitterNominal( sample, tnpBin, tnpWorkspaceParam ):
        
    tnpWorkspaceFunc = [
        "Gaussian::sigResPass(x,meanP,sigmaP)",
        "Gaussian::sigResFail(x,meanF,sigmaF)",
        "RooCMSShape::bkgPass(x, acmsP, betaP, gammaP, peakP)",
        "RooCMSShape::bkgFail(x, acmsF, betaF, gammaF, peakF)",
        ]

    tnpWorkspace = []
    tnpWorkspace.extend(tnpWorkspaceParam)
    tnpWorkspace.extend(tnpWorkspaceFunc)
    
    ## init fitter
    infile = rt.TFile( sample.histFile, "read")
    hP = infile.Get('%s_Pass' % tnpBin['name'] )
    hF = infile.Get('%s_Fail' % tnpBin['name'] )
    fitter = tnpFitter( hP, hF, tnpBin['name'] )
    infile.Close()

    ## setup
    fitter.useMinos()
    rootfile = rt.TFile(sample.nominalFit,'update')
    fitter.setOutputFile( rootfile )
    
    ## generated Z LineShape
    ## for high pT change the failing spectra to any probe to get statistics
    fileTruth  = rt.TFile(sample.mcRef.histFile,'read')
    ##here laltu edited this lines"
    #fileTruth  = rt.TFile(sample.mcRef.histFile,'read')

    # choose template bin (default = same bin)
    #templateBin = tnpBin.get('templateBin', tnpBin['name'])
    #templateBin = tnpBin.get('templateBin','bin00_probe_sc_abseta_0p00To1p44_probe_pt_25p00To40p00_probe_r9_0p85To999p00')
    #templateBin = tnpBin.get('templateBin','bin01_probe_sc_abseta_0p00To1p44_probe_pt_40p00To43p00_probe_r9_0p85To999p00')
    #templateBin = tnpBin.get('templateBin','bin06_probe_sc_abseta_0p00To1p44_probe_pt_85p00To1500p00_probe_r9_0p85To999p00')
    #templateBin = tnpBin.get('templateBin','bin03_probe_sc_abseta_0p00To1p44_probe_pt_47p00To55p00_probe_r9_0p85To999p00')
    #templateBin = tnpBin.get('templateBin','bin02_probe_sc_abseta_1p57To2p50_probe_pt_43p00To50p00_probe_Pho_r9_0p80To0p90')
    print("\n==============================")
    print("Fitting bin        :", tnpBin['name'])
    print("Template bin used  :", tnpBin['name'])
    print("Pass hist name     : %s_Pass" % tnpBin['name'])
    print("Fail hist name     : %s_Pass" % tnpBin['name'])
    print("==============================\n")
    # I am laltu commenting out this two line
    histZLineShapeP = fileTruth.Get('%s_Pass' % tnpBin['name'])
    histZLineShapeF = fileTruth.Get('%s_Pass' % tnpBin['name'])
    #till this
    #histZLineShapeP = fileTruth.Get('%s_Pass' % tnpBin['name'])
    #histZLineShapeF = fileTruth.Get('%s_Pass' % tnpBin['name'])
    #histZLineShapeP = fileTruth.Get('%s_Pass' %tnpBin['name'])
    #histZLineShapeF = fileTruth.Get('%s_Fail' %tnpBin['name'])  #                                                                          
    #also commenting this lines
    #if ptMin(tnpBin) > minPtForSwitch:
        #histZLineShapeF = fileTruth.Get('%s_Pass' % templateBin)
    #till this

    fitter.setZLineShapes(histZLineShapeP, histZLineShapeF)

    fileTruth.Close()
    #t
    #commented out from here
    ###till this
    #histZLineShapeP = fileTruth.Get('%s_Pass'%tnpBin['name'])
    #histZLineShapeF = fileTruth.Get('%s_Fail'%tnpBin['name'])
    #if ptMin( tnpBin ) > minPtForSwitch: 
        #histZLineShapeF = fileTruth.Get('%s_Pass'%tnpBin['name'])
#        fitter.fixSigmaFtoSigmaP()
    #fitter.setZLineShapes(histZLineShapeP,histZLineShapeF)

    #fileTruth.Close()
    #till here.....................................

    ### set workspace
    workspace = rt.vector("string")()
    for iw in tnpWorkspace:
        workspace.push_back(iw)
    fitter.setWorkspace( workspace )

    title = tnpBin['title'].replace(';',' - ')
    title = title.replace('probe_sc_eta','#eta_{SC}')
    title = title.replace('probe_Ele_pt','p_{T}')
    fitter.fits(sample.mcTruth,title)
    rootfile.Close()



#############################################################
########## alternate signal fitter
#############################################################
def histFitterAltSig( sample, tnpBin, tnpWorkspaceParam ):

    tnpWorkspacePar = createWorkspaceForAltSig( sample,  tnpBin, tnpWorkspaceParam )
    tnpWorkspacePar += ["tailLeft[1]"]
    
    tnpWorkspaceFunc = [
        "tailLeft[1]",
        "RooCBExGaussShapeTNP::sigResPass(x,meanP,expr('sqrt(sigmaP*sigmaP+sosP*sosP)',{sigmaP,sosP}),alphaP,nP, expr('sqrt(sigmaP_2*sigmaP_2+sosP*sosP)',{sigmaP_2,sosP}),tailLeft)",
        "RooCBExGaussShapeTNP::sigResFail(x,meanF,expr('sqrt(sigmaF*sigmaF+sosF*sosF)',{sigmaF,sosF}),alphaF,nF, expr('sqrt(sigmaF_2*sigmaF_2+sosF*sosF)',{sigmaF_2,sosF}),tailLeft)",

        "RooCMSShape::bkgPass(x, acmsP, betaP, gammaP, peakP)",
        "RooCMSShape::bkgFail(x, acmsF, betaF, gammaF, peakF)",
        ]

    tnpWorkspaceFunc += [ "Gaussian::sigGaussFail(x,meanGF,sigmaGF)", ]
    tnpWorkspaceFunc += [ "Gaussian::sigGaussPass(x,meanGP,sigmaGP)", ]
    #tnpWorkspaceFunc += [ "sigFracP[0.1,0.0,1.0]", ]
    #tnpWorkspaceFunc += [ "sigFracF[0.5,0.0,1.0]", ]
    tnpWorkspacePar += [ "sigFracP[0.04,0.0,1.0]", ]
    tnpWorkspacePar += [ "sigFracF[0.85,0.70,1.0]", ]

    tnpWorkspace = []
    tnpWorkspace.extend(tnpWorkspacePar)
    tnpWorkspace.extend(tnpWorkspaceFunc)
        
    ## init fitter
    infile = rt.TFile( sample.histFile, "read")
    hP = infile.Get('%s_Pass' % tnpBin['name'] )
    hF = infile.Get('%s_Fail' % tnpBin['name'] )
    ## for high pT change the failing spectra to passing probe to get statistics 
    ## MC only: this is to get MC parameters in data fit!
    
    if sample.isMC and ptMin( tnpBin ) > minPtForSwitch:     
        hF = infile.Get('%s_Pass' % tnpBin['name'] )
        
    fitter = tnpFitter( hP, hF, tnpBin['name'] )
#    fitter.fixSigmaFtoSigmaP()
    infile.Close()

    ## setup
    rootfile = rt.TFile(sample.altSigFit,'update')
    fitter.setOutputFile( rootfile )

    '''
    ## generated Z LineShape
    fileTruth = rt.TFile('etc/inputs/ZeeGenLevel.root','read')
    histZLineShape = fileTruth.Get('Mass')
    fitter.setZLineShapes(histZLineShape,histZLineShape)
    fileTruth.Close()
    '''
    #templateBin = tnpBin.get('templateBin','bin02_probe_sc_abseta_1p57To2p50_probe_pt_43p00To50p00_probe_Pho_r9_0p80To0p90')
    fileTruth = rt.TFile(sample.mcRef.histFile,'read')
    histZLineShapeP = fileTruth.Get('%s_Pass'%tnpBin['name'])
    histZLineShapeF = fileTruth.Get('%s_Pass'%tnpBin['name'])
    fitter.setZLineShapes(histZLineShapeP,histZLineShapeF)
    fileTruth.Close()
    
    ### set workspace
    workspace = rt.vector("string")()
    for iw in tnpWorkspace:
        workspace.push_back(iw)
    fitter.setWorkspace( workspace )

    title = tnpBin['title'].replace(';',' - ')
    title = title.replace('probe_sc_eta','#eta_{SC}')
    title = title.replace('probe_Ele_pt','p_{T}')
    print "****************************************************************************************************"
    print sample.mcTruth,"***************",title
    fitter.fits(sample.mcTruth,title)

    rootfile.Close()



#############################################################
########## alternate background fitter
#############################################################
def histFitterAltBkg( sample, tnpBin, tnpWorkspaceParam ):

    tnpWorkspaceFunc = [
        "Gaussian::sigResPass(x,meanP,sigmaP)",
        "Gaussian::sigResFail(x,meanF,sigmaF)",
        #"Exponential::bkgPass(x, alphaP)",
        #"Exponential::bkgFail(x, alphaF)",
        "RooBernstein::bkgPass(x, {a0P, a1P, a2P, a3P})",
        "RooBernstein::bkgFail(x, {a0F, a1F, a2F, a3F})",
        ]

    tnpWorkspace = []
    tnpWorkspace.extend(tnpWorkspaceParam)
    tnpWorkspace.extend(tnpWorkspaceFunc)
            
    ## init fitter
    infile = rt.TFile(sample.histFile,'read')
    hP = infile.Get('%s_Pass' % tnpBin['name'] )
    hF = infile.Get('%s_Fail' % tnpBin['name'] )
    fitter = tnpFitter( hP, hF, tnpBin['name'] )
    infile.Close()

    ## setup
    rootfile = rt.TFile(sample.altBkgFit,'update')
    fitter.setOutputFile( rootfile )
#    fitter.setFitRange(65,115)

    ## generated Z LineShape
    ## for high pT change the failing spectra to any probe to get statistics
    fileTruth = rt.TFile(sample.mcRef.histFile,'read')
    #templateBin = tnpBin.get('templateBin','bin02_probe_sc_abseta_1p57To2p50_probe_pt_43p00To50p00_probe_Pho_r9_0p80To0p90')
    histZLineShapeP = fileTruth.Get('%s_Pass'%tnpBin['name'])
    histZLineShapeF = fileTruth.Get('%s_Fail'%tnpBin['name'])
    if ptMin( tnpBin ) > minPtForSwitch: 
        histZLineShapeF = fileTruth.Get('%s_Pass'%tnpBin['name'])
#        fitter.fixSigmaFtoSigmaP()
    fitter.setZLineShapes(histZLineShapeP,histZLineShapeF)
    fileTruth.Close()

    ### set workspace
    workspace = rt.vector("string")()
    for iw in tnpWorkspace:
        workspace.push_back(iw)
    fitter.setWorkspace( workspace )

    title = tnpBin['title'].replace(';',' - ')
    title = title.replace('probe_sc_eta','#eta_{SC}')
    title = title.replace('probe_Ele_pt','p_{T}')
    fitter.fits(sample.mcTruth,title)
    rootfile.Close()

