import pandas as pd
import random
from faker import Faker
import sys

fake = Faker()

# Base product definitions with meaningful variants
PRODUCT_CATALOG = [
    # Cardia-Pro Tablets variants
    {"base_name": "Cardia-Pro",
     "type": "Tablet",
     "strength": "25mg",
     "size": "50 tab",
     "unit": "Box of 50"},
    {"base_name": "Cardia-Pro",
     "type": "Tablet",
     "strength": "25mg",
     "size": "100 tab",
     "unit": "Box of 100"},
    {"base_name": "Cardia-Pro",
     "type": "Tablet",
     "strength": "50mg",
     "size": "50 tab",
     "unit": "Box of 50"},
    {"base_name": "Cardia-Pro",
     "type": "Tablet",
     "strength": "50mg",
     "size": "100 tab",
     "unit": "Box of 100"},
    {"base_name": "Cardia-Pro",
     "type": "Tablet",
     "strength": "100mg",
     "size": "100 tab",
     "unit": "Box of 100"},

    # Flexi-Joint Capsules variants
    {"base_name": "Flexi-Joint",
     "type": "Capsule",
     "strength": "200mg",
     "size": "50 cap",
     "unit": "Bottle of 50"},
    {"base_name": "Flexi-Joint",
     "type": "Capsule",
     "strength": "200mg",
     "size": "100 cap",
     "unit": "Bottle of 100"},
    {"base_name": "Flexi-Joint",
     "type": "Capsule",
     "strength": "400mg",
     "size": "50 cap",
     "unit": "Bottle of 50"},
    {"base_name": "Flexi-Joint",
     "type": "Capsule",
     "strength": "400mg",
     "size": "100 cap",
     "unit": "Bottle of 100"},

    # Neuro-Soothe Syrup variants
    {"base_name": "Neuro-Soothe",
     "type": "Syrup",
     "strength": "10mg/5ml",
     "size": "50 ml",
     "unit": "Bottle of 50"},
    {"base_name": "Neuro-Soothe",
     "type": "Syrup",
     "strength": "10mg/5ml",
     "size": "100 ml",
     "unit": "Bottle of 100"},
    {"base_name": "Neuro-Soothe",
     "type": "Syrup",
     "strength": "20mg/5ml",
     "size": "50 ml",
     "unit": "Bottle of 50"},
    {"base_name": "Neuro-Soothe",
     "type": "Syrup",
     "strength": "20mg/5ml",
     "size": "100 ml",
     "unit": "Bottle of 100"},

    # Dermal-Relief Ointment variants
    {"base_name": "Dermal-Relief", "type": "Ointment",
        "strength": "0.5%", "size": "30 g", "unit": "Tube of 30"},
    {"base_name": "Dermal-Relief", "type": "Ointment",
        "strength": "1.0%", "size": "30 g", "unit": "Tube of 30"},
    {"base_name": "Dermal-Relief", "type": "Ointment",
        "strength": "0.5%", "size": "60 g", "unit": "Tube of 60"},
    {"base_name": "Dermal-Relief", "type": "Ointment",
        "strength": "1.0%", "size": "60 g", "unit": "Tube of 60"},

    # Additional variants for comprehensive coverage
    {"base_name": "Pain-Away",
     "type": "Tablet",
     "strength": "500mg",
     "size": "50 tab",
     "unit": "Box of 50"},
    {"base_name": "Pain-Away",
     "type": "Tablet",
     "strength": "500mg",
     "size": "100 tab",
     "unit": "Box of 100"},
    {"base_name": "Immuno-Boost",
     "type": "Capsule",
     "strength": "250mg",
     "size": "60 cap",
     "unit": "Bottle of 60"}
]


def generate_products(n=20):
    products = []

    # Ensure we don't exceed available unique products
    max_products = min(n, len(PRODUCT_CATALOG))

    # Use the first n products from catalog to ensure uniqueness
    selected_products = PRODUCT_CATALOG[:max_products]

    # If n > catalog size, cycle through catalog but add site/batch variants
    if n > len(PRODUCT_CATALOG):
        remaining = n - len(PRODUCT_CATALOG)
        for i in range(remaining):
            base_product = PRODUCT_CATALOG[i % len(PRODUCT_CATALOG)]
            # Create site variant (e.g., different manufacturing site)
            variant = base_product.copy()
            variant["site_variant"] = f"Site-{(i //
                                               len(PRODUCT_CATALOG)) +
                                              2:02d}"
            selected_products.append(variant)

    for i, product_spec in enumerate(selected_products):
        product_id = f"FIN-{i + 1:04d}"

        # Create meaningful product name with strength
        if "site_variant" in product_spec:
            product_name = f"{
                product_spec['base_name']}-{
                product_spec['strength']} [{
                product_spec['site_variant']}]"
        else:
            product_name = f"{
                product_spec['base_name']}-{
                product_spec['strength']}"

        # Cost logic based on strength and type
        if product_spec['type'] == "Tablet":
            base_cost = 75.00
        elif product_spec['type'] == "Capsule":
            base_cost = 120.00
        elif product_spec['type'] == "Syrup":
            base_cost = 95.00
        else:  # Ointment
            base_cost = 150.00

        # Adjust cost based on strength and package size
        strength_multiplier = 1.0
        if "mg" in product_spec['strength']:
            try:
                mg_value = float(product_spec['strength'].split('mg')[0])
                # Higher strength = higher cost
                strength_multiplier = 1.0 + (mg_value / 500.0)
            except BaseException:
                strength_multiplier = 1.0

        size_multiplier = 1.0
        if "100" in product_spec['size'] or "60" in product_spec['size']:
            size_multiplier = 1.3  # Larger packages cost more

        # Edge cases for cost variation
        if i == 0:
            cost = 50.00  # Lowest cost product
        elif i == len(selected_products) - 1:
            cost = 500.00  # Highest cost product
        else:
            cost = round(
                base_cost *
                strength_multiplier *
                size_multiplier *
                random.uniform(
                    0.8,
                    1.2),
                2)

        products.append({
            "Product_ID": product_id,
            "Product_Name": product_name,
            "Product_Type": product_spec['type'],
            "Unit_of_Measure": product_spec['unit'],
            "Size": product_spec['size'],
            "Standard_Cost_EUR": f"{cost:.2f}"
        })

    return pd.DataFrame(products)


if __name__ == "__main__":
    output_path = sys.argv[1] if len(sys.argv) > 1 else "../products.csv"
    df = generate_products()
    df.to_csv(output_path, index=False)
    print(f"Products table generated: {output_path}")
