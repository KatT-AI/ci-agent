import pandas as pd
import random
from datetime import datetime, timedelta
import sys

NUM_PRODUCTS = 20
NUM_ORDERS = 200
PRODUCT_IDS = [f"FIN-{i + 1:04d}" for i in range(NUM_PRODUCTS)]

# Updated status distribution
NUM_COMPLETED = int(NUM_ORDERS * 0.55)
NUM_IN_PROGRESS = int(NUM_ORDERS * 0.25)
NUM_PLANNED = int(NUM_ORDERS * 0.15)
NUM_CANCELLED = int(NUM_ORDERS * 0.05)
NUM_ABORTED = NUM_ORDERS - \
    (NUM_COMPLETED + NUM_IN_PROGRESS + NUM_PLANNED + NUM_CANCELLED)

STATUS_DISTRIBUTION = (
    ["Completed"] * NUM_COMPLETED +
    ["In Progress"] * NUM_IN_PROGRESS +
    ["Planned"] * NUM_PLANNED +
    ["Cancelled"] * NUM_CANCELLED +
    ["Aborted"] * NUM_ABORTED
)
random.shuffle(STATUS_DISTRIBUTION)

QUANTITY_RANGE = list(range(1000, 10001, 100))

UOM_MAP = {
    "Tablet": "packs",
    "Capsule": "bottles",
    "Syrup": "bottles",
    "Ointment": "tubes"
}

PRODUCT_TYPE_CYCLE = ["Tablet", "Capsule", "Syrup", "Ointment"]

START_DATE = datetime(2025, 1, 1)
END_DATE = datetime(2025, 12, 31)


def random_date(start, end):
    delta = end - start
    return start + timedelta(
        days=random.randint(
            0, delta.days), hours=random.randint(
            0, 23), minutes=random.randint(
                0, 59))


def generate_orders(num_orders=NUM_ORDERS):
    orders = []
    for i in range(num_orders):
        order_id = f"PO-{i + 1:04d}"
        product_idx = i % NUM_PRODUCTS
        product_id = PRODUCT_IDS[product_idx]
        product_type = PRODUCT_TYPE_CYCLE[product_idx % 4]
        quantity_to_produce = QUANTITY_RANGE[i % len(QUANTITY_RANGE)]
        quantity_uom = UOM_MAP[product_type]
        # Edge cases for min/max quantity
        if i == 0:
            quantity_to_produce = 1000
        elif i == num_orders - 1:
            quantity_to_produce = 10000
        status = STATUS_DISTRIBUTION[i]
        scheduled_start = random_date(START_DATE, END_DATE)
        scheduled_start_str = scheduled_start.strftime("%Y-%m-%dT%H:%M:%SZ")
        actual_finish_str = ""
        quantity_produced = ""
        if status == "Completed":
            days_to_finish = random.randint(1, 5)
            actual_finish = scheduled_start + \
                timedelta(days=days_to_finish, hours=random.randint(0, 23), minutes=random.randint(0, 59))
            actual_finish_str = actual_finish.strftime("%Y-%m-%dT%H:%M:%SZ")
            # Actual yield within ±2%
            yield_factor = random.uniform(0.98, 1.02)
            quantity_produced = int(quantity_to_produce * yield_factor)
        elif status == "Aborted":
            days_to_finish = random.randint(1, 5)
            actual_finish = scheduled_start + \
                timedelta(days=days_to_finish, hours=random.randint(0, 23), minutes=random.randint(0, 59))
            actual_finish_str = actual_finish.strftime("%Y-%m-%dT%H:%M:%SZ")
            # Aborted: 1-10% of planned
            yield_factor = random.uniform(0.01, 0.1)
            quantity_produced = int(quantity_to_produce * yield_factor)
        orders.append({
            "Order_ID": order_id,
            "Product_ID": product_id,
            "Quantity_to_Produce": quantity_to_produce,
            "Quantity_UoM": quantity_uom,
            "Quantity_Produced": quantity_produced,
            "Status": status,
            "Scheduled_Start": scheduled_start_str,
            "Actual_Finish": actual_finish_str
        })
    # Edge case: order on 2025-01-01 and 2025-12-31
    orders[0]["Scheduled_Start"] = "2025-01-01T00:00:00Z"
    orders[-1]["Scheduled_Start"] = "2025-12-31T23:59:00Z"
    return pd.DataFrame(orders)


if __name__ == "__main__":
    output_path = sys.argv[1] if len(
        sys.argv) > 1 else "../production_orders.csv"
    df = generate_orders()
    df.to_csv(output_path, index=False)
    print(f"Production Orders table generated: {output_path}")
