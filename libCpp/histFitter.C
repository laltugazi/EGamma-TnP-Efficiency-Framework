#include "RooDataHist.h"
#include "RooWorkspace.h"
#include "RooRealVar.h"
#include "RooAbsPdf.h"
#include "RooPlot.h"
#include "RooFitResult.h"
#include "TH1.h"
#include "TSystem.h"
#include "TFile.h"
#include "TCanvas.h"
#include "TPaveText.h"
#include "TLegend.h"

/// include pdfs
#include "RooCBExGaussShape.h"
#include "RooCMSShape.h"
#include "RooBernstein.h"
#include "RooHist.h"
#include "RooCurve.h"
#include <vector>
#include <string>
#ifdef __CINT__
#pragma link C++ class std::vector<std::string>+;
#endif

using namespace RooFit;
using namespace std;

class tnpFitter {
public:
  tnpFitter( TFile *file, std::string histname  );
  tnpFitter( TH1 *hPass, TH1 *hFail, std::string histname  );
  ~tnpFitter(void) {if( _work != 0 ) delete _work; }
  void setZLineShapes(TH1 *hZPass, TH1 *hZFail );
  void setWorkspace(std::vector<std::string>);
  void setOutputFile(TFile *fOut ) {_fOut = fOut;}
  void fits(bool mcTruth,std::string title = "");
  void useMinos(bool minos = true) {_useMinos = minos;}
  //void textParForCanvas(RooFitResult *resP, RooFitResult *resF, TPad *p);
  void textParForCanvas(RooFitResult *resP, RooFitResult *resF, double Pass_chi, double Fail_chi, TPad *p); //chi2
  //double Chi2perNDF_AP(RooRealVar *mass, RooAbsPdf *pdf, RooAbsData *data, int nFitParam, int bins, double chi2);  // Chi2  
  double Chi2perNDF_AP(RooRealVar *mass, RooAbsPdf *pdf, RooAbsData *data, int nFitParam, int bins);  // Chi2  
  void fixSigmaFtoSigmaP(bool fix=true) { _fixSigmaFtoSigmaP= fix;}

  void setFitRange(double xMin,double xMax) { _xFitMin = xMin; _xFitMax = xMax; }
private:
  RooWorkspace *_work;
  std::string _histname_base;
  TFile *_fOut;
  double _nTotP, _nTotF;
  bool _useMinos;
  bool _fixSigmaFtoSigmaP;
  double _xFitMin,_xFitMax;
  int _nBins = 10000;
};

tnpFitter::tnpFitter(TFile *filein, std::string histname   ) : _useMinos(false),_fixSigmaFtoSigmaP(false) {
  RooMsgService::instance().setGlobalKillBelow(RooFit::WARNING);
  _histname_base = histname;  

  TH1 *hPass = (TH1*) filein->Get(TString::Format("%s_Pass",histname.c_str()).Data());
  TH1 *hFail = (TH1*) filein->Get(TString::Format("%s_Fail",histname.c_str()).Data());

  _nTotP = hPass->Integral();
  _nTotF = hFail->Integral();
  /// MC histos are done between 50-130 to do the convolution properly
  /// but when doing MC fit in 60-120, need to zero bins outside the range
  for( int ib = 0; ib <= hPass->GetXaxis()->GetNbins()+1; ib++ )
    if(  hPass->GetXaxis()->GetBinCenter(ib) <= 60 || hPass->GetXaxis()->GetBinCenter(ib) >= 120 ) {
      hPass->SetBinContent(ib,0);
      hFail->SetBinContent(ib,0);
    }
  
  _work = new RooWorkspace("w") ;
  _work->factory("x[50,130]");

  RooDataHist rooPass("hPass","hPass",*_work->var("x"),hPass);
  RooDataHist rooFail("hFail","hFail",*_work->var("x"),hFail);
  _work->import(rooPass) ;
  _work->import(rooFail) ;
  _xFitMin = 60;
  _xFitMax = 120;
}

