import os
import glob
import csv

def CorrectionFactor(field_path):
    beam_file = glob.glob(os.path.join(field_path, 'beam.*.csv'))[0]
    
    data = {}
    with open(beam_file) as f:
        reader = csv.reader(f)
        for row in reader:
            if len(row) > 2 and row[0] in ['doseCorrectionFactor', 'temperature', 'pressure', 'referenceTemperature', 'referencePressure']:
                data[row[0]] = float(row[2])

    temp_correction = (data['temperature'] / data['referenceTemperature']) * (data['referencePressure'] / data['pressure'])
    correction_factor = data['doseCorrectionFactor'] * (1 / temp_correction)
    
    return correction_factor
