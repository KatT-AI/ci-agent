import pandas as pd
import random
import os
from datetime import datetime, timedelta


def get_mes_path(mes_dir):
    mes_path = os.path.join(mes_dir, "MES-electronic-batch-records.csv")
    if not os.path.exists(mes_path):
        raise FileNotFoundError(
            "Missing MES-electronic-batch-records.csv in provided MES folder.")
    return mes_path, mes_dir


SOURCES = ["Finished Product", "In-Process"]
STATUS_DIST = ["Approved"] * 140 + ["Pending"] * 40 + ["Rejected"] * 20
random.shuffle(STATUS_DIST)

EDGE_PENDING = False
EDGE_REJECTED = False


def generate_samples(n=200, output_dir="output", mes_dir=None):
    if mes_dir is None:
        raise ValueError(
            "mes_dir must be provided for LIMS sample generation.")
    mes_path, _ = get_mes_path(mes_dir)
    mes = pd.read_csv(mes_path)
    samples = []
    rejected_sources = {"Finished Product": 0, "In-Process": 0}
    rejected_target = 10  # 10 of each for 20 total rejected
    for i, row in enumerate(mes.itertuples()):
        sample_id = f"S{1023456 + i}"
        batch_id = row.Batch_ID
        start_time = row.Start_Time
        start_dt = datetime.strptime(start_time, "%Y-%m-%dT%H:%M:%SZ")
        end_time = row.End_Time if isinstance(
            row.End_Time, str) and row.End_Time else None
        # Sampled datetime logic
        if end_time and end_time > start_time:
            end_dt = datetime.strptime(end_time, "%Y-%m-%dT%H:%M:%SZ")
            sampled_dt = end_dt + timedelta(minutes=1)
        else:
            if not end_time:
                print(f"❗ Missing End_Time for LIMS sample: {batch_id}")
            elif end_time <= start_time:
                print(f"⚠️ Invalid MES interval for LIMS sample: {batch_id}")
            sampled_dt = start_dt + timedelta(hours=8, minutes=1)
            # If still not after start_dt, keep adding 1 hour until it is
            attempts = 0
            while sampled_dt <= start_dt and attempts < 24:
                sampled_dt += timedelta(hours=1)
                attempts += 1
            # If still not after, add 1 day as last resort
            if sampled_dt <= start_dt:
                print(
                    f"🚨 LIMS fallback: For batch {batch_id}, forced Sampled_DateTime to Start_Time+1d")
                sampled_dt = start_dt + timedelta(days=1)
        # Final strict check
        assert sampled_dt > start_dt, f"Sampled_DateTime {sampled_dt} not after MES Start_Time {start_dt}"
        sampled_dt_str = sampled_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
        status = STATUS_DIST[i]
        global EDGE_PENDING, EDGE_REJECTED
        if not EDGE_PENDING:
            status = "Pending"
            EDGE_PENDING = True
        elif not EDGE_REJECTED:
            status = "Rejected"
            EDGE_REJECTED = True
        if status == "Rejected":
            if rejected_sources["Finished Product"] < rejected_target and rejected_sources["In-Process"] < rejected_target:
                source = "Finished Product" if rejected_sources[
                    "Finished Product"] <= rejected_sources["In-Process"] else "In-Process"
            elif rejected_sources["Finished Product"] < rejected_target:
                source = "Finished Product"
            else:
                source = "In-Process"
            rejected_sources[source] += 1
        else:
            source = random.choice(SOURCES)
        samples.append({
            "Sample_ID": sample_id,
            "Sample_Source": source,
            "Batch_ID": batch_id,
            "Sampled_DateTime": sampled_dt_str,
            "Status": status
        })
    df = pd.DataFrame(samples)
    # Note: File saving is handled by the calling code with timestamps
    # save_path = os.path.join(output_dir, "LIMS_Samples.csv")
    # df.to_csv(save_path, index=False)
    print(f"LIMS Samples DataFrame generated with {len(df)} samples")
    return df


if __name__ == "__main__":
    generate_samples()