tnpFitter::tnpFitter(TH1 *hPass, TH1 *hFail, std::string histname  ) : _useMinos(false),_fixSigmaFtoSigmaP(false) {
  RooMsgService::instance().setGlobalKillBelow(RooFit::WARNING);
  _histname_base = histname;
  _nTotP = hPass->Integral();
  _nTotF = hFail->Integral();
  cout<<"*************************_nTotP********"<<_nTotP<<endl;
  /// MC histos are done between 50-130 to do the convolution properly
  /// but when doing MC fit in 60-120, need to zero bins outside the range
  for( int ib = 0; ib <= hPass->GetXaxis()->GetNbins()+1; ib++ )
    if(  hPass->GetXaxis()->GetBinCenter(ib) <= 60 || hPass->GetXaxis()->GetBinCenter(ib) >= 120 ) {
      hPass->SetBinContent(ib,0);
      hFail->SetBinContent(ib,0);
    }
  
  _work = new RooWorkspace("w") ;
  _work->factory("x[50,130]");
  
  RooDataHist rooPass("hPass","hPass",*_work->var("x"),hPass);
  RooDataHist rooFail("hFail","hFail",*_work->var("x"),hFail);
  _work->import(rooPass) ;
  _work->import(rooFail) ;
  _xFitMin = 60;
  _xFitMax = 120;
  
}


void tnpFitter::setZLineShapes(TH1 *hZPass, TH1 *hZFail ) {
  RooDataHist rooPass("hGenZPass","hGenZPass",*_work->var("x"),hZPass);
  RooDataHist rooFail("hGenZFail","hGenZFail",*_work->var("x"),hZFail);
  _work->import(rooPass) ;
  _work->import(rooFail) ;  
}

void tnpFitter::setWorkspace(std::vector<std::string> workspace) {
  for( unsigned icom = 0 ; icom < workspace.size(); ++icom ) {
    _work->factory(workspace[icom].c_str());
  }
  cout<<"_nTotP********************"<<_nTotP<<"_nTotF****************"<<_nTotF<<endl;
  _work->var("x")->setBins(_nBins, "cache");
  _work->factory("HistPdf::sigPhysPass(x,hGenZPass,3)");
  _work->factory("HistPdf::sigPhysFail(x,hGenZFail,3)");
  _work->factory("FCONV::sigPass(x, sigPhysPass , sigResPass)");
  _work->factory("FCONV::sigFail(x, sigPhysFail , sigResFail)");
  _work->factory(TString::Format("nSigP[%f,%f,%f]",_nTotP*0.9,_nTotP*0.0,_nTotP*1.5));

  _work->factory(TString::Format("nBkgP[%f,%f,%f]",_nTotP*0.001,_nTotP*0.055,_nTotP*1.3));

  _work->factory(TString::Format("nSigF[%f,%f,%f]",_nTotF*0.5, _nTotF*0.0, _nTotF*1.5));

  _work->factory(TString::Format("nBkgF[%f,%f,%f]",_nTotF*0.2,_nTotF*0.01, _nTotF*1.58));//AP 0.1
  _work->factory("SUM::pdfPass(nSigP*sigPass,nBkgP*bkgPass)");
  _work->factory("SUM::pdfFail(nSigF*sigFail,nBkgF*bkgFail)");

  _work->Print();
           
}

