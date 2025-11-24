import pandas as pd

file_path = 'input_data/20241022_scc_nordhaus.h5'

try:
    # The key 'df' was identified from DATA_DICTIONARY.md and 020_241024_prepare_GHG_my.py
    nordhaus_data = pd.read_hdf(file_path, key='df')
    print("Contents of nordhaus.h5 (key='df'):")
    print(nordhaus_data)

except FileNotFoundError:
    print(f"Error: The file '{file_path}' was not found. Please ensure it exists in the 'input_data' directory.")
except KeyError:
    print(f"Error: The key 'df' was not found in '{file_path}'. The file might contain different keys.")
except Exception as e:
    print(f"An unexpected error occurred: {e}")
