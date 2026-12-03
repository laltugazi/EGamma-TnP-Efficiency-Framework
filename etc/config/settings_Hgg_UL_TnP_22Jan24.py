# General settings
isEB = True
#isEB = False
isPresel=True
#isPresel=False
#flag to be Tested
flags = {
    'passingPresel'   : '(passingPresel == 1)',
    'passingIDMVA'   : '(passingIDMVA == 1)',
    }

if isPresel:
    if isEB:
        baseOutDir = 'your_output_dir'
    else:
       baseOutDir =  'your_output_dir' 
else:
    if isEB:
        baseOutDir = 'your_output_dir'
    else:
        baseOutDir = 'your_output_dir'

#############################################################
######## samples definition  - preparing the samples
#############################################################
### samples are defined in etc/inputs/tnpSampleDef_Hgg_TnP.py
### not: you can setup another sampleDef File in inputs

import etc.inputs.tnpSampleDef_Hgg_TnP_NewMethod as tnpSamples
tnpTreeDir = 'PhotonToRECO'
samplesDef = {
    'data'   : tnpSamples.Moriond2024['output_data_single'].clone(),
    'mcNom'  : tnpSamples.Moriond2024['output_mc_single'].clone(),
}

weightName = 'weight'
if not samplesDef['mcNom' ] is None: samplesDef['mcNom' ].set_weight(weightName)

#for EB
if isEB:
    biningDef = [
        { 'var' : 'probe_sc_abseta' , 'type': 'float', 'bins': [ 0.0, 1.4442] },
        { 'var' : 'probe_pt' , 'type': 'float', 'bins': [18.0, 35.0, 43.0, 47.0,55.0, 65.0, 85.0, 1500.0] },
        { 'var' : 'probe_r9' , 'type': 'float', 'bins': [0.85, 999.0] },
        ]
else:    
    #for EE
    biningDef = [
        { 'var' : 'probe_sc_abseta' , 'type': 'float', 'bins': [1.566, 2.5] },
        { 'var' : 'probe_pt' , 'type': 'float', 'bins': [25.0, 38.0, 43.0, 50.0, 65.0, 1800.0] },
        { 'var' : 'probe_r9' , 'type': 'float', 'bins': [0.8, 0.9] },
        ]
    
###################################################################
########## Cuts definition for all samples
###################################################################

if isPresel:
    cutBase  = 'probe_pixelSeed > 0.5 && tag_pixelSeed > 0.5 && mass > 60.0 && mass < 120.0' 
else:
    cutBase  = 'probe_electronVeto < 0.5 && tag_electronVeto < 0.5 && passingPresel == 1 && mass > 60.0 && mass < 120.0'

additionalCuts = None
#############################################################
########## fitting params to tune fit by hand if necessary
#############################################################

#changing parameters
 
tnpParNomFit = [

    "meanP[0.0,-5.0,5.0]","sigmaP[0.8,0.2,5.0]",
    "meanF[0.0, -2.50, 5.20]","sigmaF[0.2,1.0,5.0]",

    "acmsP[80.0,60.0,120.0]","betaP[0.05, 0.008, 0.15]","gammaP[0.1, -1.0, 1]","peakP[89.0, 89.0, 91.0]",

    "acmsF[60.,50.,120.]","betaF[0.01,0.03,0.15]","gammaF[0.1, -1.0, 1.0]","peakF[89.0, 89., 91.0]",
    ]

#forAltSig
tnpParAltSigFit = [
    "meanP[0.15,-02.2, 3.15]","sigmaP[0.9,0.20,.80]","alphaP[4.0,0.05,10.0]" ,'nP[1,-5,15]',"sigmaP_2[1.8,0.1,5.0]","sosP[0.1,0.0,15.0]",
    "meanF[0.0,-1.80,05.20]","sigmaF[0.80,0.80,5.0]","alphaF[2.0,0.2,10.0]",'nF[1,-15,15]',"sigmaF_2[2.0,0.84,10.0]","sosF[1.0,0.0,15.0]",                         
    "acmsP[85.0,50.,100.]","betaP[0.001, 0.0, 0.085]","gammaP[0.7, -3, 3]","peakP[90.0, 85.0, 92.0]",

    "acmsF[60.,50.,120.]","betaF[0.1,-0.1,0.15]","gammaF[0.03, -2, 2]","peakF[90.0, 88., 92.0]",                   "meanGF[90.0,80.0,100.0]","sigmaGF[1.0,0.0,10.0]",
    "meanGP[91.0,80.0,100.0]","sigmaGP[1.0,0.0,10.0]",
    ]
     
# Original values
tnpParAltBkgFit = [
    "meanP[0.8,-1.0,3.08]","sigmaP[0.2,0.0,4.9]",
    "meanF[0.0,-1.10,5.20]","sigmaF[0.60,0.80,2.0]",
    "a0P[0.850,-1.10,1.00]","a1P[0.85,0.50,1.0]","a2P[0.85,-01.50,1.0]","a3P[.85,-1.5,1.0]",
    "a0F[0.85,-1.0,5.0]","a1F[0.85,-1.10,5.0]","a2F[0.85,-1.0,1.0]","a3F[0.85,-2.0,15.0]",
    ]
