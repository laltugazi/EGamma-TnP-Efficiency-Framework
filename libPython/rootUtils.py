import ROOT as rt
import math
from fitUtils import *
#from fitSimultaneousUtils import *


def histPlotter( filename, tnpBin, plotDir ):
    print 'opening ', filename

    rootfile = rt.TFile(filename,"read")
    print '  get canvas: ' , '%s_Canv_pass' % tnpBin['name']
    c_pass = rootfile.Get( '%s_Canv_pass' % tnpBin['name'] )
    c_pass.Print( '%s/%s_pass.png' % (plotDir,tnpBin['name']))
    c_pass.SaveAs( '%s/%s_pass.pdf' % (plotDir,tnpBin['name']))
    c_pass.SaveAs( '%s/%s_pass.root' % (plotDir,tnpBin['name']))
    print '  get canvas: ' , '%s_Canv_para' % tnpBin['name']
    res_para = rootfile.Get( '%s_Canv_para' % tnpBin['name'] )
    res_para.Print( '%s/%s_fitpara.png' % (plotDir,tnpBin['name']))
    res_para.SaveAs( '%s/%s_fitpara.pdf' % (plotDir,tnpBin['name']))
    res_para.SaveAs( '%s/%s_fitpara.root' % (plotDir,tnpBin['name']))
    print '  get canvas: ' , '%s_Canv_fail' % tnpBin['name']
    c_fail = rootfile.Get( '%s_Canv_fail' % tnpBin['name'] )
    c_fail.Print( '%s/%s_fail.png' % (plotDir,tnpBin['name']))
    c_fail.SaveAs( '%s/%s_fail.pdf' % (plotDir,tnpBin['name']))
    c_fail.SaveAs( '%s/%s_fail.root' % (plotDir,tnpBin['name']))


def computeEffi( n1,n2,e1,e2):
    effout = []
    if n1 == 0.0 and n2 == 0.0:
        eff   = 0.0
        e_eff = 0.0
    else:
        eff   = n1/(n1+n2)
        e_eff = 1/(n1+n2)*math.sqrt(e1*e1*n2*n2+e2*e2*n1*n1)/(n1+n2)
    # binomial error on efficiency
    #e_eff = math.sqrt(n1*(1-(n1/(n1+n2))))/(n1+n2)
    #if e_eff < 0.001 : e_eff = 0.001

    effout.append(eff)
    effout.append(e_eff)
    
    return effout


