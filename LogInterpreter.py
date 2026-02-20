__project__ = "Log Interpreter"
__author__ = "arturs.meijers@outlook.com"
__version__ = "10.1"

# updated to save FieldRecords with Gantry angle, Couch Angle and RangeShifter info. 
# dicom_read and dicom_write function in pydicom changed. Now dcmread and dcmwrite are used

import os
import time
import pydicom as dicom
import glob

from lib import CleanOutput, ContentStructure, CorrectionFactor,NozzleWET, RangeAtDegrader, EnergyAtIso, SpotReader,FileList, OutputWriter, PlanCreator



# ==============================================================================
# User Settings
# ==============================================================================
# Define the Structure Set UID to be used in the output DICOM plan.
# Example: "1.2.752.243.1.1.20200129095559337.1970.10282"
StructureSetUID = "1.2.752.243.1.1.20200129095559337.1970.10282"

# Set to 'yes' to generate the full DICOM RTPLAN file from the logs.
FullPlanDICOM = "yes"

# Set to 'yes' to generate a CSV file detailing the full delivery sequence.
FullPlanCSV = "yes"

# Set to 'yes' to replace the ReferencedSOPInstanceUID in the DICOM plan.
ReplaceRSUID = "no"
# ==============================================================================

def main():
    start_time = time.time()
    print("Starting log analysis sequence")

    # --- Configuration ---
    root_path = os.path.dirname(os.path.abspath(__file__))
    input_path = os.path.join(root_path, 'input')
    output_path = os.path.join(root_path, 'output')

    # --- Plan Information ---
    plan_input_file = glob.glob(os.path.join(input_path, '*.dcm'))
    if not plan_input_file:
        print("FATAL ERROR: No DICOM plan file found in 'input' directory.")
        return
    # plan_input = dicom.read_file(plan_input_file[0])
    plan_input = dicom.dcmread(plan_input_file[0])
    patientName = plan_input.PatientName
    planName = plan_input.RTPlanLabel

    print(f"\nAnalyzing data for\n    Patient :        {patientName}\n    Plan    :        {planName}\n")

    # --- Output Definitions ---
    print("Definition of outputs:\n")
    if FullPlanDICOM == 'yes':
        print("Creating a single, full DICOM plan from logs")
    if FullPlanCSV == 'yes':
        print("Writing a delivery sequence CSV file for each field")
    print("\n")

    # --- Main Processing ---
    CleanOutput.CleanOutput(output_path)
    fieldNameList,gantryAngleList,couchAngleList,rangeShifterList = ContentStructure.ContentStructure(input_path)

    print(f"Total number of fields : {len(fieldNameList)}\n")

    # Load the plan object once before the loop
    plan_for_modification = None
    if FullPlanDICOM == 'yes':
        plan_for_modification = dicom.dcmread(plan_input_file[0], force=True)

    for field_index, fieldName in enumerate(fieldNameList):
        print(f"Processing Field {field_index + 1} ({fieldName}): Gantry Angle = {gantryAngleList[field_index]}, Couch Angle = {couchAngleList[field_index]} ... ")
        field_path = os.path.join(input_path, fieldName)

        fileList = FileList.FileList(field_path)
        layerList, _, ICX_OffsetList, ICY_OffsetList = RangeAtDegrader.RangeAtDegrader(field_path)
        _, energyList = EnergyAtIso.EnergyAtIso(field_path)
        MUIC2 = NozzleWET.MUIC2(field_path)
        correctionFactor = CorrectionFactor.CorrectionFactor(field_path)
        SADX, SADY, IcToIsoX, IcToIsoY = NozzleWET.SAD(field_path)

        field_record_in_col = []
        for i, file_path in enumerate(fileList):
            layer_record = SpotReader.SpotReader(
                file_path, MUIC2, correctionFactor, 0, layerList, energyList,
                SADX, SADY, IcToIsoX, IcToIsoY, ICX_OffsetList[i], ICY_OffsetList[i]
            )
            if layer_record:
                field_record_in_col.extend(list(zip(*layer_record)))

        if not field_record_in_col:
            print(f"Field {field_index + 1} has no data to process. Skipping.")
            continue

        FieldRecord = list(zip(*field_record_in_col))

        if FullPlanDICOM == 'yes' and plan_for_modification:
            # Pass the plan object to be modified, and receive the modified version back
            plan_for_modification = PlanCreator.PlanCreator(
                plan_for_modification, FieldRecord, field_index
            )
        if FullPlanCSV == 'yes':
            OutputWriter.OutputWriter(FieldRecord, field_index, fieldName, output_path, 
                                      gantryAngleList[field_index],couchAngleList[field_index], rangeShifterList[field_index])

        print(f"Field {field_index + 1} processed")

    # --- Final Step: Save the single, fully modified DICOM plan ---
    if FullPlanDICOM == 'yes' and plan_for_modification:
        output_filename = os.path.join(output_path, 'FullPlan.LogBased.dcm')
        try:
            # Finalize metadata on the complete plan object
            plan_for_modification.SOPInstanceUID = dicom.uid.generate_uid()
            plan_for_modification.ApprovalStatus = "UNAPPROVED"
            if not plan_for_modification.RTPlanLabel.endswith('_log.b'):
                plan_for_modification.RTPlanLabel += '_log.b'
            if ReplaceRSUID == 'yes':
                 if hasattr(plan_for_modification, 'ReferencedStructureSetSequence') and plan_for_modification.ReferencedStructureSetSequence:
                    plan_for_modification.ReferencedStructureSetSequence[0].ReferencedSOPInstanceUID = StructureSetUID

            dicom.dcmwrite(output_filename, plan_for_modification)
            print(f"\nSuccessfully created final DICOM plan at: {output_filename}")
        except Exception as e:
            print(f"\nFATAL ERROR: Could not write final DICOM file. Reason: {e}")

    print("\nLog interpretation completed")
    print(f'Executed in : {time.time() - start_time:.2f} seconds\n')

if __name__ == '__main__':
    main()


