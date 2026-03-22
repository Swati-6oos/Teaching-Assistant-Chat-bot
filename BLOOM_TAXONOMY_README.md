# VTU Syllabus Project with Bloom's Taxonomy Implementation

## Project Overview

This project provides a complete pipeline for VTU (Visvesvaraya Technological University) syllabus processing and enhancement with **Bloom's Taxonomy** classification. It supports cleaning, enriching, storing, and analyzing learning outcomes according to cognitive complexity levels.

## Bloom's Taxonomy Integration

Bloom's Taxonomy is a framework for classifying learning objectives by cognitive complexity:

### Cognitive Levels (1-6)
1. **Remember** - Recall facts and basic concepts
2. **Understand** - Explain ideas or concepts
3. **Apply** - Use information in new situations
4. **Analyze** - Draw connections among ideas
5. **Evaluate** - Justify a stand or decision
6. **Create** - Produce new or original work

### Features

- **Automatic Classification**: Classifies learning outcomes and course content using keyword matching
- **Confidence Scoring**: Provides confidence levels for each classification
- **Learning Objectives Generation**: Automatically generates learning objectives for each cognitive level
- **Distribution Analysis**: Analyzes curriculum balance across cognitive levels
- **Database Integration**: Stores Bloom's classifications in SQLite database
- **Reporting**: Generates comprehensive curriculum assessment reports

## Project Structure

```
mini_project_code/
├── clean_vtu_syllabus.py               # Clean and preprocess VTU data
├── bloom_taxonomy.py                   # Core Bloom's Taxonomy module
├── generate_bloom_syllabus.py           # Generate enhanced syllabus with Bloom's
├── analyze_bloom_taxonomy.py            # Analyze Bloom's distribution
├── load_bloom_to_sqlite.py              # Load data with Bloom's to SQLite
├── load_vtu_syllabus_to_sqlite.py       # Basic SQLite loader
├── load_vtu_syllabus_to_postgres.py     # PostgreSQL loader (optional)
├── rag_chromadb_demo.py                 # RAG demo with ChromaDB
└── README.md                            # This file
```

## Installation & Setup

### 1. Create Virtual Environment (Recommended)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

### 2. Install Dependencies

```powershell
python -m pip install pandas numpy psycopg2-binary sentence-transformers chromadb
```

## Usage Guide

### Step 1: Clean the VTU Syllabus Data

```powershell
python clean_vtu_syllabus.py
```

**Output**: `vtu_all_branches_syllabus_cleaned.csv`

This script:
- Removes duplicate entries
- Filters for valid data (branch name present)
- Standardizes course codes and branch names
- Splits long unit content into chunks (max 512 chars)

### Step 2: Generate Enhanced Syllabus with Bloom's Taxonomy

```powershell
python generate_bloom_syllabus.py
```

**Output**: `vtu_syllabus_with_bloom.csv`

This script:
- Classifies all learning outcomes to Bloom's levels
- Generates learning objectives for each item
- Creates distribution reports
- Adds `bloom_level`, `bloom_confidence`, `bloom_name`, and `learning_objective` columns

### Step 3: Analyze Bloom's Distribution

```powershell
python analyze_bloom_taxonomy.py
```

**Output**: `bloom_analysis_report.csv`

This script generates:
- Overall statistics (average level, confidence)
- Distribution by branch and course
- Curriculum assessment recommendations
- Sample items from each Bloom's level

### Step 4: Load to Database

#### Option A: SQLite (Recommended - No Installation Required)

```powershell
python load_bloom_to_sqlite.py
```

**Output**: `vtu_syllabus_bloom.db`

#### Option B: PostgreSQL (Optional)

```powershell
# Set environment variables
$env:PGUSER='your_username'
$env:PGPASSWORD='your_password'
$env:PGDATABASE='vtu_syllabus'
$env:PGHOST='localhost'

python load_vtu_syllabus_to_postgres.py
```

## Bloom's Taxonomy Module API

### Core Functions

#### `classify_outcome(text: str) -> Tuple[int, float]`
Classify a learning outcome to a Bloom's level.

```python
from bloom_taxonomy import classify_outcome

level, confidence = classify_outcome("Students will analyze digital circuits")
print(f"Level: {level}, Confidence: {confidence}")  # Level: 4 (Analyze)
```

#### `generate_bloom_syllabus_enhancement(df: pd.DataFrame) -> pd.DataFrame`
Enhance a DataFrame with Bloom's classifications.

```python
from bloom_taxonomy import generate_bloom_syllabus_enhancement

df_enhanced = generate_bloom_syllabus_enhancement(df)
print(df_enhanced[['course_name', 'bloom_level', 'bloom_name']])
```

#### `create_bloom_distribution_report(df: pd.DataFrame) -> Dict`
Generate a distribution report of Bloom's levels.

```python
from bloom_taxonomy import create_bloom_distribution_report

report = create_bloom_distribution_report(df_enhanced)
for level_name, stats in report.items():
    print(f"{level_name}: {stats['count']} items ({stats['percentage']:.1f}%)")
```

#### `enhance_syllabus_with_objectives(df: pd.DataFrame, output_file: str) -> pd.DataFrame`
Create a complete enhanced syllabus with learning objectives.

