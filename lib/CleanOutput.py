import os
import glob

def CleanOutput(output_path):
    if not os.path.exists(output_path):
        os.makedirs(output_path)
    
    fileList = glob.glob(os.path.join(output_path, '*.*'))
    for file in fileList:
        try:
            os.remove(file)
        except OSError as e:
            print(f"Error removing file {file}: {e}")
