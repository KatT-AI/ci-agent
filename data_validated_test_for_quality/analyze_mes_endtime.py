import pandas as pd
from datetime import datetime
import os
import glob

# Find latest MES export folder using new timestamped structure
# Look for: Data Exports/YYYY-MM-DD HHMM/MES-ebr-YYYYMMDD_HHMM/
data_exports_base = 'Data Exports'

# If Data Exports doesn't exist, fall back to old structure for backward compatibility
if os.path.exists(data_exports_base):
    # New timestamped structure
    date_folders = [f for f in os.listdir(data_exports_base) if f.startswith('2025-')]
    if not date_folders:
        raise FileNotFoundError('No timestamped export folders found in Data Exports/')
    
    latest_date_folder = sorted(date_folders)[-1]
    date_folder_path = os.path.join(data_exports_base, latest_date_folder)
    
    # Find MES-ebr folder
    mes_subdirs = [d for d in os.listdir(date_folder_path) if d.startswith('MES-ebr-')]
    if not mes_subdirs:
        raise FileNotFoundError(f'No MES-ebr folders found in {date_folder_path}')
    
    mes_subdir = mes_subdirs[0]
    
    # Look for MES electronic batch records file (check both naming conventions)
    mes_files = glob.glob(os.path.join(date_folder_path, mes_subdir, 'MES-electronic-batch-records*.csv'))
    if not mes_files:
        mes_files = glob.glob(os.path.join(date_folder_path, mes_subdir, 'MES_Electronic_Batch_Records.csv'))
    
    if not mes_files:
        raise FileNotFoundError(f'No MES batch records file found in {os.path.join(date_folder_path, mes_subdir)}')
    
    mes_path = mes_files[0]
    
else:
    # Fallback to old structure for backward compatibility
    base = 'output'
    if not os.path.exists(base):
        raise FileNotFoundError('Neither "Data Exports" nor "output" directories found.')
    
    folders = [f for f in os.listdir(base) if f.startswith('data_exports_')]
    if not folders:
        raise FileNotFoundError('No export folders found.')
    latest = sorted(folders)[-1]
    mes_dir = os.path.join(base, latest)
    mes_subdirs = [d for d in os.listdir(mes_dir) if d.startswith('MES_')]
    if not mes_subdirs:
        raise FileNotFoundError('No MES export folders found.')
    mes_path = os.path.join(
        mes_dir,
        mes_subdirs[0],
        'MES_Electronic_Batch_Records.csv')

mes = pd.read_csv(mes_path)
total = len(mes)

print(f"DEBUG: Loading MES data from: {mes_path}")
print(f"DEBUG: Columns found: {list(mes.columns)}")
print(f"DEBUG: First few End_Time values: {mes['End_Time'].head()}")
print(f"DEBUG: End_Time data type: {mes['End_Time'].dtype}")

# More accurate detection of missing End_Time values
# Check for NaN, None, empty strings, and 'NaT' values
missing_endtime = 0
has_endtime = 0
status_counts = {}
status_missing = {}

for index, row in mes.iterrows():
    status = row['Status']
    status_counts[status] = status_counts.get(status, 0) + 1
    
    end_time_value = row['End_Time']
    
    # Check if End_Time is missing/invalid
    is_missing = (
        pd.isna(end_time_value) or  # NaN or None
        end_time_value == '' or     # Empty string
        str(end_time_value).lower() in ['nan', 'nat', 'none', 'null'] or  # String representations
        (isinstance(end_time_value, str) and end_time_value.strip() == '')  # Whitespace only
    )
    
    if is_missing:
        missing_endtime += 1
        status_missing[status] = status_missing.get(status, 0) + 1
        print(f"DEBUG: Missing End_Time found - Batch: {row.get('Batch_ID', index)}, Status: {status}, End_Time: '{end_time_value}'")
    else:
        has_endtime += 1

print(f'Total MES batches: {total}')
print(f'Batches with End_Time: {has_endtime}')
print(f'Batches without End_Time: {missing_endtime}')
print(f'Percentage missing: {missing_endtime / total * 100:.2f}%')
print('\nStatus breakdown:')
for status, count in status_counts.items():
    missing = status_missing.get(status, 0)
    print(f'  {status}: {count} total, {missing} missing End_Time ({missing/count*100:.1f}%)')
