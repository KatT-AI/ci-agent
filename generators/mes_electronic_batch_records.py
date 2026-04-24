import pandas as pd
import random
import sys
import os
from datetime import datetime, timedelta


def get_erp_paths(erp_dir):
    orders_path = os.path.join(erp_dir, "production-orders.csv")
    products_path = os.path.join(erp_dir, "products.csv")
    if not os.path.exists(orders_path) or not os.path.exists(products_path):
        raise FileNotFoundError("Missing ERP CSVs in provided ERP folder.")
    return orders_path, products_path, erp_dir


# Line and equipment rosters by product type
LINE_EQUIP = {
    "Tablet": [("Granulation-01", "Granulator_G1"), ("Granulation-02", "Granulator_G2")],
    "Capsule": [("Encapsulation-01", "Capsule_Filler_C1"), ("Encapsulation-02", "Capsule_Filler_C2")],
    "Syrup": [("Syrup-01", "Syrup_Mixer_S1"), ("Syrup-02", "Syrup_Mixer_S2")],
    "Ointment": [("Ointment-01", "Mixer_M1"), ("Ointment-02", "Mixer_M2")],
}

PRODUCT_TYPES = ["Tablet", "Capsule", "Syrup", "Ointment"]

STATUS_DIST = (
    ["Completed"] * 110 +  # 55%
    ["Running"] * 40 +    # 20%
    ["Aborted"] * 20 +    # 10%
    ["Cancelled"] * 20 +  # 10%
    ["Planned"] * 10      # 5%
)
random.shuffle(STATUS_DIST)

# Duration in minutes by product type
EXPECTED_DURATION_MIN_BY_TYPE = {
    "Tablet": (480, 600),      # 8–10h
    "Capsule": (480, 720),     # 8–12h
    "Syrup": (360, 540),       # 6–9h
    "Ointment": (360, 480)     # 6–8h
}


def generate_ebr(n=200, output_dir="output", erp_dir=None):
    if erp_dir is None:
        raise ValueError("erp_dir must be provided for MES generation.")
    orders_path, products_path, _ = get_erp_paths(erp_dir)
    save_dir = output_dir
    orders = pd.read_csv(orders_path)
    products = pd.read_csv(products_path)
    prod_name_map = dict(zip(products.Product_ID, products.Product_Name))
    prod_type_map = dict(zip(products.Product_ID, products.Product_Type))
    ebrs = []
    batch_id_set = set()
    edge_running = False
    edge_long = False
    edge_short_abort = False
    for i, row in enumerate(orders.itertuples()):
        order_id = row.Order_ID
        product_id = row.Product_ID
        product_name = prod_name_map[product_id]
        product_type = prod_type_map[product_id]
        line_equip = random.choice(LINE_EQUIP[product_type])
        line_id, equip_id = line_equip
        min_min, max_min = EXPECTED_DURATION_MIN_BY_TYPE[product_type]
        expected_duration = random.randint(min_min, max_min)
        # Use ERP Scheduled_Start as base, add random offset (0–2h)
        erp_sched = datetime.strptime(
            row.Scheduled_Start, "%Y-%m-%dT%H:%M:%SZ")
        offset_minutes = random.randint(0, 120)
        start_time = erp_sched + timedelta(minutes=offset_minutes)
        start_time_str = start_time.strftime("%Y-%m-%dT%H:%M:%SZ")
        status = STATUS_DIST[i]
        end_time_str = ""
        if status == "Completed":
            factor = random.uniform(0.8, 1.2)
            actual_duration = int(expected_duration * factor)
            end_time = start_time + timedelta(minutes=actual_duration)
            if end_time < start_time:
                end_time = start_time
            end_time_str = end_time.strftime("%Y-%m-%dT%H:%M:%SZ")
        elif status == "Aborted":
            factor = random.uniform(0.1, 0.99)
            actual_duration = int(expected_duration * factor)
            end_time = start_time + timedelta(minutes=actual_duration)
            if end_time < start_time:
                end_time = start_time
            end_time_str = end_time.strftime("%Y-%m-%dT%H:%M:%SZ")
        # For Running, Cancelled, Planned: leave end_time_str blank
        batch_id_base = f"{product_id}-{start_time.strftime('%Y%m%d')}"
        batch_id = batch_id_base
        counter = 1
        while batch_id in batch_id_set:
            batch_id = f"{batch_id_base}-{counter}"
            counter += 1
        batch_id_set.add(batch_id)
        ebrs.append({
            "Batch_ID": batch_id,
            "Order_ID": order_id,
            "Product_ID": product_id,
            "Product_Name": product_name,
            "Line_ID": line_id,
            "Equipment_ID": equip_id,
            "Status": status,
            "Expected_Duration_min": expected_duration,
            "Start_Time": start_time_str,
            "End_Time": end_time_str
        })
    df = pd.DataFrame(ebrs)
    save_path = os.path.join(save_dir, "MES_Electronic_Batch_Records.csv")
    df.to_csv(save_path, index=False)
    print(f"MES Electronic Batch Records table generated: {save_path}")
    return df


if __name__ == "__main__":
    generate_ebr()