void tnpFitter::fits(bool mcTruth,string title) {

  cout << " title : " << title << endl;
  double nChi2_p = 0.0;//chi2
  double nChi2_f = 0.0;//chi2
  
  int nFitParam_p = 0.0;//chi2
  int nFitParam_f = 0.0;//chi2
  
  int nBins_p = 0;
  int nBins_f = 0;
  RooAbsPdf *pdfPass = _work->pdf("pdfPass");
  RooAbsPdf *pdfFail = _work->pdf("pdfFail");
    
  
  if( mcTruth ) {
    _work->var("nBkgP")->setVal(0); _work->var("nBkgP")->setConstant();
    _work->var("nBkgF")->setVal(0); _work->var("nBkgF")->setConstant();
    if( _work->var("sosP")   ) { _work->var("sosP")->setVal(0);
      _work->var("sosP")->setConstant(); }
    if( _work->var("sosF")   ) { _work->var("sosF")->setVal(0);
      _work->var("sosF")->setConstant(); }
    if( _work->var("acmsP")  ) _work->var("acmsP")->setConstant();
    if( _work->var("acmsF")  ) _work->var("acmsF")->setConstant();
    if( _work->var("betaP")  ) _work->var("betaP")->setConstant();
    if( _work->var("betaF")  ) _work->var("betaF")->setConstant();
    if( _work->var("gammaP") ) _work->var("gammaP")->setConstant();
    if( _work->var("gammaF") ) _work->var("gammaF")->setConstant();
  }

  /// FC: seems to be better to change the actual range than using a fitRange in the fit itself (???)
  /// FC: I don't know why but the integral is done over the full range in the fit not on the reduced range
  _work->var("x")->setRange(_xFitMin,_xFitMax);
  _work->var("x")->setRange("fitMassRange",_xFitMin,_xFitMax);
  
  RooFitResult* resPass = pdfPass->fitTo(*_work->data("hPass"),Minos(_useMinos), SumW2Error(kTRUE),Save(),Range("fitMassRange"));
  //RooFitResult* resPass = pdfPass->fitTo(*_work->data("hPass"), Minimizer("Minuit2", "MIGRAD"), Minos(_useMinos), Strategy(2), SumW2Error(kTRUE),Save(),Range("fitMassRange"));
  //RooFitResult* resPass = pdfPass->fitTo(*_work->data("hPass"),Minos(_useMinos),SumW2Error(kTRUE),Save());
  
  //if( isMC == 1 ) resPass = pdfPass->fitTo(*_work->data("hPass"), Minimizer("Minuit2", "MIGRAD"), Minos(_useMinos), Strategy(2), SumW2Error(kTRUE),Save(),Range("fitMassRange"));
  //else resPass = pdfPass->fitTo(*_work->data("hPass"), Minimizer("Minuit2", "MIGRAD"), Minos(_useMinos), Strategy(2), SumW2Error(kFALSE),Save(),Range("fitMassRange"));
 
  //RooFitResult* resPass = pdfPass->fitTo(*_work->data("hPass"), Minimizer("Minuit2", "MIGRAD"), Minos(_useMinos), Strategy(2), SumW2Error(kFALSE),Save(),Range("fitMassRange"));
  
  if( _fixSigmaFtoSigmaP ) {
    _work->var("sigmaF")->setVal( _work->var("sigmaP")->getVal() );
    _work->var("sigmaF")->setConstant();
  }

   
  RooFitResult* resFail = pdfFail->fitTo(*_work->data("hFail"),Minos(_useMinos), SumW2Error(kTRUE),Save(),Range("fitMassRange"));
  //RooFitResult* resFail = pdfFail->fitTo(*_work->data("hFail"), Minimizer("Minuit2", "MIGRAD"), Minos(_useMinos), Strategy(2), SumW2Error(kTRUE),Save(),Range("fitMassRange"));
  //RooFitResult* resFail = pdfFail->fitTo(*_work->data("hFail"),Minos(_useMinos), Minimizer("Minuit2", "MIGRAD"), SumW2Error(kTRUE),Save(),Range("fitMassRange"));
  //RooFitResult* resFail = pdfFail->fitTo(*_work->data("hFail"),Minos(_useMinos),SumW2Error(kTRUE),Save());

  //if( isMC == 1 ) resFail = pdfFail->fitTo(*_work->data("hFail"), Minimizer("Minuit2", "MIGRAD"), Minos(_useMinos), Strategy(2), SumW2Error(kTRUE),Save(),Range("fitMassRange"));
  //else resFail = pdfFail->fitTo(*_work->data("hFail"), Minimizer("Minuit2", "MIGRAD"), Minos(_useMinos), Strategy(2), SumW2Error(kFALSE),Save(),Range("fitMassRange"));
  //RooFitResult*  resFail = pdfFail->fitTo(*_work->data("hFail"), Minimizer("Minuit2", "MIGRAD"), Minos(_useMinos), Strategy(2), SumW2Error(kFALSE),Save(),Range("fitMassRange"));
  
  nFitParam_p = resPass->floatParsFinal().getSize();
  nFitParam_f = resFail->floatParsFinal().getSize();
  // nChi2_p = Chi2perNDF_AP(_work->var("x"), pdfPass, _work->data("hPass"), 8, 100);//chi2
  // nChi2_f = Chi2perNDF_AP(_work->var("x"), pdfFail, _work->data("hFail"), 8, 100);//chi2
  //nBins_p = _work->data("hPass")->GetXaxis()->GetNbins();
  nBins_p = _work->data("hPass")->numEntries();
  nBins_f = _work->data("hFail")->numEntries();
   //  nChi2_p = Chi2perNDF_AP(_work->var("x"), pdfPass, _work->data("hPass"), nFitParam_p, 100);//chi2
  nChi2_p = Chi2perNDF_AP(_work->var("x"), pdfPass, _work->data("hPass"), nFitParam_p, nBins_p);//chi2
  // nChi2_f = Chi2perNDF_AP(_work->var("x"), pdfFail, _work->data("hFail"), nFitParam_f, 100);//chi2
  nChi2_f = Chi2perNDF_AP(_work->var("x"), pdfFail, _work->data("hFail"), nFitParam_f, nBins_f);//chi2


  RooPlot *pPass = _work->var("x")->frame(60,120);
  RooPlot *pFail = _work->var("x")->frame(60,120);
  pPass->SetTitle("passing probe");
  pFail->SetTitle("failing probe");
  pPass->SetName("M_{ee} in GeV");
  pFail->SetName("M_{ee} in GeV");
  pPass->GetXaxis()->SetTitle("Tag-Probe Mass (GeV/c^{2})");
  pFail->GetXaxis()->SetTitle("Tag-Probe Mass (GeV/c^{2})");

  
  _work->data("hPass") ->plotOn( pPass,Name("data") );
  _work->pdf("pdfPass")->plotOn( pPass, LineColor(kRed), Name("pdf") );
  _work->pdf("pdfPass")->plotOn( pPass, Components("bkgPass"),LineColor(kBlue),LineStyle(kDashed), Name("pdf1"));
  //_work->pdf("pdfPass")->plotOn( pPass, Components("sigGaussPass"),LineColor(kOrange),LineStyle(kDashed), Name("pdf3"));
  //_work->pdf("pdfPass")->plotOn( pPass, Components("sigPass"),LineColor(kGreen),LineStyle(kDashed), Name("pdf2"));
  _work->data("hPass") ->plotOn( pPass );
  
  _work->data("hFail") ->plotOn( pFail,Name("data") );
  _work->pdf("pdfFail")->plotOn( pFail, LineColor(kRed),Name("pdf"));
  _work->pdf("pdfFail")->plotOn( pFail, Components("bkgFail"),LineColor(kBlue),LineStyle(kDashed), Name("pdf1"));
  //_work->pdf("pdfFail")->plotOn( pFail, Components("sigGaussFail"),LineColor(kOrange),LineStyle(kDashed), Name("pdf3"));
  //_work->pdf("sigPhysFail")->plotOn( pFail, LineColor(kGreen) );
  //_work->pdf("pdfFail")->plotOn( pFail, Components("sigFail"),LineColor(kGreen),LineStyle(kDashed), Name("pdf2"));
  _work->data("hFail") ->plotOn( pFail );

  TCanvas c_pass("c_pass","c_pass",1100,768);
  // c.Divide(2,1);//3,1
  //TPad *padText = (TPad*)c.GetPad(1);
  //textParForCanvas( resPass,resFail, padText );
  //c.cd(1);
  pPass->Draw();
  //legend->Draw("same");
  //c.Update();
  TCanvas c_fail("c_fail","c_fail",1100,768);
  //c.cd(2);
  pFail->Draw();
  //legend->Draw("same");
  //c.Update();
  TCanvas res_para("res_para","res_para",1100,768);
  res_para.Divide(2,1);
  TPad *padText = (TPad*)res_para.GetPad(1);
  //  textParForCanvas( resPass,resFail, padText );
  textParForCanvas( resPass,resFail, nChi2_p, nChi2_f, padText ); //chi2


  _fOut->cd();
  //  pPass->Write();
  // pFail->Write();

  c_pass.Write(TString::Format("%s_Canv_pass",_histname_base.c_str()),TObject::kOverwrite);
  c_fail.Write(TString::Format("%s_Canv_fail",_histname_base.c_str()),TObject::kOverwrite);
  res_para.Write(TString::Format("%s_Canv_para",_histname_base.c_str()),TObject::kOverwrite);
  resPass->Write(TString::Format("%s_resP",_histname_base.c_str()),TObject::kOverwrite);
  resFail->Write(TString::Format("%s_resF",_histname_base.c_str()),TObject::kOverwrite);

  
}

