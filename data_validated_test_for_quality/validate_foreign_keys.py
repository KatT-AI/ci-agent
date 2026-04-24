import pandas as pd
import os

# Find latest export folder
base = 'output'
folders = [f for f in os.listdir(base) if f.startswith('data_exports_')]
if not folders:
    raise FileNotFoundError('No export folders found.')
latest = sorted(folders)[-1]
export_dir = os.path.join(base, latest)

# Find subfolders
erp_dirs = [d for d in os.listdir(export_dir) if d.startswith('ERP_')]
mes_dirs = [d for d in os.listdir(export_dir) if d.startswith('MES_')]
lims_dirs = [d for d in os.listdir(export_dir) if d.startswith('LIMS_')]
if not erp_dirs or not mes_dirs or not lims_dirs:
    raise FileNotFoundError('Missing one or more system folders in export.')
erp_dir = os.path.join(export_dir, erp_dirs[0])
mes_dir = os.path.join(export_dir, mes_dirs[0])
lims_dir = os.path.join(export_dir, lims_dirs[0])

# Load tables
erp_orders = pd.read_csv(os.path.join(erp_dir, 'production_orders_export.csv'))
mes_ebr = pd.read_csv(
    os.path.join(
        mes_dir,
        'MES_Electronic_Batch_Records.csv'))
lims_samples = pd.read_csv(os.path.join(lims_dir, 'LIMS_Samples.csv'))

# MES->ERP: Check all MES Order_IDs exist in ERP
erp_order_ids = set(erp_orders['Order_ID'])
mes_order_ids = set(mes_ebr['Order_ID'])
missing_mes_to_erp = mes_order_ids - erp_order_ids

# LIMS->MES: Check all LIMS Batch_IDs exist in MES
mes_batch_ids = set(mes_ebr['Batch_ID'])
lims_batch_ids = set(lims_samples['Batch_ID'])
missing_lims_to_mes = lims_batch_ids - mes_batch_ids

print('Foreign Key Consistency Check:')
print(f'- MES Order_IDs not in ERP: {len(missing_mes_to_erp)}')
if missing_mes_to_erp:
    print('  Example(s):', list(missing_mes_to_erp)[:5])
print(f'- LIMS Batch_IDs not in MES: {len(missing_lims_to_mes)}')
if missing_lims_to_mes:
    print('  Example(s):', list(missing_lims_to_mes)[:5])

if not missing_mes_to_erp and not missing_lims_to_mes:
    print('\033[92mFOREIGN KEY VALIDATION PASSED\033[0m')
else:
    print('\033[91mFOREIGN KEY VALIDATION FAILED\033[0m')
