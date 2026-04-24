import pandas as pd
import os
import sys
from datetime import datetime


def parse_time(t):
    if pd.isna(t) or not t:
        return None
    return datetime.strptime(t, "%Y-%m-%dT%H:%M:%SZ")


def get_export_dir(base="output", folder=None):
    if folder:
        path = os.path.join(base, folder)
        if not os.path.exists(path):
            raise FileNotFoundError(
                f"Specified export folder not found: {path}")
        return path
    folders = [f for f in os.listdir(base) if f.startswith("data_exports_")]
    if not folders:
        raise FileNotFoundError("No export folders found in output/.")
    return os.path.join(base, sorted(folders)[-1])


def main():
    # Allow user to specify export folder as argument
    folder = sys.argv[1] if len(sys.argv) > 1 else None
    out_dir = get_export_dir(folder=folder)
    print(f"Validating time consistency in: {out_dir}")
    # Find system subfolders
    erp_dirs = [d for d in os.listdir(out_dir) if d.startswith("ERP_")]
    mes_dirs = [d for d in os.listdir(out_dir) if d.startswith("MES_")]
    lims_dirs = [d for d in os.listdir(out_dir) if d.startswith("LIMS_")]
    if not erp_dirs or not mes_dirs or not lims_dirs:
        print("Missing one or more system folders in export.")
        return
    erp_dir = os.path.join(out_dir, erp_dirs[0])
    mes_dir = os.path.join(out_dir, mes_dirs[0])
    lims_dir = os.path.join(out_dir, lims_dirs[0])
    # Load tables
    erp_orders = pd.read_csv(
        os.path.join(
            erp_dir,
            "production_orders_export.csv"))
    mes_ebr = pd.read_csv(
        os.path.join(
            mes_dir,
            "MES_Electronic_Batch_Records.csv"))
    mes_log = pd.read_csv(os.path.join(mes_dir, "MES_Batch_Execution_Log.csv"))
    lims = pd.read_csv(os.path.join(lims_dir, "LIMS_Samples.csv"))
    # Build lookup for ERP Scheduled_Start
    erp_start = {
        row.Order_ID: parse_time(
            row.Scheduled_Start) for row in erp_orders.itertuples()}
    # MES: Batch_ID -> (Start, End)
    mes_times = {
        row.Batch_ID: (
            parse_time(
                row.Start_Time), parse_time(
                row.End_Time)) for row in mes_ebr.itertuples()}
    # LIMS: Batch_ID -> Sampled_DateTime
    lims_times = {
        row.Batch_ID: parse_time(
            row.Sampled_DateTime) for row in lims.itertuples()}
    errors = []
    # Check MES Start >= ERP Scheduled_Start, MES End >= MES Start
    for row in mes_ebr.itertuples():
        erp_s = erp_start.get(row.Order_ID)
        mes_s = parse_time(row.Start_Time)
        mes_e = parse_time(row.End_Time)
        if erp_s and mes_s and mes_s < erp_s:
            errors.append(
                f"MES Start_Time before ERP Scheduled_Start for Batch {row.Batch_ID}")
        if mes_e and mes_s and mes_e < mes_s:
            errors.append(
                f"MES End_Time before MES Start_Time for Batch {row.Batch_ID}")
    # Check LIMS Sampled_DateTime >= MES End_Time (or MES Start+8h if End
    # blank)
    for row in lims.itertuples():
        mes_s, mes_e = mes_times.get(row.Batch_ID, (None, None))
        lims_t = parse_time(row.Sampled_DateTime)
        if mes_e and lims_t and lims_t < mes_e:
            errors.append(
                f"LIMS Sampled_DateTime before MES End_Time for Batch {row.Batch_ID}")
        elif not mes_e and mes_s:
            if lims_t and lims_t < (mes_s + pd.Timedelta(hours=8)):
                errors.append(
                    f"LIMS Sampled_DateTime before MES Start+8h for Batch {row.Batch_ID}")
    # Check MES Log timestamps within MES batch window
    for row in mes_log.itertuples():
        mes_s, mes_e = mes_times.get(row.Batch_ID, (None, None))
        log_t = parse_time(row.Action_Timestamp)
        if mes_s and log_t and log_t < mes_s:
            errors.append(
                f"MES Log Action_Timestamp before MES Start_Time for Batch {row.Batch_ID}")
        if mes_e and log_t and log_t > mes_e:
            errors.append(
                f"MES Log Action_Timestamp after MES End_Time for Batch {row.Batch_ID}")
    if errors:
        print("Time consistency errors found:")
        for e in errors:
            print(e)
    else:
        print("All time relationships are consistent across ERP, MES, and LIMS tables!")


if __name__ == "__main__":
    main()
