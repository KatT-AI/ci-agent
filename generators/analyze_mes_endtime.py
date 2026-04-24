#!/usr/bin/env python3
"""
MES End Time Analysis Tool

This script analyzes MES Electronic Batch Records to identify batches with missing End_Time values
and provides detailed statistics on batch completion status.

Usage:
    python analyze_mes_endtime.py <path_to_mes_ebr_file>

Output:
    - Total number of batches
    - Number of batches with End_Time values
    - Number of batches without End_Time values
    - Breakdown by batch status (Completed, Running, Cancelled, Aborted)
    - Average processing time for completed batches
    - Longest and shortest batch durations
"""

import os
import sys
import pandas as pd
from datetime import datetime


def analyze_mes_endtime(mes_ebr_file):
    """
    Analyze MES Electronic Batch Records for End_Time completeness and batch statistics

    Args:
        mes_ebr_file (str): Path to MES Electronic Batch Records CSV file

    Returns:
        str: Formatted analysis report
    """
    # Check if file exists
    if not os.path.exists(mes_ebr_file):
        return f"Error: File not found - {mes_ebr_file}"

    try:
        # Load MES EBR data
        ebr_df = pd.read_csv(mes_ebr_file)

        # Basic validation
        if 'End_Time' not in ebr_df.columns:
            return "Error: End_Time column not found in MES EBR file"

        # Generate report
        report = f"MES End Time Analysis:\n"
        report += f"Total batches: {len(ebr_df)}\n"

        # Count batches with/without End_Time
        has_endtime = ebr_df['End_Time'].notna().sum()
        report += f"Batches with End_Time: {has_endtime}\n"
        report += f"Batches without End_Time: {len(ebr_df) - has_endtime}\n"

        # Add status breakdown
        if 'Status' in ebr_df.columns:
            report += f"\nStatus Breakdown:\n"
            status_counts = ebr_df['Status'].value_counts()
            for status, count in status_counts.items():
                report += f"- {status}: {count}\n"

            # Count completed batches without End_Time (potential data issue)
            completed_without_endtime = len(
                ebr_df[(ebr_df['Status'] == 'Completed') & (ebr_df['End_Time'].isna())])
            if completed_without_endtime > 0:
                report += f"\nWARNING: {completed_without_endtime} batches marked as Completed but missing End_Time\n"

        # Calculate processing times for completed batches with both start and
        # end times
        if 'Start_Time' in ebr_df.columns and 'End_Time' in ebr_df.columns:
            # Convert to datetime if they're not already
            try:
                if ebr_df['Start_Time'].dtype == 'object':
                    ebr_df['Start_Time'] = pd.to_datetime(ebr_df['Start_Time'])
                if ebr_df['End_Time'].dtype == 'object':
                    ebr_df['End_Time'] = pd.to_datetime(ebr_df['End_Time'])

                # Filter for completed batches with both times
                completed_df = ebr_df[(ebr_df['Status'] == 'Completed') &
                                      (ebr_df['Start_Time'].notna()) &
                                      (ebr_df['End_Time'].notna())]

                if len(completed_df) > 0:
                    # Calculate duration in hours
                    completed_df['Duration_Hours'] = (
                        completed_df['End_Time'] - completed_df['Start_Time']).dt.total_seconds() / 3600

                    avg_duration = completed_df['Duration_Hours'].mean()
                    max_duration = completed_df['Duration_Hours'].max()
                    min_duration = completed_df['Duration_Hours'].min()

                    report += f"\nProcessing Time Analysis (Completed Batches):\n"
                    report += f"- Average Duration: {avg_duration:.2f} hours\n"
                    report += f"- Longest Duration: {max_duration:.2f} hours\n"
                    report += f"- Shortest Duration: {
                        min_duration:.2f} hours\n"

                    # Compare with Expected_Duration if available
                    if 'Expected_Duration_hr' in ebr_df.columns:
                        completed_df['Duration_Diff'] = completed_df['Duration_Hours'] - \
                            completed_df['Expected_Duration_hr']
                        avg_diff = completed_df['Duration_Diff'].mean()

                        over_expected = len(
                            completed_df[completed_df['Duration_Diff'] > 0])
                        under_expected = len(
                            completed_df[completed_df['Duration_Diff'] < 0])

                        report += f"\nComparison to Expected Duration:\n"
                        report += f"- Average Difference: {
                            avg_diff:.2f} hours\n"
                        report += f"- Batches Over Expected Time: {over_expected} ({
                            over_expected / len(completed_df) * 100:.1f}%)\n"
                        report += f"- Batches Under Expected Time: {under_expected} ({
                            under_expected / len(completed_df) * 100:.1f}%)\n"
            except Exception as e:
                report += f"\nError calculating processing times: {str(e)}\n"

        return report

    except Exception as e:
        return f"Error analyzing MES End Time data: {str(e)}"


def main():
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <path_to_mes_ebr_file>")
        sys.exit(1)

    mes_ebr_file = sys.argv[1]
    report = analyze_mes_endtime(mes_ebr_file)
    print(report)


if __name__ == "__main__":
    main()