/////// Stupid parameter dumper /////////
//void tnpFitter::textParForCanvas(RooFitResult *resP, RooFitResult *resF,TPad *p) {
void tnpFitter::textParForCanvas(RooFitResult *resP, RooFitResult *resF, double pPass_chi, double pFail_chi, TPad *p){ //chi2

  double eff = -1;
  double e_eff = 0;

  RooRealVar *nSigP = _work->var("nSigP");
  RooRealVar *nSigF = _work->var("nSigF");
  
  double nP   = nSigP->getVal();
  double e_nP = nSigP->getError();
  double nF   = nSigF->getVal();
  double e_nF = nSigF->getError();
  double nTot = nP+nF;
  if(nP == 0 || nF == 0){
    eff = 0.0;
    e_eff = 0.0;}
  else{
    eff = nP / (nP+nF);
    e_eff = 1./(nTot*nTot) * sqrt( nP*nP* e_nF*e_nF + nF*nF * e_nP*e_nP );}

  TPaveText *text1 = new TPaveText(0,0.8,1,1);
  text1->SetFillColor(0);
  text1->SetBorderSize(0);
  text1->SetTextAlign(12);

  text1->AddText(TString::Format("* fit status pass: %d, fail : %d",resP->status(),resF->status()));
  text1->AddText(TString::Format("* chisq/Ndf  pass: %1.4f, fail : %1.4f", pPass_chi, pFail_chi));
  text1->AddText(TString::Format("* eff = %1.4f #pm %1.4f",eff,e_eff));

  //  text->SetTextSize(0.06);

  //  text->AddText("* Passing parameters");
  TPaveText *text = new TPaveText(0,0,1,0.8);
  text->SetFillColor(0);
  text->SetBorderSize(0);
  text->SetTextAlign(12);
  text->AddText("    --- parmeters " );
  RooArgList listParFinalP = resP->floatParsFinal();
  for( int ip = 0; ip < listParFinalP.getSize(); ip++ ) {
    TString vName = listParFinalP[ip].GetName();
    text->AddText(TString::Format("   - %s \t= %1.4f #pm %1.4f",
				  vName.Data(),
				  _work->var(vName)->getVal(),
				  _work->var(vName)->getError() ) );
  }

  //  text->AddText("* Failing parameters");
  RooArgList listParFinalF = resF->floatParsFinal();
  for( int ip = 0; ip < listParFinalF.getSize(); ip++ ) {
    TString vName = listParFinalF[ip].GetName();
    text->AddText(TString::Format("   - %s \t= %1.4f #pm %1.4f",
				  vName.Data(),
				  _work->var(vName)->getVal(),
				  _work->var(vName)->getError() ) );
  }

  p->cd();
  text1->Draw();
  text->Draw();
}

