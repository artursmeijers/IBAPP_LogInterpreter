import os
import numpy as np
import csv
import datetime

def SpotReader(file_path, MU, CorrectionFactor, ZeroTime, LayerList, EnergyList, SADX, SADY, IcToIsoX, IcToIsoY, ICX, ICY):
    
    SubSpotList_temp = []
    SpotChargeList_temp = []
    SpotTime_temp = []
    SpotXPosList_temp = []
    SpotYPosList_temp = []
    SpotLayerIDList_temp = []

    with open(file_path) as MapRecordcsv:
        print(file_path)
        MapRecord = list(csv.reader(MapRecordcsv, delimiter=","))

        for i in range(11, len(MapRecord)):
            # Check if the row is empty. If it is, stop the loop.
            if not any(MapRecord[i]):
                break
            
            SubSpotList_temp.append(MapRecord[i][0])
            SpotChargeList_temp.append(float(MapRecord[i][26]))
            SpotTime_temp.append(str(MapRecord[i][1]))
            SpotXPosList_temp.append(((float(MapRecord[i][5]) - ICX) * SADX) / (SADX - IcToIsoX))
            SpotYPosList_temp.append(((float(MapRecord[i][4]) - ICY) * SADY) / (SADY - IcToIsoY))
            SpotLayerIDList_temp.append(float(MapRecord[5][0]))

    if not SubSpotList_temp:
        return None

    # Time correction for duplicate timestamps
    miliseconds = [float(t[t.find(" ")+10:]) for t in SpotTime_temp]
    for i in range(len(miliseconds) - 4):
        if miliseconds[i] == miliseconds[i+1] == miliseconds[i+2] == miliseconds[i+3]:
            miliseconds[i] += 0.0
        elif miliseconds[i] == miliseconds[i+1] == miliseconds[i+2]:
            miliseconds[i] += 0.25
        elif miliseconds[i] == miliseconds[i+1]:
            miliseconds[i] += 0.5
        else:
            miliseconds[i] += 0.75

    all_spots = [list(item) for item in zip(
        map(float, SubSpotList_temp), SpotChargeList_temp, SpotTime_temp,
        SpotXPosList_temp, SpotYPosList_temp, SpotLayerIDList_temp, miliseconds
    )]
    
    filtered_spots = [
        spot for i, spot in enumerate(all_spots)
        if spot[0] > 0 and (
            (i > 0 and spot[0] == all_spots[i-1][0]) or
            (i < len(all_spots) - 1 and spot[0] == all_spots[i+1][0])
        )
    ]

    spot_dict = {}
    for spot in filtered_spots:
        spot_id = spot[0]
        if spot_id not in spot_dict:
            spot_dict[spot_id] = {
                'charge': 0.0, 'x_pos': [], 'y_pos': [], 'time': [], 
                'layer_id': spot[5], 'milisecond': []
            }
        spot_dict[spot_id]['charge'] += spot[1]
        if -200 < spot[3] < 200:
            spot_dict[spot_id]['x_pos'].append(spot[3])
        if -200 < spot[4] < 200:
            spot_dict[spot_id]['y_pos'].append(spot[4])
        spot_dict[spot_id]['time'].append(spot[2])
        spot_dict[spot_id]['milisecond'].append(spot[6])

    SubSpotList, SpotChargeList, SpotXPosList, SpotYPosList, SpotLayerIDList, SpotStartTimeList, SpotDurationList = [], [], [], [], [], [], []
    
    for spot_id, data in sorted(spot_dict.items()):
        if not data['x_pos'] or not data['y_pos'] or data['charge'] < 3E-15:
            print(f'\nspot on layer {int(data["layer_id"])} excluded due to missing position or low charge')
            print(f'    spot MU {round(data["charge"]/MU/CorrectionFactor,4)}\n')
            continue

        SubSpotList.append(spot_id)
        SpotChargeList.append(data['charge'])
        SpotXPosList.append(data['x_pos'][-1])
        SpotYPosList.append(data['y_pos'][-1])
        SpotLayerIDList.append(data['layer_id'])

        start_time_str, end_time_str = data['time'][0], data['time'][-1]
        start_milisecond = data['milisecond'][0]
        end_milisecond = data['milisecond'][-1]

        # Calculate high-resolution start time
        base_start_dt = datetime.datetime.strptime(start_time_str.split('.')[0], '%d/%m/%Y %H:%M:%S')
        start_microseconds = int(start_milisecond * 1000)
        start_dt = base_start_dt + datetime.timedelta(microseconds=start_microseconds)
        SpotStartTimeList.append(start_dt.strftime('%d/%m/%Y %H:%M:%S:%f'))

        # Calculate high-resolution end time for duration calculation
        base_end_dt = datetime.datetime.strptime(end_time_str.split('.')[0], '%d/%m/%Y %H:%M:%S')
        end_microseconds = int(end_milisecond * 1000)
        end_dt = base_end_dt + datetime.timedelta(microseconds=end_microseconds)
        
        duration = (end_dt - start_dt).total_seconds() * 1000  # Duration in ms
        SpotDurationList.append(duration)

    SpotXPosList = np.clip(SpotXPosList, -148, 148)
    SpotYPosList = np.clip(SpotYPosList, -196, 196)

    SpotMUList = np.array(SpotChargeList) / MU / CorrectionFactor
    
    energy_map = {layer: energy for layer, energy in zip(LayerList, EnergyList)}
    SpotEnergyList = [energy_map.get(layer_id) for layer_id in SpotLayerIDList]
    
    if not all(len(lst) == len(SpotEnergyList) for lst in [SpotXPosList, SpotYPosList, SpotMUList, SpotStartTimeList, SpotDurationList]):
        print('Inconsistent data detected after processing.')
        return None

    return (SpotEnergyList, SpotXPosList, SpotYPosList, SpotMUList, SpotStartTimeList, SpotDurationList)