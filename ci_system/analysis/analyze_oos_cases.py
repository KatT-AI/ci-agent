import pandas as pd
import os
from datetime import datetime


def analyze_oos_cases():
    """Analyze OOS cases to help choose the best one for prototype"""

    # Find the latest OOS results
    ci_outputs_dir = 'ci_system/ci_outputs'
    oos_folders = [d for d in os.listdir(
        ci_outputs_dir) if d.startswith('ci_results_')]
    latest_folder = sorted(oos_folders)[-1]
    oos_file = os.path.join(ci_outputs_dir, latest_folder, 'OOS_LIMS_rows.csv')

    # Load OOS data
    oos_data = pd.read_csv(oos_file)

    print("🔍 OOS Cases Analysis for Prototype Selection")
    print("=" * 60)

    # 1. Test Type Distribution
    print("\n📊 Test Type Distribution:")
    test_counts = oos_data['Test_Name'].value_counts()
    for test, count in test_counts.items():
        print(f"  {test}: {count} cases")

    # 2. Severity Analysis (how far from spec)
    print("\n⚠️  Severity Analysis (Most Critical OOS Cases):")
    oos_data['Deviation'] = oos_data.apply(lambda row: abs(
        row['Result_Value'] - (row['Min_Spec'] + row['Max_Spec']) / 2), axis=1)

    # Get the most severe cases
    severe_cases = oos_data.nlargest(5, 'Deviation')
    for _, case in severe_cases.iterrows():
        spec_range = f"{case['Min_Spec']}-{case['Max_Spec']}"
        deviation_pct = (case['Deviation'] /
                         ((case['Max_Spec'] - case['Min_Spec']) / 2)) * 100
        print(f"  {case['Test_Name']}: {case['Result_Value']} {case['Unit']} "
              f"(Spec: {spec_range}) - {deviation_pct:.1f}% deviation")

    # 3. Recent Cases (for realistic timeline)
    print("\n📅 Recent OOS Cases (Last 10):")
    recent_cases = oos_data.head(10)
    for _, case in recent_cases.iterrows():
        print(f"  {case['Test_Name']}: {case['Result_Value']} {case['Unit']} "
              f"on {case['Test_DateTime'][:10]}")

    # 4. Recommendation
    print("\n🎯 RECOMMENDATION for Prototype:")
    print("=" * 40)

    # Choose a case with good characteristics for prototype
    recommended_case = oos_data.iloc[0]  # First case as default

    # Look for a case with multiple OOS results for the same sample
    sample_counts = oos_data['Sample_ID'].value_counts()
    samples_with_multiple_oos = sample_counts[sample_counts > 1]

    if not samples_with_multiple_oos.empty:
        # Choose a sample with multiple OOS results
        sample_with_multiple = samples_with_multiple_oos.index[0]
        recommended_case = oos_data[oos_data['Sample_ID']
                                    == sample_with_multiple].iloc[0]
        print(
            f"✅ RECOMMENDED: Sample {sample_with_multiple} with multiple OOS results")
    else:
        print("✅ RECOMMENDED: First OOS case for simplicity")

    print(f"   Test: {recommended_case['Test_Name']}")
    print(
        f"   Value: {
            recommended_case['Result_Value']} {
            recommended_case['Unit']}")
    print(
        f"   Specification: {recommended_case['Min_Spec']}-{recommended_case['Max_Spec']}")
    print(f"   Sample ID: {recommended_case['Sample_ID']}")
    print(f"   Date: {recommended_case['Test_DateTime'][:10]}")

    # 5. Alternative Options
    print("\n🔄 Alternative Options:")

    # pH Level case (common and easy to understand)
    ph_cases = oos_data[oos_data['Test_Name'] == 'pH Level']
    if not ph_cases.empty:
        ph_case = ph_cases.iloc[0]
        print(f"  Option 1: pH Level - {ph_case['Result_Value']} pH "
              f"(Spec: {ph_case['Min_Spec']}-{ph_case['Max_Spec']})")

    # Purity Test case (critical for pharmaceuticals)
    purity_cases = oos_data[oos_data['Test_Name'] == 'Purity Test']
    if not purity_cases.empty:
        purity_case = purity_cases.iloc[0]
        print(f"  Option 2: Purity Test - {purity_case['Result_Value']}% "
              f"(Spec: {purity_case['Min_Spec']}-{purity_case['Max_Spec']})")

    # Tablet Weight case (easy to visualize)
    weight_cases = oos_data[oos_data['Test_Name'] == 'Tablet Weight']
    if not weight_cases.empty:
        weight_case = weight_cases.iloc[0]
        print(f"  Option 3: Tablet Weight - {weight_case['Result_Value']} mg "
              f"(Spec: {weight_case['Min_Spec']}-{weight_case['Max_Spec']})")

    return recommended_case


if __name__ == "__main__":
    recommended_case = analyze_oos_cases()
