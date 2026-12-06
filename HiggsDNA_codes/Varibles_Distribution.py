from higgs_dna.workflows.skeleton import HggSkeletonProcessor
from higgs_dna.systematics import object_systematics as available_object_systematics
from higgs_dna.systematics import object_corrections as available_object_corrections
from higgs_dna.systematics import weight_systematics as available_weight_systematics
from higgs_dna.systematics import weight_corrections as available_weight_corrections
from higgs_dna.systematics import apply_systematic_variations_object_level
from higgs_dna.selections.photon_selections import photon_preselection
from higgs_dna.selections.lumi_selections import select_lumis
from higgs_dna.utils.dumping_utils import diphoton_list_to_pandas, dump_pandas
from higgs_dna.utils.misc_utils import trigger_match, delta_r_with_ScEta
from higgs_dna.tools.SC_eta import add_photon_SC_eta
from higgs_dna.tools.flow_corrections import apply_flow_corrections_to_photons
from higgs_dna.tools.EcalBadCalibCrystal_events import remove_EcalBadCalibCrystal_events
from higgs_dna.tools.sigma_m_tools import compute_sigma_m
from typing import Any, Dict, List, Optional
import awkward as ak
import awkward
import logging
import warnings
import numpy
import sys
from coffea.analysis_tools import Weights
import uproot
logger = logging.getLogger(__name__)


