import pydicom as dicom
import numpy as np

def PlanCreator(plan, FieldRecord, FieldID):
    """
    Modifies an existing DICOM RTPLAN object in-place.

    This version follows the user's guidance to cycle over existing control
    points and replace only the relevant information, preserving the original
    DICOM structure and the logged order of energy layers.
    """
    # --- 1. Unpack log data ---
    spotEnergy, spotXPos, spotYPos, spotMU = FieldRecord[:4]

    ion_beam = plan.IonBeamSequence[FieldID]

    # --- 2. Get Unique Energy Layers, PRESERVING ORIGINAL LOG ORDER ---
    # This logic mimics the original working script.
    setOfEnergies = []
    if spotEnergy:
        # Start with the first energy
        setOfEnergies.append(spotEnergy[0])
        # Add subsequent energies only if they are different from the last one added
        for energy_value in spotEnergy[1:]:
            if energy_value != setOfEnergies[-1]:
                setOfEnergies.append(energy_value)
    
    numberOfLayers = len(setOfEnergies)

    # Verify that the original plan has enough control points for the new data.
    if len(ion_beam.IonControlPointSequence) < numberOfLayers * 2:
        print(f"ERROR: The log data contains {numberOfLayers} energy layers, but the DICOM plan only has control points for {len(ion_beam.IonControlPointSequence) / 2}. Cannot proceed.")
        return plan # Return the plan unmodified

    # --- 3. Modify existing control points IN-PLACE ---
    cumulative_meterset_weight = 0.0
    for i in range(numberOfLayers):
        current_energy = setOfEnergies[i]
        
        # Gather all spot data for the current energy layer
        indices = [idx for idx, e in enumerate(spotEnergy) if e == current_energy]
        layer_mu = [spotMU[idx] for idx in indices]
        layer_spot_pos = [val for idx in indices for val in (spotXPos[idx], spotYPos[idx])]
        layer_spot_count = len(layer_mu)

        # Get direct references to the two control points for this layer
        cp1 = ion_beam.IonControlPointSequence[i * 2]
        cp2 = ion_beam.IonControlPointSequence[i * 2 + 1]

        # --- Overwrite ONLY the necessary fields for this layer ---
        # Control Point 1 (Start of layer)
        cp1.CumulativeMetersetWeight = cumulative_meterset_weight
        cp1.NominalBeamEnergy = current_energy
        cp1.NumberOfScanSpotPositions = layer_spot_count
        cp1.ScanSpotPositionMap = layer_spot_pos
        cp1.ScanSpotMetersetWeights = layer_mu

        # Update the cumulative weight for the next control point
        cumulative_meterset_weight += sum(layer_mu)

        # Control Point 2 (End of layer)
        cp2.CumulativeMetersetWeight = cumulative_meterset_weight
        cp2.NominalBeamEnergy = current_energy
        cp2.NumberOfScanSpotPositions = layer_spot_count
        cp2.ScanSpotPositionMap = layer_spot_pos
        cp2.ScanSpotMetersetWeights = list(np.zeros(layer_spot_count))

    # --- 4. Clean up and Finalize ---
    # Delete any unused control points from the end of the original plan's sequence.
    # This handles cases where the log file has fewer layers than the original plan.
    del ion_beam.IonControlPointSequence[numberOfLayers*2:]

    # Update the total number of control points for the beam
    ion_beam.NumberOfControlPoints = numberOfLayers * 2

    # Update the final meterset weights for the beam and the fraction
    ion_beam.FinalCumulativeMetersetWeight = cumulative_meterset_weight
    plan.FractionGroupSequence[0].ReferencedBeamSequence[FieldID].BeamMeterset = cumulative_meterset_weight

    # --- 5. Return the modified plan object ---
    return plan