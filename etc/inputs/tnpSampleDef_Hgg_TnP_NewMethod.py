from libPython.tnpClassUtils import tnpSample
import os
import glob
DYToEE2024 = '/eos/cms/store/group/phys_higgs/cmshgg/lgazi/2024_lowmass_final_2/DYto2E_2024/nominal/'
base_dir = '/eos/cms/store/group/phys_higgs/cmshgg/lgazi/2024_lowmass_final_2/'
files_C = glob.glob(base_dir + 'EGammaC2024/nominal/*.root')
files_D = glob.glob(base_dir + 'EGammaD2024/nominal/*.root')
files_E = glob.glob(base_dir + 'EGammaE2024/nominal/*.root')
files_F = glob.glob(base_dir + 'EGammaF2024/nominal/*.root')
files_G = glob.glob(base_dir + 'EGammaG2024/nominal/*.root')
files_H = glob.glob(base_dir + 'EGammaH2024/nominal/*.root')
files_I = glob.glob(base_dir + 'EGammaI2024/nominal/*.root')
#all_era_files = files_D
all_era_files = files_C + files_D + files_E + files_F + files_G + files_H + files_I
print("===> Successfully loaded", len(all_era_files), "data files across Eras C, D, E, F, G, H, I <===")

dy_files = glob.glob(DYToEE2024 + '*.root')
print("===> Successfully loaded", len(dy_files), "DY MC files <===")

Moriond2024 = {
    'output_mc_single' : tnpSample('output_mc_single',
                                     'DUMMY_PATH',

                                    isMC = True, nEvts =  -1 ),
    'output_data_single': tnpSample('output_data_single',
                                    'DUMMY_PATH',
                                    lumi = 36.3e+3 ),

    }
Moriond2024['output_data_single'].path = all_era_files #my_clean_data_files
Moriond2024['output_mc_single'].path = dy_files

