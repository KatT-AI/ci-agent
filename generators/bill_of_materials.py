import pandas as pd
import random
import sys

NUM_PRODUCTS = 20
NUM_MATERIALS = 30
BOM_PER_PRODUCT = 3

PRODUCT_IDS = [f"FIN-{i + 1:04d}" for i in range(NUM_PRODUCTS)]
MATERIAL_IDS = [f"MAT-{i + 1:04d}" for i in range(NUM_MATERIALS)]

# Logical mapping: Product_Type to allowed Material_Types
PRODUCT_TYPE_TO_MATERIAL_TYPES = {
    "Tablet": ["API", "Excipient", "Disintegrant", "Lubricant", "Colorant"],
    "Capsule": ["API", "Excipient", "Lubricant", "Colorant"],
    "Syrup": ["API", "Excipient", "Preservative", "Colorant"],
    "Ointment": ["API", "Excipient", "Emulsifier", "Lubricant"]
}

# Material name/type mapping (should match materials.py)
MATERIAL_TYPE_MAP = {
    "Microcrystalline Cellulose": "Excipient",
    "Magnesium Stearate": "Lubricant",
    "Propranolol Hydrochloride": "API",
    "Lactose Monohydrate": "Excipient",
    "Croscarmellose Sodium": "Disintegrant",
    "Povidone K30": "Excipient",
    "Glucosamine Sulfate": "API",
    "Gelatin": "Excipient",
    "Silicon Dioxide": "Lubricant",
    "Titanium Dioxide": "Colorant",
    "Dextromethorphan Hydrobromide": "API",
    "Sucrose": "Excipient",
    "Glycerin": "Excipient",
    "Sodium Benzoate": "Preservative",
    "Orange Flavor": "Excipient",
    "Hydrocortisone": "API",
    "White Petrolatum": "Excipient",
    "Propylene Glycol": "Excipient",
    "Cetostearyl Alcohol": "Emulsifier",
    "Mannitol": "Excipient",
    "Ascorbic Acid": "Excipient",
    "Sodium Chloride": "Excipient",
    "Calcium Carbonate": "Excipient",
    "Stearic Acid": "Lubricant",
    "Benzalkonium Chloride": "Preservative",
    "Polysorbate 80": "Excipient",
    "Sodium Citrate": "Excipient",
    "Citric Acid": "Excipient",
    "Sodium Starch Glycolate": "Disintegrant",
    "Methylparaben": "Preservative",
    "Ethylparaben": "Preservative"
}

# Product type assignment (should match products.py logic)
PRODUCT_TYPES = ["Tablet", "Capsule", "Syrup", "Ointment"]
PRODUCT_TYPE_FOR_ID = {
    f"FIN-{i + 1:04d}": PRODUCT_TYPES[i % len(PRODUCT_TYPES)]
    for i in range(NUM_PRODUCTS)
}

# Material name for each ID (should match materials.py logic)
MATERIAL_NAMES = [
    "Microcrystalline Cellulose",
    "Magnesium Stearate",
    "Propranolol Hydrochloride",
    "Lactose Monohydrate",
    "Croscarmellose Sodium",
    "Povidone K30",
    "Glucosamine Sulfate",
    "Gelatin",
    "Silicon Dioxide",
    "Titanium Dioxide",
    "Dextromethorphan Hydrobromide",
    "Sucrose",
    "Glycerin",
    "Sodium Benzoate",
    "Orange Flavor",
    "Hydrocortisone",
    "White Petrolatum",
    "Propylene Glycol",
    "Cetostearyl Alcohol",
    "Mannitol",
    "Ascorbic Acid",
    "Sodium Chloride",
    "Calcium Carbonate",
    "Stearic Acid",
    "Benzalkonium Chloride",
    "Polysorbate 80",
    "Sodium Citrate",
    "Citric Acid",
    "Sodium Starch Glycolate",
    "Methylparaben",
    "Ethylparaben"]
MATERIAL_NAME_FOR_ID = {
    f"MAT-{i + 1:04d}": MATERIAL_NAMES[i] for i in range(NUM_MATERIALS)}
MATERIAL_TYPE_FOR_ID = {
    mid: MATERIAL_TYPE_MAP[MATERIAL_NAME_FOR_ID[mid]] for mid in MATERIAL_IDS}


def generate_bom(
        num_products=NUM_PRODUCTS,
        num_materials=NUM_MATERIALS,
        bom_per_product=BOM_PER_PRODUCT):
    boms = []
    bom_id_counter = 1
    used_pairs = set()
    for pidx, product_id in enumerate(PRODUCT_IDS):
        product_type = PRODUCT_TYPE_FOR_ID[product_id]
        allowed_types = PRODUCT_TYPE_TO_MATERIAL_TYPES[product_type]
        # Filter material IDs by allowed types
        allowed_materials = [
            mid for mid in MATERIAL_IDS if MATERIAL_TYPE_FOR_ID[mid] in allowed_types]
        # Randomly assign 3 unique relevant materials per product
        material_indices = random.sample(
            range(len(allowed_materials)), bom_per_product)
        for midx in material_indices:
            material_id = allowed_materials[midx]
            if (product_id, material_id) in used_pairs:
                continue
            used_pairs.add((product_id, material_id))
            # Edge cases for quantity
            if bom_id_counter == 1:
                qty = 0.100
            elif bom_id_counter == num_products * bom_per_product:
                qty = 10.000
            else:
                qty = round(random.uniform(0.101, 9.999), 3)
            boms.append({
                "BOM_ID": f"BOM-{bom_id_counter:04d}",
                "Product_ID": product_id,
                "Material_ID": material_id,
                "Quantity_Required": f"{qty:.3f}"
            })
            bom_id_counter += 1
    return pd.DataFrame(boms)


if __name__ == "__main__":
    output_path = sys.argv[1] if len(
        sys.argv) > 1 else "../bill_of_materials.csv"
    df = generate_bom()
    df.to_csv(output_path, index=False)
    print(f"Bill of Materials table generated: {output_path}")