class Varibles_Distribution_Processor(HggSkeletonProcessor):
    def __init__(
        self,
        metaconditions: Dict[str, Any],
        systematics: Dict[str, List[Any]] = None,
        corrections: Optional[Dict[str, List[str]]] = None,
        apply_trigger: bool = False,
        output_location: Optional[str] = None,
        taggers: Optional[List[Any]] = None,
        nano_version: int = None,
        bTagEffFileName: Optional[str] = None,
        trigger_group: str = ".*SingleEle.*",
        analysis: str = "tagAndProbe",
        applyCQR: bool = False,
        skipJetVetoMap: bool = False,
        year: Optional[Dict[str, List[str]]] = None,
        fiducialCuts: str = "classical",
        doDeco: bool = False,
        Smear_sigma_m: bool = False,
        doFlow_corrections: bool = False,
        validate_with_electrons: bool = False,
        output_format: str = "parquet",
    ) -> None:
        if validate_with_electrons:
            raise ValueError(f"Validation with electrons is not supported in {self.__class__.__name__}")
        super().__init__(
            metaconditions,
            systematics=systematics,
            corrections=corrections,
            apply_trigger=apply_trigger,
            nano_version=nano_version,
            bTagEffFileName=bTagEffFileName,
            output_location=output_location,
            taggers=taggers,
            trigger_group=".*SingleEle.*",
            analysis="tagAndProbe",
            applyCQR=applyCQR,
            skipJetVetoMap=False,
            year=year if year is not None else {},
            fiducialCuts=fiducialCuts,
            doDeco=doDeco,
            Smear_sigma_m=Smear_sigma_m,
            doFlow_corrections=doFlow_corrections,
            validate_with_electrons=validate_with_electrons,
            output_format=output_format
        )

        self.prefixes = {"tag": "tag", "probe": "probe"}

    def process(self, events: ak.Array) -> Dict[Any, Any]:

        dataset_name = events.metadata["dataset"]

        # data or mc?
        self.data_kind = "mc" if "GenPart" in ak.fields(events) else "data"

        # we need ScEta for corrections and systematics, it is present in NanoAODv13+ and can be calculated using PV for older versions
        events["Photon"] = add_photon_SC_eta(events.Photon, events.PV)

        # read which systematics and corrections to process
        try:
            correction_names = self.corrections[dataset_name]
        except KeyError:
            correction_names = []
        try:
            systematic_names = self.systematics[dataset_name]
        except KeyError:
            systematic_names = []

        # If --Smear-sigma_m == True and no Smearing correction in .json for MC throws an error, since the pt scpectrum need to be smeared in order to properly calculate the smeared sigma_m_m
        if (
            self.data_kind == "mc"
            and self.Smear_sigma_m
            and ("Smearing_Trad" not in correction_names and "Smearing_IJazZ" not in correction_names and "Smearing2G_IJazZ" not in correction_names)
        ):
            warnings.warn(
                "Smearing_Trad or Smearing_IJazZ or Smearing2G_IJazZ should be specified in the corrections field in .json in order to smear the mass!"
            )
            sys.exit(0)

        # save raw pt if we use scale/smearing corrections
        s_or_s_applied = False
        s_or_s_ele_applied = False

        for correction in correction_names:
            if "scale" or "smearing" in correction.lower():
                if "Electron" in correction:
                    s_or_s_ele_applied = True
                else:
                    s_or_s_applied = True
        if s_or_s_applied:
            events["Photon"] = ak.with_field(events.Photon, ak.copy(events.Photon.pt), "pt_raw")
        if s_or_s_ele_applied:
            events["Electron"] = ak.with_field(events.Electron, ak.copy(events.Electron.pt), "pt_raw")

        # Since now we are applying Smearing term to the sigma_m_over_m i added this portion of code
        # specially for the estimation of smearing terms for the data events [data pt/energy] are not smeared!
        if self.data_kind == "data" and self.Smear_sigma_m:
            if "Scale_Trad" in correction_names:
                correction_name = "Smearing_Trad"
            elif "Scale_IJazZ" in correction_names:
                correction_name = "Smearing_IJazZ"
            elif "Scale2G_IJazZ" in correction_names:
                correction_name = "Smearing2G_IJazZ"
            else:
                logger.info('Specify a scale correction for the data in the corrections field in .json in order to smear the mass!')
                sys.exit(0)

            logger.info(
                f"\nApplying correction {correction_name} to dataset {dataset_name}\n"
            )
            varying_function = available_object_corrections[correction_name]
            events = varying_function(events=events,year=self.year[dataset_name][0])

        for correction_name in correction_names:
            if correction_name in available_object_corrections.keys():
                logger.info(
                    f"\nApplying correction {correction_name} to dataset {dataset_name}\n"
                )
                varying_function = available_object_corrections[correction_name]
                events = varying_function(events=events, year=self.year[dataset_name][0])
            elif correction_name in available_weight_corrections:
                # event weight corrections will be applied after photon preselection / application of further taggers
                continue
            else:
                # may want to throw an error instead, needs to be discussed
                warnings.warn(f"Could not process correction {correction_name}.")
                continue

        original_photons = events.Photon

        # Computing the normalizing flow correction
        if self.data_kind == "mc" and self.doFlow_corrections:
            original_photons = apply_flow_corrections_to_photons(
                original_photons,
                events,
                self.meta,
                self.year[dataset_name][0],
                self.add_photonid_mva_run3,
                logger
            )
            print(original_photons.fields)

        # Add additional collections if object systematics should be applied
        collections = {
            "Photon": original_photons,
        }

        # Apply the systematic variations.
        collections = apply_systematic_variations_object_level(
            systematic_names,
            events,
            self.year[dataset_name][0],
            logger,
            available_object_systematics,
            available_weight_systematics,
            collections
        )

        original_photons = collections["Photon"]

        # Write systematic variations to dicts
        photons_dct = {}
        photons_dct["nominal"] = original_photons

        logger.debug(original_photons.systematics.fields)

        for systematic in original_photons.systematics.fields:
            for variation in original_photons.systematics[systematic].fields:
                photons_dct[f"{systematic}_{variation}"] = original_photons.systematics[
                    systematic
                ][variation]

        for variation, photons in photons_dct.items():
            logger.debug(f"Variation: {variation}")

            if variation == "nominal":
                do_variation = "nominal"

            if self.chained_quantile is not None:
                photons = self.chained_quantile.apply(photons, events)

            # recompute photonid_mva on the fly
            if self.photonid_mva_EB and self.photonid_mva_EE:
                photons = self.add_photonid_mva(photons, events)


            photon_cut = "(photons.isScEtaEB | photons.isScEtaEE) & (photons.pt > 25.) & (abs(photons.ScEta) < 2.5)"
            photons = photons[eval(photon_cut)]


            preselection_cut = photon_preselection(
                self, photons, events, electron_veto=True, revert_electron_veto=False, year=self.year[dataset_name][0])
            photons["preselection"] = preselection_cut
            photons = photons[preselection_cut]
            
            if self.data_kind == "mc":
                photons["weight"] = events["genWeight"]
                photons = photons[photons.genPartFlav == 1]
                photons = photons[photons.genPartIdx != -1]
                gen_indices = photons.genPartIdx
                gen_particles = events.GenPart[gen_indices]
                is_from_Z = events.GenPart.pdgId[gen_particles.genPartIdxMother] == 25
                photons["is_from_Z"] = is_from_Z
                photons["statusFlags"] = gen_particles.statusFlags
                photons["pdgId"] = gen_particles.pdgId
                photons["genPartId"] = photons.genPartIdx
               

            # other event related variables need to be added before the tag&probe combination
            # nPV just for validation of pileup reweighting
            photons["nPV"] = events.PV.npvs
            photons["fixedGridRhoAll"] = events.Rho.fixedGridRhoAll

            # performing the weight corrections after the preselctions
            if self.data_kind == "mc":

                event_weights = Weights(size=len(events))
                event_weights._weight = numpy.array(events.genWeight)

                # corrections to event weights:
                for correction_name in correction_names:
                    if correction_name in available_weight_corrections:
                        logger.info(
                            f"Adding correction {correction_name} to weight collection of dataset {dataset_name}"
                        )
                        varying_function = available_weight_corrections[
                            correction_name
                        ]

                        event_weights = varying_function(
                            events=events,
                            photons=events.Photon,
                            weights=event_weights,
                            dataset_name=dataset_name,
                            year=self.year[dataset_name][0],
                        )

                # systematic variations of event weights go to nominal output dataframe:
                if do_variation == "nominal":
                    for systematic_name in systematic_names:
                        if systematic_name in available_weight_systematics:
                            logger.info(
                                f"Adding systematic {systematic_name} to weight collection of dataset {dataset_name}"
                            )
                            varying_function = available_weight_systematics[
                                systematic_name
                            ]
                            event_weights = varying_function(
                                events=events,
                                photons=events.Photon,
                                weights=event_weights,
                                dataset_name=dataset_name,
                                year=self.year[dataset_name][0],
                            )
                
                events["weight"] = events["genWeight"]
                event_weights._weight = (events["genWeight"]*event_weights.weight())
                events["totWeight"] = event_weights.weight()
                pt = ak.flatten(photons.pt)
                eta = ak.flatten(photons.eta)
                ScEta = ak.flatten(photons.ScEta)
                r9 = ak.flatten(photons.r9)
                Weight = ak.flatten( (events.weight) * awkward.ones_like(photons.pt))
                totWeight = ak.flatten((events.totWeight) * awkward.ones_like(photons.pt))
                is_from_Z = ak.flatten(photons.is_from_Z)
                statusFlags = ak.flatten(photons.statusFlags)
                rho = ak.flatten(photons.fixedGridRhoAll)
                pdgId = ak.flatten(photons.pdgId)
                genPartId = ak.flatten(photons.genPartId)
                


            if self.output_location is not None:
                fname = (
                    events.attrs["@events_factory"]._partition_key.replace(
                        "/", "_"
                    )
                    + ".root"
                )

                subdirs = []
                if "dataset" in events.metadata:
                    subdirs.append(events.metadata["dataset"])
                subdirs.append(variation)
                ofile = self.output_location + f"/{fname}"
                output = uproot.recreate(ofile)
                output["Variables_Distribution"] = {"pt": pt, "Sc_Eta": ScEta,  "eta": eta, "r9" : r9, "Weight" : Weight,"totWeight" : totWeight, "is_from_Z" : is_from_Z, "statusFlags" : statusFlags, "pdgId" : pdgId, "genPartId" : genPartId, "rho" : rho}
                
        return {}

    def process_extra(self, events: ak.Array) -> ak.Array:
        return events, {}

    def postprocess(self, accumulant: Dict[Any, Any]) -> Any:
        pass
