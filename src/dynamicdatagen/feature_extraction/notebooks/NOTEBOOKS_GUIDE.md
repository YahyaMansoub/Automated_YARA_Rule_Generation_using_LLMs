# Notebooks Guide

This guide explains the purpose of each notebook and when to use them.

---

## Main Pipeline

### `full_pipeline.ipynb` 
**Purpose**: Complete end-to-end pipeline for YARA rule generation from malware behavioral data

**What it does**:
1. Loads CAPE sandbox reports and malware family labels
2. Extracts behavioral and static features as tokens
3. Trains a logistic regression classifier
4. Identifies discriminative features per family
5. Generates YARA rules automatically
6. Outputs models, feature analysis, and rules

**When to use**: 
- Running the complete pipeline on a malware dataset
- Generating YARA rules for multiple families
- Training models for family classification
- Production-ready rule generation

**Documentation**: Fully documented with 22 markdown cells explaining each step

**Outputs**:
- Trained ML models (.joblib files)
- YARA rules (.yar files)
- Feature analysis (JSON files)
- Classification reports

---

## Exploratory Notebooks

### `exploratory/cape_dataset_analysis.ipynb`
**Purpose**: Comprehensive exploratory data analysis of the CAPE dataset

**What it does**:
- Analyzes malware family and type distributions
- Explores report structure and completeness
- Visualizes behavioral patterns
- Assesses data quality

**When to use**:
- Understanding the dataset before feature extraction
- Identifying data quality issues
- Choosing families for analysis
- Creating visualizations for reports/papers

**Documentation**: [DONE] Has explanatory markdown cells

---

### `exploratory/binary_classification_experiments.ipynb`
**Purpose**: Binary classification experiments (one family vs. all others)

**What it does**:
- Sets up binary classification tasks (target family vs. rest)
- Explores tokenization approaches
- Tests feature extraction on single families
- Validates classification performance

**When to use**:
- Validating feature extraction for a specific family
- Understanding which features best distinguish one family
- Debugging classification issues
- Prototyping new tokenization strategies

**Documentation**: [DONE] Has explanatory markdown cells

---

### `exploratory/multiclass_feature_engineering.ipynb`
**Purpose**: Multi-class classification and advanced feature engineering

**What it does**:
- Tests multi-class classification across all families
- Experiments with different tokenization strategies
- Evaluates various ML models
- Analyzes feature importance across families

**When to use**:
- Comparing different feature extraction approaches
- Testing alternative ML models
- Understanding cross-family classification challenges
- Developing new feature engineering techniques

**Documentation**: [DONE] Has explanatory markdown cells

---

### `exploratory/tokenization_unit_tests.ipynb`
**Purpose**: Unit testing and validation of tokenization functions

**What it does**:
- Tests all tokenization functions on sample reports
- Validates text normalization logic
- Verifies token format and correctness
- Generates LLM-ready feature bundles
- Tests YARA rule generation functions

**When to use**:
- Debugging tokenization issues
- Validating changes to tokenization logic
- Understanding how tokens are generated
- Testing new feature extraction ideas
- Creating test cases for new functions

**Documentation**: [DONE] Fully documented with 12 detailed markdown cells

---

## Documentation

### `documentation/dynamic_analysis_yara_strings.md`
**Purpose**: Notes and research on dynamic analysis features for YARA rules

**Content**:
- Concepts and approaches for behavioral YARA signatures
- Examples of tokens extracted from dynamic analysis
- Best practices for converting behavioral data to rules

---

## Workflow Recommendations

### For New Users:
1. **Read**: [README.md](../README.md) for overall pipeline understanding
2. **Explore**: `cape_dataset_analysis.ipynb` to understand the data
3. **Test**: `tokenization_unit_tests.ipynb` to see how tokenization works
4. **Run**: `full_pipeline.ipynb` to generate rules

### For Researchers/Developers:
1. **Experiment**: Use `binary_classification_experiments.ipynb` or `multiclass_feature_engineering.ipynb`
2. **Validate**: Use `tokenization_unit_tests.ipynb` to test new functions
3. **Iterate**: Modify `full_pipeline.ipynb` with validated improvements
4. **Document**: Add markdown cells explaining your changes

### For Rule Generation:
1. **Configure**: Edit paths in first cell of `full_pipeline.ipynb`
2. **Execute**: Run all cells sequentially
3. **Review**: Check outputs in `../outputs/out_family_pipeline/`
4. **Refine**: Manually review and improve generated YARA rules

---

## Notebook Naming Convention

All notebooks follow descriptive naming that clearly indicates their purpose:
- `full_pipeline.ipynb` - Main production pipeline
- `cape_dataset_analysis.ipynb` - Dataset EDA
- `binary_classification_experiments.ipynb` - Binary classification tests
- `multiclass_feature_engineering.ipynb` - Multi-class experiments
- `tokenization_unit_tests.ipynb` - Function validation

No generic names like "test_1" or "explore_2" - every name tells you what's inside!

---

## Code Preservation

**Important**: All notebooks preserve 100% of original code functionality:
- [NOT DONE] No code logic changes
- [NOT DONE] No algorithm modifications
- [NOT DONE] No parameter changes
- [DONE] Only added markdown documentation
- [DONE] Only renamed files for clarity
- [DONE] Only reorganized folder structure

All original experiments and analyses remain intact and reproducible.
