"""
Bloom's Taxonomy Implementation for Syllabus Generation

This module provides tools to classify learning outcomes and objectives
according to Bloom's Taxonomy levels and generate enhanced syllabi.

Bloom's Levels (from lowest to highest cognitive complexity):
1. Remember - Recall facts and basic concepts
2. Understand - Explain ideas or concepts
3. Apply - Use information in new situations
4. Analyze - Draw connections among ideas
5. Evaluate - Justify a stand or decision
6. Create - Produce new or original work
"""

import pandas as pd
from typing import Dict, List, Tuple
import re

# Bloom's Taxonomy level definitions
BLOOM_LEVELS = {
    1: {
        "name": "Remember",
        "description": "Recall facts and basic concepts",
        "keywords": ["recall", "remember", "define", "list", "repeat", "reproduce", "state", "know", "identify", "name"],
    },
    2: {
        "name": "Understand",
        "description": "Explain ideas or concepts",
        "keywords": ["explain", "understand", "describe", "classify", "interpret", "summarize", "discuss", "identify", "clarify", "demonstrate"],
    },
    3: {
        "name": "Apply",
        "description": "Use information in new situations",
        "keywords": ["apply", "use", "implement", "solve", "execute", "compute", "construct", "model", "schedule", "demonstrate"],
    },
    4: {
        "name": "Analyze",
        "description": "Draw connections among ideas",
        "keywords": ["analyze", "compare", "contrast", "distinguish", "differentiate", "examine", "correlate", "debate", "organize", "categorize"],
    },
    5: {
        "name": "Evaluate",
        "description": "Justify a stand or decision",
        "keywords": ["evaluate", "assess", "judge", "critique", "justify", "defend", "argue", "appraise", "decide", "recommend"],
    },
    6: {
        "name": "Create",
        "description": "Produce new or original work",
        "keywords": ["create", "design", "develop", "propose", "formulate", "invent", "produce", "generate", "synthesize", "compile"],
    },
}

def classify_outcome(text: str) -> Tuple[int, float]:
    """
    Classify a learning outcome to a Bloom's Taxonomy level.
    
    Args:
        text: Learning outcome text to classify
        
    Returns:
        Tuple of (bloom_level: 1-6, confidence: 0-1)
    """
    if not text or not isinstance(text, str):
        return 1, 0.0
    
    text_lower = text.lower()
    scores = {}
    
    # Score each level based on keyword matches
    for level, info in BLOOM_LEVELS.items():
        matches = sum(1 for kw in info["keywords"] if kw in text_lower)
        scores[level] = matches
    
    # Find the level with highest match count
    if max(scores.values()) == 0:
        return 1, 0.2  # Default to Remember with low confidence
    
    best_level = max(scores, key=scores.get)
    max_matches = scores[best_level]
    total_keywords = len(BLOOM_LEVELS[best_level]["keywords"])
    confidence = min(max_matches / total_keywords, 1.0)
    
    return best_level, confidence

def get_bloom_level_name(level: int) -> str:
    """Get the name of a Bloom's Taxonomy level."""
    return BLOOM_LEVELS.get(level, {}).get("name", "Unknown")

def get_bloom_level_description(level: int) -> str:
    """Get the description of a Bloom's Taxonomy level."""
    return BLOOM_LEVELS.get(level, {}).get("description", "Unknown")

def generate_bloom_syllabus_enhancement(df: pd.DataFrame) -> pd.DataFrame:
    """
    Enhance a syllabus DataFrame with Bloom's Taxonomy classifications.
    
    Args:
        df: DataFrame with learning outcomes (expects 'outcome_description' column)
        
    Returns:
        Enhanced DataFrame with bloom_level and bloom_confidence columns
    """
    df_enhanced = df.copy()
    
    # Classify outcomes
    if 'outcome_description' in df_enhanced.columns:
        classifications = df_enhanced['outcome_description'].apply(
            lambda x: classify_outcome(x) if pd.notna(x) else (1, 0.0)
        )
        df_enhanced[['bloom_level', 'bloom_confidence']] = pd.DataFrame(
            classifications.tolist(), index=df_enhanced.index
        )
        df_enhanced['bloom_name'] = df_enhanced['bloom_level'].apply(get_bloom_level_name)
    else:
        # Fallback: classify based on unit_content
        if 'unit_content' in df_enhanced.columns:
            classifications = df_enhanced['unit_content'].apply(
                lambda x: classify_outcome(x) if pd.notna(x) else (1, 0.0)
            )
            df_enhanced[['bloom_level', 'bloom_confidence']] = pd.DataFrame(
                classifications.tolist(), index=df_enhanced.index
            )
            df_enhanced['bloom_name'] = df_enhanced['bloom_level'].apply(get_bloom_level_name)
    
    return df_enhanced

