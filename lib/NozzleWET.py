import os
import glob
import csv

def _get_beam_config_value(beam_config_list, key):
    for row in beam_config_list:
        if len(row) > 1 and row[0][:-1] == 'GTR' and row[1] == key:
            return row[3]
    return None

def NozzleWET(field_path):
    beam_config_file = glob.glob(os.path.join(field_path, 'beam_config.*.csv'))[0]
    with open(beam_config_file, encoding="utf8") as f:
        BeamConfig = list(csv.reader(f, delimiter=";"))
    
    NozzleWETPolyStr = _get_beam_config_value(BeamConfig, 'Nwet')
    WET_coeffs = [float(c) for c in NozzleWETPolyStr.split(',')]
    
    return WET_coeffs

def MUIC2(field_path):
    beam_config_file = glob.glob(os.path.join(field_path, 'beam_config.*.csv'))[0]
    with open(beam_config_file, encoding="utf8") as f:
        BeamConfig = list(csv.reader(f, delimiter=";"))
    
    muic2_str = _get_beam_config_value(BeamConfig, 'chargePerMUIC2')
    return float(muic2_str) if muic2_str else 0.0

def SAD(field_path):
    beam_config_file = glob.glob(os.path.join(field_path, 'beam_config.*.csv'))[0]
    with open(beam_config_file, encoding="utf8") as f:
        BeamConfig = list(csv.reader(f, delimiter=";"))

    sad_str = _get_beam_config_value(BeamConfig, 'SAD')
    SADY, SADX = [float(c) for c in sad_str.split(',')]

    ic_to_iso_str = _get_beam_config_value(BeamConfig, 'distanceFromIcToIsocenter')
    IcToIsoY, IcToIsoX = [float(c) for c in ic_to_iso_str.split(',')]
    
    return (SADX, SADY, IcToIsoX, IcToIsoY)
