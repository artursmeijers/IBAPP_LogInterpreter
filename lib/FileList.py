import os
import glob

def FileList(field_path):
    """
    This function finds all map_record and map_specif tuning files,
    renames them from '_tuning_' to '_atuning_', and returns a
    list of all map files.
    """

    # Rename tuning files for map_record
    TuningFileList = sorted(list(set(glob.glob(os.path.join(field_path, 'map_record_*_tuning*.csv')))))
    for old_file in TuningFileList:
        new_file = old_file.replace("_tuning_", "_atuning_")
        os.rename(old_file, new_file)

    # Rename tuning files for map_specif for consistency
    SpecifTuningFileList = sorted(list(set(glob.glob(os.path.join(field_path, 'map_specif_*_tuning*.csv')))))
    for old_file in SpecifTuningFileList:
        new_file = old_file.replace("_tuning_", "_atuning_")
        os.rename(old_file, new_file)

    # Get all csv files
    FileList = sorted(list(set(glob.glob(os.path.join(field_path, 'map_record_*.*.csv')))))
    
    return FileList