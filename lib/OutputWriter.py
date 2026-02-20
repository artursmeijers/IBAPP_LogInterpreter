import csv
import os

def OutputWriter(FieldRecord, FieldID, fieldName, output_path, Gantry, Couch, RangeShifter):
    """Writes the processed field record to a CSV file."""
    
    # Unpack the record
    SpotEnergyList = list(FieldRecord[0])
    SpotXPosList = list(FieldRecord[1])
    SpotYPosList = list(FieldRecord[2])
    SpotMUList = list(FieldRecord[3])
    SpotStartTimeList = list(FieldRecord[4])
    SpotDurationList = list(FieldRecord[5])
    
    # Combine into a columnar format
    FieldOutput = [SpotEnergyList, SpotXPosList, SpotYPosList, SpotMUList, SpotStartTimeList, SpotDurationList]
    FieldOutputInCol = list(zip(*FieldOutput))

    # Define headers for the CSV
    headers = ['Energy [MeV]', 'X Position [mm]', 'Y Position [mm]', 'Monitor Units [MU]', 'Start Time', 'Duration [ms]']

    # Write to file
    if RangeShifter:
        RS="with"
    else:
        RS="without"
        
    filename = os.path.join(output_path, f'{FieldID}_{fieldName}_FieldRecord_G{Gantry}_C{Couch}_{RS}RS.csv')
    with open(filename, 'w', newline='') as FieldOutputFile:
        writer = csv.writer(FieldOutputFile, delimiter=',')
        writer.writerow(headers)
        writer.writerows(FieldOutputInCol)
