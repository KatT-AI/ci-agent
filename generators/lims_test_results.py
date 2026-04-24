import pandas as pd
import random
import os
from datetime import datetime, timedelta


def get_lims_samples_path(lims_samples_dir):
    samples_path = os.path.join(lims_samples_dir, "LIMS_Samples.csv")
    if not os.path.exists(samples_path):
        raise FileNotFoundError(
            "Missing LIMS_Samples.csv in provided LIMS folder.")
    return samples_path, lims_samples_dir


TEST_IDS = [f"T-{i:03d}" for i in range(1, 11)]

# Test definitions with realistic pharmaceutical specifications
TEST_SPECIFICATIONS = {"T-001": {"name": "Assay (Potency)",
                                 "unit": "% LC",  # % of Label Claim
                                 "mean": 99.5,
                                 "std": 1.2,
                                 "min_spec": 95.0,
                                 "max_spec": 105.0,
                                 "description": "Measures the percentage of labeled active ingredient content"},
                       "T-002": {"name": "pH Level",
                                 "unit": "pH",
                                 "mean": 7.0,
                                 "std": 0.3,
                                 "min_spec": 6.5,
                                 "max_spec": 7.5,
                                 "description": "Measures the acidity/alkalinity of the product"},
                       "T-003": {"name": "Moisture Content",
                                 "unit": "%",
                                 "mean": 2.5,
                                 "std": 0.8,
                                 "min_spec": 0.5,
                                 "max_spec": 4.0,
                                 "description": "Measures the water content in solid dosage forms"},
                       "T-004": {"name": "Related Substances",
                                 "unit": "%",
                                 "mean": 0.05,
                                 "std": 0.02,
                                 "min_spec": 0.0,
                                 "max_spec": 0.2,
                                 "description": "Measures the level of impurities and degradation products"},
                       "T-005": {"name": "Content Uniformity",
                                 "unit": "% LC",
                                 "mean": 100.0,
                                 "std": 2.0,
                                 "min_spec": 95.0,
                                 "max_spec": 105.0,
                                 "description": "Measures uniformity of active ingredient in individual units"},
                       "T-006": {"name": "Dissolution",
                                 "unit": "% dissolved",
                                 "mean": 85.0,
                                 "std": 5.0,
                                 "min_spec": 75.0,
                                 "max_spec": 110.0,
                                 "description": "Measures the percentage dissolved in specified time"},
                       "T-007": {"name": "Tablet Hardness",
                                 "unit": "N",
                                 "mean": 80.0,
                                 "std": 15.0,
                                 "min_spec": 50.0,
                                 "max_spec": 120.0,
                                 "description": "Measures the mechanical strength of tablets"},
                       "T-008": {"name": "Friability",
                                 "unit": "%",
                                 "mean": 0.3,
                                 "std": 0.1,
                                 "min_spec": 0.0,
                                 "max_spec": 1.0,
                                 "description": "Measures the tendency of tablets to break during handling"},
                       "T-009": {"name": "Tablet Weight",
                                 "unit": "mg",
                                 "mean": 500.0,
                                 "std": 15.0,
                                 "min_spec": 475.0,
                                 "max_spec": 525.0,
                                 "description": "Measures the weight variation of individual tablets"},
                       "T-010": {"name": "Disintegration Time",
                                 "unit": "min",
                                 "mean": 8.0,
                                 "std": 2.0,
                                 "min_spec": 3.0,
                                 "max_spec": 15.0,
                                 "description": "Measures how long it takes for tablets to disintegrate"}}


def determine_status(test_id, value):
    """Determine status based on whether value is within specifications
    Uses inclusive boundaries (LSL ≤ value ≤ USL = Pass)"""
    spec = TEST_SPECIFICATIONS[test_id]
    min_spec = spec["min_spec"]
    max_spec = spec["max_spec"]

    # Round to avoid floating point precision issues
    value = round(value, 4)
    min_spec = round(min_spec, 4)
    max_spec = round(max_spec, 4)

    if min_spec <= value <= max_spec:
        return "Pass"
    else:
        return "OOS"


def generate_test_results(
        n_results=600,
        output_dir="output",
        lims_samples_dir=None):
    if lims_samples_dir is None:
        raise ValueError(
            "lims_samples_dir must be provided for LIMS test results generation.")
    samples_path, save_dir = get_lims_samples_path(lims_samples_dir)
    samples = pd.read_csv(samples_path)
    results = []
    result_id = 54321

    for i, row in enumerate(samples.itertuples()):
        sample_id = row.Sample_ID
        sampled_dt = datetime.strptime(
            row.Sampled_DateTime, "%Y-%m-%dT%H:%M:%SZ")
        for j in range(3):
            test_id = random.choice(TEST_IDS)
            spec = TEST_SPECIFICATIONS[test_id]
            mean, std = spec["mean"], spec["std"]

            # Generate value with realistic OOS rate (1-3% in pharma)
            if random.random() < 0.02:  # 2% chance of OOS (realistic for pharma)
                # Generate OOS value outside specifications
                if random.random() < 0.5:
                    # Below spec
                    deviation = random.uniform(0.5, 1.5) * std
                    value = spec["min_spec"] - deviation
                else:
                    # Above spec
                    deviation = random.uniform(0.5, 1.5) * std
                    value = spec["max_spec"] + deviation
            else:
                # Generate normal value WITHIN specifications (guaranteed Pass)
                # Use truncated normal to ensure values stay within spec limits
                attempts = 0
                while attempts < 10:
                    value = random.normalvariate(mean, std)
                    # Ensure value is within specification limits (inclusive)
                    if spec["min_spec"] <= value <= spec["max_spec"]:
                        break
                    attempts += 1

                # Fallback: generate value safely within spec range
                if attempts >= 10:
                    # Generate value between min_spec and max_spec with bias
                    # toward mean
                    range_width = spec["max_spec"] - spec["min_spec"]
                    value = spec["min_spec"] + \
                        (range_width * random.uniform(0.2, 0.8))

            # Ensure non-negative values for impurity tests
            if test_id == "T-004" and value < 0:
                value = abs(value) * 0.1  # Convert to small positive value

            # Determine status based on specifications
            status = determine_status(test_id, value)

            test_dt = sampled_dt + timedelta(hours=random.randint(1, 48))
            results.append({
                "Result_ID": result_id,
                "Sample_ID": sample_id,
                "Test_ID": test_id,
                "Test_Name": spec["name"],
                "Result_Value": round(value, 2),
                "Unit": spec["unit"],
                "Min_Spec": spec["min_spec"],
                "Max_Spec": spec["max_spec"],
                "Status": status,
                "Test_DateTime": test_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
            })
            result_id += 1

    df = pd.DataFrame(results)
    save_path = os.path.join(save_dir, "LIMS_Test_Results.csv")
    df.to_csv(save_path, index=False)
    print(f"LIMS Test Results table generated: {save_path}")
    return df


if __name__ == "__main__":
    generate_test_results()
