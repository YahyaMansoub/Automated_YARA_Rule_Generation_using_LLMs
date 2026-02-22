# Feature Extraction Pipeline for YARA Rule Generation

## Overview

This directory contains the complete pipeline for extracting features from malware behavioral reports (CAPE sandbox) and generating YARA rules using machine learning and LLM-based approaches.

## Directory Structure

```
feature_extraction/
├── README.md                          # This file
├── notebooks/
│   ├── full_pipeline.ipynb           # ⭐ Main pipeline: feature extraction → ML → YARA generation
│   ├── exploratory/                  # Exploratory analysis notebooks
│   │   ├── cape_dataset_analysis.ipynb              # CAPE dataset exploratory data analysis
│   │   ├── binary_classification_experiments.ipynb  # Binary classification experiments
│   │   ├── multiclass_feature_engineering.ipynb     # Multi-class feature engineering experiments
│   │   └── tokenization_unit_tests.ipynb            # Tokenization function validation tests
│   └── documentation/
│       └── dynamic_analysis_yara_strings.md  # Notes on dynamic analysis features
├── data/                             # Sample data and reports
│   └── report.json                   # Example CAPE report
└── outputs/                          # Generated outputs
    └── out_family_pipeline/          # Pipeline outputs (models, rules, etc.)
```

## Main Pipeline: `full_pipeline.ipynb`

The main pipeline performs the following workflow:

### 1. **Data Loading and Preprocessing**
   - Loads CAPE sandbox reports and malware family labels
   - Filters families with sufficient samples (≥30 by default)
   - Maps SHA256 hashes to JSON report files

### 2. **Feature Extraction from Behavioral Reports**
   - **Dynamic API Call Features**: Extracts API calls, parameters, and return values from behavior logs
   - **Static PE Features**: Extracts PE headers, imports, timestamps, and imphash
   - **File System Operations**: Captures file reads/writes/deletes with path tokenization
   - **Registry Operations**: Extracts registry key accesses with hierarchical tokenization
   - **Network Indicators**: Captures domains, IPs, URLs from behavioral data
   - **Process Behaviors**: Extracts services, mutexes, executed commands

### 3. **Text Normalization**
   - Normalizes hex strings, GUIDs, and numeric values
   - Tokenizes paths, registry keys, and API function names
   - Filters tokens to reduce noise and focus on discriminative features

### 4. **Machine Learning Classification**
   - **Vectorization**: Uses CountVectorizer with binary term frequency
   - **Model**: Logistic Regression with balanced class weights
   - **Features**: Up to 300k binary features extracted from behavioral tokens
   - **Evaluation**: Train/test split with stratification by malware family

### 5. **Family-level Feature Analysis**
   - Identifies top discriminative tokens per malware family using model coefficients
   - Performs clustering using K-Means on dimensionality-reduced features (SVD)
   - Evaluates clustering quality with ARI and NMI metrics

### 6. **Sample-level Feature Extraction**
   - Identifies which discriminative features are present in each sample
   - Ranks features by their contribution to the predicted family

### 7. **YARA Rule Generation**
   - **Family Rules (Token-based)**: Rules using top discriminative tokens per family
   - **Sample Rules**: Rules for individual samples using their top present tokens
   - **Binary-like Rules**: Rules using strings likely to match PE files (paths, registry, imports)
   - All rules use "k-of-n" logic (e.g., "8 of 40 strings must match")

### 8. **Output Artifacts**
   - `docs_index.csv`: Tokenized documents with family labels
   - `logreg_family_model.joblib`: Trained logistic regression classifier
   - `count_vectorizer.joblib`: Fitted vectorizer for token transformation
   - `svd_100.joblib`: Fitted SVD model for dimensionality reduction
   - `kmeans_k.joblib`: Fitted K-Means clustering model
   - `top_tokens_per_family.json`: Top discriminative tokens per family
   - `top_tokens_per_sample.json`: Top tokens present per sample
   - `llm_bundles_family.json`: Structured family data for LLM processing
   - `llm_bundles_samples.json`: Structured sample data for LLM processing
   - `yara_family_tokenlog_rules.yar`: YARA rules per family (token-based)
   - `yara_sample_tokenlog_rules.yar`: YARA rules per sample (token-based)
   - `yara_family_binarylike_rules.yar`: YARA rules per family (binary-scannable strings)