import os.path
def getAllEffi( info, bindef ):
    effis = {}
    if not info['mcNominal'] is None and os.path.isfile(info['mcNominal']):
        rootfile = rt.TFile( info['mcNominal'], 'read' )
        hP = rootfile.Get('%s_Pass'%bindef['name'])
        hF = rootfile.Get('%s_Fail'%bindef['name'])
        bin1 = 1
        bin2 = hP.GetXaxis().GetNbins()
        eP = rt.Double(-1.0)
        eF = rt.Double(-1.0)
        nP = hP.IntegralAndError(bin1,bin2,eP)
        nF = hF.IntegralAndError(bin1,bin2,eF)

        effis['mcNominal'] = computeEffi(nP,nF,eP,eF)
        rootfile.Close()
    else: effis['mcNominal'] = [-1,-1]

   # if not info['tagSel'] is None and os.path.isfile(info['tagSel']):
       # rootfile = rt.TFile( info['tagSel'], 'read' )
       # hP = rootfile.Get('%s_Pass'%bindef['name'])
       # hF = rootfile.Get('%s_Fail'%bindef['name'])
       # bin1 = 1
       # bin2 = hP.GetXaxis().GetNbins()
       # eP = rt.Double(-1.0)
       # eF = rt.Double(-1.0)
       # nP = hP.IntegralAndError(bin1,bin2,eP)
       # nF = hF.IntegralAndError(bin1,bin2,eF)

       # effis['tagSel'] = computeEffi(nP,nF,eP,eF)
       # rootfile.Close()
   # else: effis['tagSel'] = [-1,-1]
        
   # if not info['mcAlt'] is None and os.path.isfile(info['mcAlt']):
       # rootfile = rt.TFile( info['mcAlt'], 'read' )
       # hP = rootfile.Get('%s_Pass'%bindef['name'])
       # hF = rootfile.Get('%s_Fail'%bindef['name'])
       # bin1 = 1
       # bin2 = hP.GetXaxis().GetNbins()
       # eP = rt.Double(-1.0)
       # eF = rt.Double(-1.0)
       # nP = hP.IntegralAndError(bin1,bin2,eP)
       # nF = hF.IntegralAndError(bin1,bin2,eF)

       # effis['mcAlt'] = computeEffi(nP,nF,eP,eF)
       # rootfile.Close()
   # else: effis['mcAlt'] = [-1,-1]

    if not info['dataNominal'] is None and os.path.isfile(info['dataNominal']) :
        rootfile = rt.TFile( info['dataNominal'], 'read' )
        from ROOT import RooFit,RooFitResult
        fitresP = rootfile.Get( '%s_resP' % bindef['name']  )
        fitresF = rootfile.Get( '%s_resF' % bindef['name'] )

        fitP = fitresP.floatParsFinal().find('nSigP')
        fitF = fitresF.floatParsFinal().find('nSigF')
        
        nP = fitP.getVal()
        nF = fitF.getVal()
        eP = fitP.getError()
        eF = fitF.getError()
        rootfile.Close()

        rootfile = rt.TFile( info['data'], 'read' )
        hP = rootfile.Get('%s_Pass'%bindef['name'])
        hF = rootfile.Get('%s_Fail'%bindef['name'])

        #if eP > math.sqrt(hP.Integral()) : eP = math.sqrt(hP.Integral())
        #if eF > math.sqrt(hF.Integral()) : eF = math.sqrt(hF.Integral())
        rootfile.Close()

        effis['dataNominal'] = computeEffi(nP,nF,eP,eF)
    else:
        effis['dataNominal'] = [-1,-1]
    if not info['dataAltSig'] is None and os.path.isfile(info['dataAltSig']) :
        rootfile = rt.TFile( info['dataAltSig'], 'read' )
        from ROOT import RooFit,RooFitResult
        fitresP = rootfile.Get( '%s_resP' % bindef['name']  )
        fitresF = rootfile.Get( '%s_resF' % bindef['name'] )

        nP = fitresP.floatParsFinal().find('nSigP').getVal()
        nF = fitresF.floatParsFinal().find('nSigF').getVal()
        eP = fitresP.floatParsFinal().find('nSigP').getError()
        eF = fitresF.floatParsFinal().find('nSigF').getError()
        rootfile.Close()

        rootfile = rt.TFile( info['data'], 'read' )
        hP = rootfile.Get('%s_Pass'%bindef['name'])
        hF = rootfile.Get('%s_Fail'%bindef['name'])

        #if eP > math.sqrt(hP.Integral()) : eP = math.sqrt(hP.Integral())
        #if eF > math.sqrt(hF.Integral()) : eF = math.sqrt(hF.Integral())
        rootfile.Close()

        effis['dataAltSig'] = computeEffi(nP,nF,eP,eF)

    else:
        effis['dataAltSig'] = [-1,-1]

    if not info['dataAltBkg'] is None and os.path.isfile(info['dataAltBkg']):
        rootfile = rt.TFile( info['dataAltBkg'], 'read' )
        from ROOT import RooFit,RooFitResult
        fitresP = rootfile.Get( '%s_resP' % bindef['name']  )
        fitresF = rootfile.Get( '%s_resF' % bindef['name'] )

        nP = fitresP.floatParsFinal().find('nSigP').getVal()
        nF = fitresF.floatParsFinal().find('nSigF').getVal()
        eP = fitresP.floatParsFinal().find('nSigP').getError()
        eF = fitresF.floatParsFinal().find('nSigF').getError()
        rootfile.Close()

        rootfile = rt.TFile( info['data'], 'read' )
        hP = rootfile.Get('%s_Pass'%bindef['name'])
        hF = rootfile.Get('%s_Fail'%bindef['name'])

        #if eP > math.sqrt(hP.Integral()) : eP = math.sqrt(hP.Integral())
        #if eF > math.sqrt(hF.Integral()) : eF = math.sqrt(hF.Integral())
        rootfile.Close()

        effis['dataAltBkg'] = computeEffi(nP,nF,eP,eF)
    else:
        effis['dataAltBkg'] = [-1,-1]
    return effis