def generate_learning_objectives_by_bloom(course_name: str, bloom_level: int, content: str) -> str:
    """
    Generate learning objectives for a specific Bloom's level.
    
    Args:
        course_name: Name of the course
        bloom_level: Bloom's Taxonomy level (1-6)
        content: Course content/unit content
        
    Returns:
        Generated learning objective text
    """
    verbs = BLOOM_LEVELS.get(bloom_level, {}).get("keywords", [])[:3]
    verb = verbs[0].capitalize() if verbs else "Learn"
    
    objective = f"After completing this unit, students will be able to {verb.lower()} {content[:50]}..."
    return objective

def create_bloom_distribution_report(df: pd.DataFrame) -> Dict:
    """
    Create a report showing distribution of outcomes across Bloom's levels.
    
    Args:
        df: Enhanced DataFrame with bloom_level column
        
    Returns:
        Dictionary with distribution statistics
    """
    report = {}
    
    if 'bloom_level' not in df.columns:
        return report
    
    for level in range(1, 7):
        count = (df['bloom_level'] == level).sum()
        level_name = get_bloom_level_name(level)
        report[level_name] = {
            "count": count,
            "percentage": (count / len(df) * 100) if len(df) > 0 else 0,
            "description": get_bloom_level_description(level)
        }
    
    return report

def print_bloom_report(report: Dict):
    """Print a formatted Bloom's Taxonomy distribution report."""
    print("\n" + "="*70)
    print("BLOOM'S TAXONOMY DISTRIBUTION REPORT")
    print("="*70)
    
    for level_name, stats in report.items():
        print(f"\n{level_name.upper()}")
        print(f"  Count: {stats['count']}")
        print(f"  Percentage: {stats['percentage']:.1f}%")
        print(f"  Description: {stats['description']}")
    
    print("\n" + "="*70 + "\n")

def enhance_syllabus_with_objectives(df: pd.DataFrame, output_file: str = None) -> pd.DataFrame:
    """
    Create an enhanced syllabus with Bloom's Taxonomy-based learning objectives.
    
    Args:
        df: Input DataFrame with course/unit information
        output_file: Optional file path to save the enhanced syllabus
        
    Returns:
        Enhanced DataFrame with Bloom's Taxonomy classifications and objectives
    """
    df_enhanced = generate_bloom_syllabus_enhancement(df)
    
    # Generate learning objectives if outcomes exist
    if 'outcome_description' in df_enhanced.columns:
        df_enhanced['learning_objective'] = df_enhanced.apply(
            lambda row: generate_learning_objectives_by_bloom(
                row.get('course_name', 'Course'),
                row.get('bloom_level', 1),
                str(row.get('unit_content', 'topic'))[:50]
            ),
            axis=1
        )
    
    # Save if output file specified
    if output_file:
        df_enhanced.to_csv(output_file, index=False)
        print(f"Enhanced syllabus saved to {output_file}")
    
    return df_enhanced


if __name__ == "__main__":
    # Example usage
    print("Bloom's Taxonomy Module loaded successfully!")
    print("\nExample classifications:")
    
    test_outcomes = [
        "Students will be able to identify the key components of a digital circuit.",
        "Students will analyze and compare different digital logic gates.",
        "Students will design and implement a digital system using FPGA.",
        "Students will evaluate the performance of their implemented design.",
        "Students will understand the fundamentals of Boolean algebra.",
    ]
    
    for outcome in test_outcomes:
        level, confidence = classify_outcome(outcome)
        print(f"  '{outcome[:50]}...'")
        print(f"    → {get_bloom_level_name(level)} (confidence: {confidence:.2f})\n")