```python
from bloom_taxonomy import enhance_syllabus_with_objectives

df_enhanced = enhance_syllabus_with_objectives(df, "enhanced_syllabus.csv")
```

## Example Output

### Enhanced Syllabus CSV Columns

```
branch,course_name,unit_number,bloom_level,bloom_name,bloom_confidence,learning_objective
FIRST YEAR,"2025 Scheme",1,2,Understand,0.15,"After completing this unit, students will understand..."
CSE-ISE,"Digital Logic",2,4,Analyze,0.22,"After completing this unit, students will analyze..."
```

### Analysis Report Output

```
BLOOM'S TAXONOMY DISTRIBUTION BY COURSE:

CSE-ISE:
  1. Remember   - 2 items (12%)
  2. Understand - 3 items (18%)
  3. Apply      - 4 items (24%)
  4. Analyze    - 5 items (29%)
  5. Evaluate   - 2 items (12%)
  6. Create     - 1 item  (6%)

RECOMMENDATION: Good distribution with significant higher-order thinking
```

## Database Schema

### SQLite Tables (with Bloom's fields)

#### `units` table
```sql
CREATE TABLE units (
    unit_id INTEGER PRIMARY KEY,
    course_id INTEGER,
    unit_number TEXT,
    unit_title TEXT,
    unit_content TEXT,
    bloom_level INTEGER,      -- 1-6
    bloom_name TEXT,          -- 'Remember', 'Understand', etc.
    bloom_confidence REAL     -- 0.0-1.0
);
```

#### `outcomes` table
```sql
CREATE TABLE outcomes (
    outcome_id INTEGER PRIMARY KEY,
    course_id INTEGER,
    outcome_description TEXT,
    bloom_level INTEGER,
    bloom_name TEXT,
    bloom_confidence REAL
);
```

## Advanced Usage

### Custom Bloom's Classification

```python
from bloom_taxonomy import BLOOM_LEVELS, classify_outcome

# View all Bloom's keywords
for level, info in BLOOM_LEVELS.items():
    print(f"Level {level}: {info['keywords']}")

# Classify custom outcome
outcome = "Synthesize a new algorithm for matrix multiplication"
level, conf = classify_outcome(outcome)
print(f"Classification: {level} (confidence: {conf:.2f})")
```

### Generate Learning Objectives

```python
from bloom_taxonomy import generate_learning_objectives_by_bloom

objective = generate_learning_objectives_by_bloom(
    course_name="Data Structures",
    bloom_level=4,  # Analyze
    content="Array operations and complexity analysis"
)
print(objective)
# Output: "After completing this unit, students will analyze array operations..."
```

### Query Bloom's Data from SQLite

```python
import sqlite3

conn = sqlite3.connect('vtu_syllabus_bloom.db')
cur = conn.cursor()

# Get all high-order thinking outcomes (levels 4-6)
cur.execute("""
    SELECT outcome_description, bloom_name, bloom_confidence
    FROM outcomes
    WHERE bloom_level >= 4
    ORDER BY bloom_level DESC
""")

for desc, level, conf in cur.fetchall():
    print(f"{level}: {desc} (confidence: {conf:.2f})")

conn.close()
```

## Quality Metrics

- **Confidence Scoring**: Each classification includes a confidence score (0.0-1.0)
- **Keyword Matching**: Uses domain-specific keywords for each Bloom's level
- **Fallback Logic**: Defaults to "Remember" level with low confidence if no keywords match
- **Extensible**: Easy to customize keywords for specific domains

## Recommendations for Curriculum Design

### Balanced Distribution Target
- **Lower-order (1-2)**: 20-30% of objectives
- **Middle-order (3)**: 30-40% of objectives
- **Higher-order (4-6)**: 30-50% of objectives

### Assessment Tips
- Use Bloom's levels to design varied assessment methods
- Higher levels require more complex evaluation approaches
- Consider scaffolding from lower to higher levels across semester

## Troubleshooting

### Issue: "No module named 'bloom_taxonomy'"
**Solution**: Ensure `bloom_taxonomy.py` is in the same directory or in your Python path.

### Issue: All outcomes classified as "Remember"
**Solution**: Check if outcomes contain specific Bloom's keywords. Update keywords in `BLOOM_LEVELS` dict if needed.

### Issue: SQLite database not created
**Solution**: Ensure `vtu_all_branches_syllabus_cleaned.csv` exists. Run `clean_vtu_syllabus.py` first.

## Contributing

To extend the Bloom's Taxonomy implementation:

1. Update `BLOOM_LEVELS` dict with new keywords
2. Modify classification algorithm in `classify_outcome()`
3. Add custom reporting functions
4. Enhance database schema if needed

## License

This project is part of the VTU Syllabus Processing System.

## References

- Bloom, B. S. (1956). *Taxonomy of Educational Objectives*
- Revised Bloom's Taxonomy (Anderson & Krathwohl, 2001)
- VTU Official Syllabus Documentation

## Contact & Support

For issues or questions about Bloom's Taxonomy implementation, refer to:
- `bloom_taxonomy.py` - Core module documentation
- Generated analysis reports for curriculum insights
- SQLite database for detailed queries
