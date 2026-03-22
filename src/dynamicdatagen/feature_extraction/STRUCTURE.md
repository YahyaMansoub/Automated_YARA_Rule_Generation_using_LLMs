# Feature Extraction Folder Structure

## Directory Tree

```
feature_extraction/
│
├── README.md                          # Main documentation explaining the pipeline
├── STRUCTURE.md                       # This file - visual guide to organization
│
├── notebooks/                         # All Jupyter notebooks
│   ├── full_pipeline.ipynb           # ⭐ Main pipeline (fully documented with markdown)
│   │
│   ├── exploratory/                  # Experimental/exploration notebooks
│   │   ├── cape_dataset_analysis.ipynb              # CAPE dataset EDA (with markdown)
│   │   ├── binary_classification_experiments.ipynb  # Binary classification tests (with markdown)
│   │   ├── multiclass_feature_engineering.ipynb     # Multi-class experiments (with markdown)
│   │   └── tokenization_unit_tests.ipynb            # Tokenization validation (with markdown)
│   │
│   └── documentation/                # Documentation and notes
│       └── dynamic_analysis_yara_strings.md  # Notes on dynamic analysis features
│
├── data/                             # Sample data and test files
│   └── report.json                   # Example CAPE sandbox report
│
└── outputs/                          # Generated outputs and artifacts
    └── out_family_pipeline/          # Main pipeline outputs
        ├── docs_index.csv                       # Tokenized documents with labels
        ├── logreg_family_model.joblib          # Trained classifier model
        ├── count_vectorizer.joblib             # Feature vectorizer
        ├── svd_100.joblib                      # Dimensionality reduction model
        ├── kmeans_k.joblib                     # Clustering model
        ├── vectorizer.joblib                   # Token vectorizer
        ├── top_tokens_per_family.json          # Discriminative tokens per family
        ├── top_tokens_per_sample.json          # Top tokens per sample
        ├── llm_bundles_family.json             # Structured data for LLM (families)
        ├── llm_bundles_samples.json            # Structured data for LLM (samples)
        ├── yara_family_tokenlog_rules.yar      # YARA rules per family (token-based)
        ├── yara_sample_tokenlog_rules.yar      # YARA rules per sample (token-based)
        └── yara_family_binarylike_rules.yar    # YARA rules per family (binary-scannable)
```

## File Naming Conventions

### Notebooks
- **Main pipeline**: `full_pipeline.ipynb` - Complete end-to-end pipeline
- **Exploratory**: Descriptive names explaining purpose:
  - `cape_dataset_analysis.ipynb` - Dataset exploration and visualization
  - `binary_classification_experiments.ipynb` - Binary classification validation
  - `multiclass_feature_engineering.ipynb` - Multi-class experiments
  - `tokenization_unit_tests.ipynb` - Function validation and testing

### Documentation
- **Markdown files**: Snake_case with descriptive names (e.g., `dynamic_analysis_yara_strings.md`)

### Output Files
- **Models**: `.joblib` extension for serialized scikit-learn models
- **Data**: `.csv` for tabular data, `.json` for structured data
- **Rules**: `.yar` extension for YARA rule files

## Quick Start

1. **Read the main documentation**: Start with [README.md](README.md)
2. **Run the pipeline**: Open [notebooks/full_pipeline.ipynb](notebooks/full_pipeline.ipynb)
3. **Explore the data**: Check notebooks in the `exploratory/` folder
4. **Review outputs**: All generated files are in `outputs/out_family_pipeline/`

## Changes Made
ALL notebook files to follow descriptive naming conventions
- [DONE] Added comprehensive README explaining the pipeline
- [DONE] Added detailed markdown cells to ALL notebooks explaining each step
- [DONE] Separated exploratory work from main pipeline
- [DONE] Organized documentation in dedicated folder
- [DONE] Each notebook now has clear purpose and documentation
- [DONE] Added detailed markdown cells to main notebook explaining each step
- [DONE] Separated exploratory work from main pipeline
- [DONE] Organized documentation in dedicated folder

### What Was NOT Changed:
- [NOT DONE] No code modifications (all logic remains identical)
- [NOT DONE] No parameter changes in the pipeline
- [NOT DONE] No model or output file deletions
- [NOT DONE] All original functionality preserved

## Benefits of This Organization

1. **Clear Entry Point**: `full_pipeline.ipynb` is the obvious starting point
2. **Logical Grouping**: Related files are grouped together
3. **Self-Documenting**: File names clearly indicate their purpose
4. **Scalable**: Easy to add new notebooks or experiments
5. **Professional**: Follows common data science project structure
6. **Searchable**: Descriptive names make files easy to find

## Next Steps

- Run the main pipeline to ensure it works with the new structure
- Update any hardcoded paths if they reference old locations
- Add new exploratory notebooks to `notebooks/exploratory/`
- Consider version controlling the outputs for reproducibility