## Key Parameters

- `MIN_SAMPLES_PER_FAMILY`: Minimum samples required per family (default: 30)
- `MAX_REPORTS`: Maximum reports to process (set to None for all)
- `RANDOM_STATE`: Random seed for reproducibility (default: 42)
- `max_features`: Maximum vocabulary size (default: 300,000)
- `min_df`: Minimum document frequency (default: 5)
- `max_df`: Maximum document frequency fraction (default: 0.90)

## Usage

### Prerequisites
```bash
pip install pandas numpy scikit-learn tqdm matplotlib joblib
```

### Running the Pipeline

1. **Configure paths** in the first cell of `full_pipeline.ipynb`:
   ```python
   ROOT = Path(r"path/to/CAPEv2/dataset")
   LABELS_CSV  = ROOT / "public_labels.csv"
   REPORTS_DIR = ROOT / "public_small_reports"
   ```

2. **Execute all cells** in sequence from top to bottom

3. **Outputs** will be saved to `./outputs/out_family_pipeline/`

## Exploratory Notebooks

- **`cape_dataset_analysis.ipynb`**: Comprehensive exploratory data analysis of the CAPE dataset structure, distributions, and data quality
- **`binary_classification_experiments.ipynb`**: Binary classification experiments (one family vs. all others) to validate feature extraction
- **`multiclass_feature_engineering.ipynb`**: Multi-class classification and advanced feature engineering experiments
- **`tokenization_unit_tests.ipynb`**: Unit tests validating tokenization functions on sample reports

## Feature Engineering Approach

The pipeline implements a **token-based representation** inspired by research papers on malware classification:

1. **API Sequence Tokenization**: API calls are converted to tokens including function name, return status, and key parameters
2. **Hierarchical Path Tokenization**: File/registry paths are decomposed into base, extension, directory components
3. **Normalization**: Generic patterns (hex, GUIDs, numbers) are replaced with placeholders
4. **Filtering**: Tokens are filtered to focus on security-relevant patterns (suspicious registry keys, etc.)

This approach bridges behavioral analysis and signature-based detection, enabling YARA rules that capture behavioral patterns.

## Model Performance

The pipeline reports:
- Classification metrics (precision, recall, F1-score) per family
- Confusion matrix for top families
- Clustering quality metrics (ARI, NMI)
- Train/test accuracy

Typical performance on CAPE dataset: **80-95% accuracy** depending on family distinctiveness.

## Generated YARA Rules

Three types of rules are generated:

1. **Token-log rules**: Use normalized behavioral tokens (e.g., `api:ntcreatefile`, `mutex:<hex>`)
2. **Binary-like rules**: Use strings that might appear in PE files (registry paths, imports, file paths)
3. **Sample-specific rules**: Tailored rules for individual malware samples

All rules use **"k of them"** conditions to balance specificity and generalization.

## Notes

- Feature extraction is customized for **CAPE sandbox reports** (JSON format)
- The pipeline is designed for **family-level classification**, not detection
- Generated YARA rules are intended as **starting points** for manual refinement
- Token-based rules may have limited effectiveness on raw binaries; they are best suited for memory dumps or behavior logs

## Future Enhancements

- LLM integration for rule refinement and description generation
- Multi-modal feature fusion (static + dynamic + network)
- Active learning for rare family detection
- Rule validation framework against known malware corpora

## References

See `research/Papers/` for academic papers that informed this methodology.
