import os
import glob
import csv
import numpy as np

def RangeAtDegrader(field_path):
    file_list = sorted(list(set(glob.glob(os.path.join(field_path, 'map_specif_*.*.csv')))))
    
    LayerList = []
    RangeAtDegraderList = []
    ICY_OffsetList = []
    ICX_OffsetList = []
    
    for file in file_list:
        with open(file) as f:
            MapSpecif = list(csv.reader(f, delimiter=","))
        
            LayerList.append(float(MapSpecif[1][0]))
            RangeAtDegraderList.append(float(MapSpecif[1][1]))
            ICY_OffsetList.append(float(MapSpecif[3][2]))
            ICX_OffsetList.append(float(MapSpecif[3][3]))
            
    return (LayerList, RangeAtDegraderList, ICX_OffsetList, ICY_OffsetList)