double tnpFitter::Chi2perNDF_AP(RooRealVar *mass, RooAbsPdf *pdf, RooAbsData *data, int nFitParam, int bins){//, double chi2){
  //chi2
  double chi2;
  std::cout<<"Inside chi 2 calculation"<<std::endl;
  int ndf;
  RooPlot *plot = mass->frame();//to convert pdf to curve                                                     
  data->plotOn(plot,Name("data"),Binning(bins));
  pdf->plotOn(plot,Name("pdf"));
  
  
  RooCurve* curve = (RooCurve*) plot->findObject("pdf", RooCurve::Class());
  RooHist* hist = (RooHist*) plot->findObject("data", RooHist::Class()) ;
  std::cout<<"Loaded the Hist and pdf"<<std::endl;
  Int_t i = 0;
  Int_t np = hist->GetN();
  Double_t x,y,xl,xh ;
  Double_t xstart,xstop ;
#if ROOT_VERSION_CODE >= ROOT_VERSION(4,0,1)
  curve->GetPoint(0,xstart,y) ;
  curve->GetPoint(curve->GetN()-1,xstop,y) ;
#else
  const_cast<RooCurve*>(curve)->GetPoint(0,xstart,y) ;
  const_cast<RooCurve*>(curve)->GetPoint(curve->GetN() - 1,xstop,y) ;
#endif
  Int_t nbin(0) ;
  Int_t non0bin(0) ;
  chi2=0;
  for (i=0 ; i<np ; i++) {
    hist->GetPoint(i,x,y) ;
    xl = x - hist->GetEXlow()[i] ;
    xh = x + hist->GetEXhigh()[i] ;
    
    if (xl < xstart || xstop < xh) continue ;
    nbin++ ;
    Double_t avg = curve->average(xl, xh);
    Double_t avg2 = 0.5 * (curve->average(xl, x) + curve->average(x, xh));
    if (avg + avg2 > 0 &&
        (avg2 - avg) / (avg2 + avg) > 0.1) {
      avg = curve->interpolate(x);
    }
    Double_t norm = (xh - xl) / plot->getFitRangeBinW();
    y *= norm;
    avg *= norm;
    double dy=hist->GetErrorY(i);
    if (y != 0) {
      Double_t resid = y - avg;
      chi2 += pow(resid/dy,2) ;
      std::cout<<"y ="<<y<<"avg ="<<avg<<"and resid ="<<resid<<std::endl;
      non0bin++;
 
    }
  }
  ndf=non0bin -nFitParam;
  std::cout<<"Number of degrees of freedom"<<ndf<<std::endl;
  std::cout<<"Chi2/ndf =" <<chi2/ndf<<std::endl;
  return chi2/ndf;
}
