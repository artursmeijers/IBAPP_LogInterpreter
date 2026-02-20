import os
import pydicom as dicom
import glob 

def ContentStructure(input_path):
    listOfLogFields = [name for name in os.listdir(input_path) if os.path.isdir(os.path.join(input_path, name))]
    
    plan_file = glob.glob(os.path.join(input_path, '*.dcm'))
    if not plan_file:
        raise FileNotFoundError("No DICOM plan file found in the input directory.")
        
    plan = dicom.dcmread(plan_file[0])
    numberOfDicomFields = int(plan.FractionGroupSequence[0].NumberOfBeams)
    numberOfLogFields = len(listOfLogFields)
    
    if numberOfDicomFields == numberOfLogFields:
        fieldNameList = [plan.IonBeamSequence[field].BeamName for field in range(numberOfDicomFields)]
        gantryAngleList = [int(plan.IonBeamSequence[field].IonControlPointSequence[0].GantryAngle) for field in range(numberOfDicomFields)]
        couchAngleList = [int(plan.IonBeamSequence[field].IonControlPointSequence[0].PatientSupportAngle) for field in range(numberOfDicomFields)]
        rangeShifterList = [bool(plan.IonBeamSequence[field].NumberOfRangeShifters) for field in range(numberOfDicomFields)]
    else:
        raise ValueError(f"Number of fields does not match between DICOM plan ({numberOfDicomFields}) and log folders ({numberOfLogFields}).")

    return fieldNameList,gantryAngleList,couchAngleList,rangeShifterList
