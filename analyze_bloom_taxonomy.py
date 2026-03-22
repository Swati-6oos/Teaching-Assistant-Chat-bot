"""
Bloom's Taxonomy Analysis and Visualization

Analyze the distribution of learning objectives across Bloom's levels
and generate reports for curriculum assessment.
"""

import pandas as pd
import os
import sys
from bloom_taxonomy import (
    get_bloom_level_name,
    get_bloom_level_description,
    BLOOM_LEVELS
)

def analyze_bloom_distribution(csv_path: str = "vtu_syllabus_with_bloom.csv"):
    """Analyze and visualize Bloom's Taxonomy distribution."""
    
    if not os.path.exists(csv_path):
        print(f"Error: {csv_path} not found. Run generate_bloom_syllabus.py first.")
        sys.exit(1)
    
    df = pd.read_csv(csv_path)
    
    if 'bloom_level' not in df.columns:
        print("Error: bloom_level column not found in CSV.")
        sys.exit(1)
    
    print("\n" + "="*80)
    print("BLOOM'S TAXONOMY ANALYSIS REPORT")
    print("="*80)
    
    # Overall statistics
    print("\nOVERALL STATISTICS:")
    print(f"  Total Items: {len(df)}")
    print(f"  Average Bloom Level: {df['bloom_level'].mean():.2f}")
    print(f"  Average Confidence: {df['bloom_confidence'].mean():.2f}")
    print(f"  Median Bloom Level: {df['bloom_level'].median():.0f}")
    
    # Distribution by level
    print("\nDISTRIBUTION BY BLOOM'S LEVEL:")
    print("-" * 80)
    
    distribution = df['bloom_level'].value_counts().sort_index()
    for level in range(1, 7):
        count = distribution.get(level, 0)
        pct = (count / len(df)) * 100 if len(df) > 0 else 0
        level_name = get_bloom_level_name(level)
        bar_length = int(pct / 2)
        bar = "█" * bar_length
        print(f"{level}. {level_name:12} | {count:3} items ({pct:5.1f}%) | {bar}")
    
    # Branch-wise distribution
    if 'branch' in df.columns:
        print("\nDISTRIBUTION BY BRANCH:")
        print("-" * 80)
        for branch in df['branch'].unique():
            if pd.isna(branch):
                continue
            branch_df = df[df['branch'] == branch]
            avg_level = branch_df['bloom_level'].mean()
            count = len(branch_df)
            print(f"  {branch}: {count} items | Avg Level: {avg_level:.2f} ({get_bloom_level_name(round(avg_level))})")
    
    # Course-wise distribution
    if 'course_name' in df.columns:
        print("\nTOP COURSES BY COGNITIVE COMPLEXITY:")
        print("-" * 80)
        course_stats = df.groupby('course_name').agg({
            'bloom_level': ['mean', 'count']
        }).round(2)
        course_stats.columns = ['Avg Level', 'Count']
        course_stats = course_stats.sort_values('Avg Level', ascending=False)
        
        for course, row in course_stats.head(10).iterrows():
            avg_level = row['Avg Level']
            count = int(row['Count'])
            level_name = get_bloom_level_name(round(avg_level))
            print(f"  {course[:50]:50} | {count:3} items | {level_name}")
    
    # Items by level with examples
    print("\nSAMPLE ITEMS BY BLOOM'S LEVEL:")
    print("-" * 80)
    for level in range(1, 7):
        level_items = df[df['bloom_level'] == level]
        if len(level_items) > 0:
            level_name = get_bloom_level_name(level)
            desc = get_bloom_level_description(level)
            print(f"\n{level}. {level_name.upper()}: {desc}")
            print(f"   Sample items ({len(level_items)} total):")
            
            for _, item in level_items.head(2).iterrows():
                if 'course_name' in item and pd.notna(item['course_name']):
                    content = str(item['course_name'])[:40]
                elif 'unit_title' in item and pd.notna(item['unit_title']):
                    content = str(item['unit_title'])[:40]
                else:
                    content = "N/A"
                
                conf = item.get('bloom_confidence', 0.0)
                print(f"     - {content} (confidence: {conf:.2f})")
    
    # Recommendations
    print("\nCURRICULUM ASSESSMENT RECOMMENDATIONS:")
    print("-" * 80)
    
    lower_order = (df['bloom_level'] <= 2).sum()
    higher_order = (df['bloom_level'] >= 4).sum()
    lower_pct = (lower_order / len(df)) * 100 if len(df) > 0 else 0
    higher_pct = (higher_order / len(df)) * 100 if len(df) > 0 else 0
    
    print(f"\nLower-Order Thinking (Levels 1-2): {lower_order} items ({lower_pct:.1f}%)")
    print(f"Higher-Order Thinking (Levels 4-6): {higher_order} items ({higher_pct:.1f}%)")
    
    if lower_pct > 60:
        print("\n  ⚠️  RECOMMENDATION: High proportion of lower-order objectives.")
        print("     Consider adding more analysis, evaluation, and creation tasks.")
    elif higher_pct > 50:
        print("\n  ✓  RECOMMENDATION: Good balance with significant higher-order thinking.")
    else:
        print("\n  ✓  RECOMMENDATION: Reasonable distribution across cognitive levels.")
    
    # Save detailed report
    report_file = "bloom_analysis_report.csv"
    report_data = df[['branch', 'course_name', 'unit_title', 'bloom_level', 'bloom_name', 'bloom_confidence']].copy()
    report_data.to_csv(report_file, index=False)
    print(f"\nDetailed report saved to: {report_file}")
    
    print("\n" + "="*80)

if __name__ == "__main__":
    analyze_bloom_distribution()
