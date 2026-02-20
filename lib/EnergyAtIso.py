import numpy as np
import math
from . import NozzleWET, RangeAtDegrader

def EnergyAtIso(field_path):
    WETPoly = NozzleWET.NozzleWET(field_path)
    _, RangeAtDegrederList, _, _ = RangeAtDegrader.RangeAtDegrader(field_path)
    
    RangeAtIsoList = np.array(RangeAtDegrederList) - np.polyval(WETPoly, RangeAtDegrederList)

    # ICRU Polynomial for Energy from Range
    ICRUPoly = [1.5739E-03, -4.0274E-03, 5.5919E-01, 3.4658E+00]
    EnergyAtIsoList = np.exp(np.polyval(ICRUPoly, np.log(RangeAtIsoList)))
    
    return (RangeAtIsoList, EnergyAtIsoList)
