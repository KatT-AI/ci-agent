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

# Check uniqueness
order_dupes = erp_orders['Order_ID'][erp_orders['Order_ID'].duplicated(
)].unique()
batch_dupes = mes_ebr['Batch_ID'][mes_ebr['Batch_ID'].duplicated()].unique()
sample_dupes = lims_samples['Sample_ID'][lims_samples['Sample_ID'].duplicated(
)].unique()

print('Primary Key Uniqueness Check:')
print(f'- ERP Order_ID duplicates: {len(order_dupes)}')
if len(order_dupes):
    print('  Example(s):', list(order_dupes)[:5])
print(f'- MES Batch_ID duplicates: {len(batch_dupes)}')
if len(batch_dupes):
    print('  Example(s):', list(batch_dupes)[:5])
print(f'- LIMS Sample_ID duplicates: {len(sample_dupes)}')
if len(sample_dupes):
    print('  Example(s):', list(sample_dupes)[:5])

if not len(order_dupes) and not len(batch_dupes) and not len(sample_dupes):
    print('\033[92mUNIQUENESS VALIDATION PASSED\033[0m')
else:
    print('\033[91mUNIQUENESS VALIDATION FAILED\033[0m')
