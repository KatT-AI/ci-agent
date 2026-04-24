import pandas as pd
import random
import os
from datetime import datetime, timedelta

ALARM_CODES = ["ALM-DEP-001", "ALM-DEP-002", "ALM-TMP-003"]
OP_COMMENTS = [
    "Pressure slightly high, adjusted valve",
    "Temp drifted low, no action needed",
    "Sensor recalibrated by OP23",
    "Manual override, batch continued",
    "Check filter soon, minor clog",
    "Valve slow to close, maintenance ticket opened",
    "Unexpected pause, resumed after 2 min",
    "Noise detected, possible bearing issue",
    "Sample collected for QC, waiting results",
    "Routine check, all parameters normal",
    "Cleared minor jam, no further issues",
    "Replaced filter, process stable",
    "Notified supervisor, follow-up required",
    "Investigated, no fault found",
    "INFO: Operator break, process paused",
    "URGENT: Alarm triggered, stopped batch",
    "Batch paused for sample collection",
    "Adjusted setpoint per SOP",
    "Waiting for QC approval",
    "Replaced gasket, leak resolved",
    "INFO: Routine cleaning performed",
    "Checked by JD",
    "INFO: Operator shift change",
    "INFO: System auto-restart",
    "INFO: Power fluctuation, no impact",
    "INFO: Minor spill, cleaned immediately",
    "INFO: Calibration due next week",
    "INFO: Temporary network loss, data buffered",
    "INFO: Operator training in progress",
    "INFO: Batch record updated"
]

STEPS_PER_BATCH = 25
STATUS_DIST = ["Success"] * 90 + ["Warning"] * 5 + ["Failure"] * 5


def get_mes_path(output_dir="output"):
    # If output_dir is a specific folder, use it directly
    mes_path = os.path.join(output_dir, "MES_Electronic_Batch_Records.csv")
    if os.path.exists(mes_path):
        return mes_path, output_dir
    # Otherwise, search for latest ERP folder
    folders = [f for f in os.listdir(output_dir) if f.startswith("ERP_")]
    if not folders:
        raise FileNotFoundError("No ERP output folders found.")
    latest_folder = sorted(folders)[-1]
    base = os.path.join(output_dir, latest_folder)
    mes_path = os.path.join(base, "MES_Electronic_Batch_Records.csv")
    if not os.path.exists(mes_path):
        raise FileNotFoundError(
            "Missing MES_Electronic_Batch_Records.csv in latest output folder.")
    return mes_path, base


def spread_timestamps(start, end, n):
    start_dt = datetime.strptime(start, "%Y-%m-%dT%H:%M:%SZ")
    if pd.isna(end) or not end:
        end_dt = start_dt + timedelta(hours=8)
    else:
        end_dt = datetime.strptime(end, "%Y-%m-%dT%H:%M:%SZ")
    if end_dt < start_dt:
        end_dt = start_dt  # Prevent negative intervals
    total_minutes = (end_dt - start_dt).total_seconds() / 60
    if n == 1 or start_dt == end_dt or n > total_minutes:
        timestamps = [start_dt for _ in range(n)]
    else:
        delta = (end_dt - start_dt) / (n - 1)
        timestamps = [start_dt + i * delta for i in range(n)]
        timestamps = [max(min(ts, end_dt), start_dt) for ts in timestamps]
        timestamps[0] = start_dt
        if n > 1 and total_minutes > 0 and n <= total_minutes:
            timestamps[-1] = end_dt
    # Final assertion: all timestamps in [start_dt, end_dt]
    for ts in timestamps:
        if ts < start_dt or ts > end_dt:
            raise ValueError(
                f"Timestamp {ts} out of bounds for batch window {start_dt} to {end_dt}")
    return [ts.strftime("%Y-%m-%dT%H:%M:%SZ") for ts in timestamps]


def generate_log(
        n_batches=200,
        steps_per_batch=STEPS_PER_BATCH,
        output_dir="output"):
    mes_path, save_dir = get_mes_path(output_dir)
    mes = pd.read_csv(mes_path)
    log_rows = []
    log_id = 1
    edge_failure_alarm = False
    edge_warning_no_alarm = False
    edge_null_value = False
    for batch in mes.itertuples():
        batch_id = batch.Batch_ID
        product_id = batch.Product_ID
        equip_id = batch.Equipment_ID
        start_time = batch.Start_Time
        end_time = batch.End_Time if isinstance(
            batch.End_Time, str) and batch.End_Time else None
        # Defensive check for invalid intervals
        if not end_time or end_time <= start_time or steps_per_batch <= 1:
            if not end_time:
                print(f"❗ Missing End_Time: {batch_id}")
            elif end_time <= start_time:
                print(f"⚠️ Invalid MES interval: {batch_id}")
            timestamps = [start_time]
        else:
            timestamps = spread_timestamps(
                start_time, end_time, steps_per_batch)
        for step in range(len(timestamps)):
            mbr_step_id = f"MBR-{product_id}-{step + 1:02d}"
            status = random.choices(STATUS_DIST, k=1)[0]
            alarm_code = ""
            op_comment = ""
            recorded_value = round(random.normalvariate(100, 10), 2)
            # Edge cases
            if not edge_failure_alarm and status == "Failure":
                alarm_code = random.choice(ALARM_CODES)
                op_comment = random.choice(OP_COMMENTS)
                edge_failure_alarm = True
            elif not edge_warning_no_alarm and status == "Warning":
                alarm_code = ""
                op_comment = random.choice(OP_COMMENTS)
                edge_warning_no_alarm = True
            elif not edge_null_value:
                recorded_value = ""
                edge_null_value = True
            elif status in ["Warning", "Failure"] and random.random() < 0.5:
                alarm_code = random.choice(ALARM_CODES)
                op_comment = random.choice(OP_COMMENTS)
            elif status in ["Warning", "Failure"] and random.random() < 0.5:
                op_comment = random.choice(OP_COMMENTS)
            log_rows.append({
                "Log_Entry_ID": log_id,
                "Batch_ID": batch_id,
                "MBR_Step_ID": mbr_step_id,
                "Equipment_ID": equip_id,
                "Action_Timestamp": timestamps[step],
                "Recorded_Value": recorded_value,
                "Status": status,
                "Alarm_Code": alarm_code,
                "Operator_Comment": op_comment
            })
            log_id += 1
    df = pd.DataFrame(log_rows)
    save_path = os.path.join(save_dir, "MES_Batch_Execution_Log.csv")
    df.to_csv(save_path, index=False)
    print(f"MES Batch Execution Log table generated: {save_path}")
    return df


if __name__ == "__main__":
    generate_log()
