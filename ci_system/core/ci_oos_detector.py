import os
import pandas as pd
from datetime import datetime

# Find the latest data export path


def get_latest_data_path():
    output_dir = 'output'
    if not os.path.exists(output_dir):
        return None

    data_exports = [d for d in os.listdir(
        output_dir) if d.startswith('data_exports_')]
    if not data_exports:
        return None

    # Sort by timestamp and get the latest
    latest_export = sorted(data_exports)[-1]
    return os.path.join(output_dir, latest_export)


# Set the latest data export path
DATA_PATH = get_latest_data_path()
if not DATA_PATH:
    print("No data exports found in output directory")
    exit(1)

# Extract timestamp from path for folder names
timestamp = DATA_PATH.split('_')[-2] + '_' + DATA_PATH.split('_')[-1]
erp_path = os.path.join(DATA_PATH, f'ERP_Products_{timestamp}_v01')
lims_path = os.path.join(DATA_PATH, f'LIMS_Samples_{timestamp}_Batch1')
mes_path = os.path.join(DATA_PATH, f'MES_EBR_{timestamp}_Run001')

# Output folder for CI agent results (within ci_system)
now = datetime.now().strftime('%Y%m%d_%H%M')
ci_output_dir = os.path.join('ci_system', 'ci_outputs', f'ci_results_{now}')
os.makedirs(ci_output_dir, exist_ok=True)


def main():
    lims_results_file = os.path.join(lims_path, 'LIMS_Test_Results.csv')
    mes_log_file = os.path.join(mes_path, 'MES_Batch_Execution_Log.csv')
    erp_orders_file = os.path.join(erp_path, 'production_orders_export.csv')

    if not os.path.exists(lims_results_file):
        print(f"LIMS results file not found: {lims_results_file}")
        return
    if not os.path.exists(mes_log_file):
        print(f"MES log file not found: {mes_log_file}")
        return
    if not os.path.exists(erp_orders_file):
        print(f"ERP orders file not found: {erp_orders_file}")
        return

    lims_results = pd.read_csv(lims_results_file, dtype={'Status': str})
    mes_log = pd.read_csv(mes_log_file)
    erp_orders = pd.read_csv(erp_orders_file)

    # Find OOS results in the Status column
    oos_rows = lims_results[lims_results['Status'].astype(
        str).str.strip().str.upper() == 'OOS']

    if oos_rows.empty:
        print("No OOS deviations found.")
        return

    consolidated = []
    for _, oos in oos_rows.iterrows():
        sample_id = oos['Sample_ID']
        # Try to get EBR_ID if present, else None
        ebr_id = oos.get('EBR_ID') if 'EBR_ID' in oos else None
        # MES log: match by Sample_ID or EBR_ID if available
        mes_matches = mes_log[mes_log['Sample_ID'] ==
                              sample_id] if 'Sample_ID' in mes_log else pd.DataFrame()
        if mes_matches.empty and ebr_id and 'EBR_ID' in mes_log:
            mes_matches = mes_log[mes_log['EBR_ID'] == ebr_id]
        # ERP order: match by EBR_ID or Batch_ID if available
        erp_matches = erp_orders[erp_orders['Order_ID'] ==
                                 ebr_id] if ebr_id and 'Order_ID' in erp_orders else pd.DataFrame()
        # Consolidate info
        consolidated.append({
            'OOS_LIMS': oos.to_dict(),
            'MES_log_rows': mes_matches.to_dict(orient='records'),
            'ERP_order_rows': erp_matches.to_dict(orient='records'),
        })

    # Save consolidated info
    # As JSON
    import json
    json_path = os.path.join(ci_output_dir, 'OOS_consolidated_report.json')
    with open(json_path, 'w') as f:
        json.dump(consolidated, f, indent=2)
    # As CSV (flattened: just the OOS LIMS rows)
    csv_path = os.path.join(ci_output_dir, 'OOS_LIMS_rows.csv')
    oos_rows.to_csv(csv_path, index=False)
    print(
        f"Saved {
            len(oos_rows)} OOS deviations to {ci_output_dir}\n- JSON: {json_path}\n- CSV: {csv_path}")


if __name__ == "__main__":
    main()
