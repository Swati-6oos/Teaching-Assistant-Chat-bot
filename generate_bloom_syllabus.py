"""
Generate Enhanced Syllabus with Bloom's Taxonomy Classification

This script creates a comprehensive syllabus by:
1. Loading the cleaned VTU syllabus data
2. Classifying outcomes using Bloom's Taxonomy
3. Generating learning objectives for each cognitive level
4. Creating reports and visualizations
"""

import pandas as pd
import os
import sys
from bloom_taxonomy import (
    generate_bloom_syllabus_enhancement,
    create_bloom_distribution_report,
    print_bloom_report,
    enhance_syllabus_with_objectives,
    get_bloom_level_name
)

def main():
    csv_path = "vtu_all_branches_syllabus_cleaned.csv"
    
    # Check if cleaned CSV exists
    if not os.path.exists(csv_path):
        print(f"Error: {csv_path} not found. Please run clean_vtu_syllabus.py first.")
        sys.exit(1)
    
    print("Loading cleaned syllabus data...")
    df = pd.read_csv(csv_path)
    print(f"Loaded {len(df)} rows")
    
    # Enhance with Bloom's Taxonomy
    print("\nClassifying outcomes using Bloom's Taxonomy...")
    df_enhanced = enhance_syllabus_with_objectives(df, "vtu_syllabus_with_bloom.csv")
    
    print(f"Enhanced syllabus created with {len(df_enhanced)} rows")
    print("\nColumns in enhanced syllabus:")
    for col in df_enhanced.columns:
        print(f"  - {col}")
    
    # Generate and print distribution report
    print("\nGenerating Bloom's Taxonomy distribution report...")
    report = create_bloom_distribution_report(df_enhanced)
    print_bloom_report(report)
    
    # Show sample enhanced rows
    print("\nSample Enhanced Rows:")
    print("="*100)
    display_cols = ['branch', 'course_name', 'unit_number', 'bloom_name', 'bloom_confidence', 'learning_objective']
    available_cols = [col for col in display_cols if col in df_enhanced.columns]
    
    if len(df_enhanced) > 0:
        sample = df_enhanced[available_cols].head(5)
        for idx, row in sample.iterrows():
            print(f"\nRow {idx}:")
            for col in available_cols:
                val = row[col]
                if isinstance(val, float):
                    print(f"  {col}: {val:.2f}")
                else:
                    print(f"  {col}: {str(val)[:60]}")
    
    # Summary statistics
    print("\n" + "="*100)
    print("SUMMARY STATISTICS")
    print("="*100)
    if 'bloom_level' in df_enhanced.columns:
        avg_bloom = df_enhanced['bloom_level'].mean()
        print(f"Average Bloom's Level: {avg_bloom:.2f} ({get_bloom_level_name(round(avg_bloom))})")
        print(f"Average Confidence: {df_enhanced['bloom_confidence'].mean():.2f}")
    
    print("\nEnhanced syllabus saved as: vtu_syllabus_with_bloom.csv")
    print("\nBloom's Taxonomy implementation completed successfully!")

if __name__ == "__main__":
    main()
