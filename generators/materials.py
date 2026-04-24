import pandas as pd
import random
import sys

MATERIAL_TYPES = ["Excipient", "Lubricant", "API", "Disintegrant"]
UNITS = {
    "Excipient": "kg",
    "Lubricant": "kg",
    "API": "kg",
    "Disintegrant": "kg",
    "Preservative": "kg",
    "Colorant": "kg",
    "Emulsifier": "kg"}
LIQUIDS = ["Glycerin", "Orange Flavor", "Propylene Glycol"]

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


def generate_materials(n=30):
    materials = []
    for i in range(n):
        material_id = f"MAT-{i + 1:04d}"
        name = MATERIAL_NAMES[i % len(MATERIAL_NAMES)]
        material_type = MATERIAL_TYPE_MAP.get(
            name, random.choice(MATERIAL_TYPES))
        unit = "L" if name in LIQUIDS else UNITS.get(material_type, "kg")
        # Edge cases for cost
        if i == 0:
            cost = 5.00
        elif i == n - 1:
            cost = 100.00
        else:
            cost = round(random.uniform(5.01, 99.99), 2)
        materials.append({
            "Material_ID": material_id,
            "Material_Name": name,
            "Material_Type": material_type,
            "Unit": unit,
            "Standard_Cost_EUR": f"{cost:.2f}"
        })
    return pd.DataFrame(materials)


if __name__ == "__main__":
    output_path = sys.argv[1] if len(sys.argv) > 1 else "../materials.csv"
    df = generate_materials()
    df.to_csv(output_path, index=False)
    print(f"Materials table generated: {output_path}")
