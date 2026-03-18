# Automated YARA Rule Generation using LLMs

**Final Project for Introduction to Malware Analysis**

**Students:** KABLY Malak - MANSOUB Yahya  
**Instructor:** LEKSSAYS Ahmed

---

## Project Goal

Automatically generate high-quality YARA rules using a hybrid approach:
- **Static analysis**: PE metadata, imports, strings, section traits, entropy
- **Dynamic analysis**: CAPE sandbox artifacts (mutex, registry, network, files)
- **LLM synthesis**: Generate constrained YARA rules with cross-evidence logic

---

## Repository Structure

```
Automated_YARA_Rule_Generation_using_LLMs/
│
├── data/                   # All input and processed data
│   └── raw/                # Raw malware labels
│       └── public_labels.csv
│
├── docker/                 # Docker environment configuration
│   ├── Dockerfile          # Container definition
│   └── requirements.txt    # Python dependencies
│
├── docker-compose.yml      # Docker orchestration
│
├── outputs/                # Generated artifacts (empty for now)
│
├── scripts/                # Standalone execution scripts (empty for now)
│
├── src/                    # Source code modules
│   ├── feature extraction/ # ML pipeline for YARA rule generation
│   │   ├── notebooks/      # Training and inference pipelines
│   │   │   ├── training_pipeline.ipynb    # Train models on CAPE reports
│   │   │   └── inference_pipeline.ipynb   # Inference on new samples
│   │   ├── outputs/        # Trained models and generated rules
│   │   │   └── out_family_pipeline/
│   │   │       ├── *.joblib              # Trained ML models
│   │   │       ├── yara_*_rules.yar      # Generated YARA rules
│   │   │       └── llm_bundles_*.json    # LLM-ready feature bundles
│   │   └── data/           # Processed datasets
│   ├── scripts/            # Automation scripts
│   │   ├── generate_yara_from_hash.py    # Single-sample inference
│   │   ├── test_inference.py             # Test script
│   │   └── README_INFERENCE.md           # Usage guide
│   ├── staticdatagen/      # Static data generation from MalwareBazaar API
│   │   ├── .env            # API credentials
│   │   ├── fetch_static_analysis.py
│   │   ├── analyze_results.py
│   │   └── results/        # Generated JSON files
│   └── utils/              # Config, logging, helpers (empty for now)
│
├── research/               # Documentation & research notes
│   ├── Resources.md        # Papers, links, references
│   └── What's a YARA Rule.md
│
└── README.md               # This file
```


---

## Testing

### Docker Environment
```bash
# Build and run
docker-compose up --build

# Access container
docker exec -it yara_llm_research bash

# Verify setup
python --version            # ✓ Python 3.11.14
yara --version              # ✓ YARA 4.5.2
python -c "import pefile, yara, jsonlines; print('All packages OK')"  # ✓
```

### Static Data Generation
```bash
# Inside Docker container
python /app/src/staticdatagen/fetch_static_analysis.py

# Analyze results
python /app/src/staticdatagen/analyze_results.py
```

**Logical Schema:**
```
CSV (public_labels.csv) → MalwareBazaar API → JSON (results/)
                            ↓
                    [SHA256 hash query]
                            ↓
                    Static analysis data:
                    - File metadata
                    - PE headers
                    - Imports/Exports
                    - Strings
                    - Signatures
```

### YARA Rule Generation Pipeline

#### 1. Training (training_pipeline.ipynb)
Train ML models on CAPE sandbox reports to learn family-specific patterns:

```bash
# Open Jupyter notebook
jupyter notebook src/feature\ extraction/notebooks/training_pipeline.ipynb

# Or run all cells programmatically
jupyter nbconvert --to notebook --execute training_pipeline.ipynb
```

**Pipeline Steps:**
1. Load CAPE reports + family labels
2. Extract behavioral tokens (API calls, registry, files, PE imports)
3. Vectorize with CountVectorizer (binary TF)
4. Train Logistic Regression classifier
5. Cluster analysis (KMeans + SVD)
6. Generate family/sample YARA rules
7. Create LLM-ready feature bundles

**Outputs:**
- `logreg_family_model.joblib` - Trained classifier
- `count_vectorizer.joblib` - Fitted vectorizer
- `yara_family_tokenlog_rules.yar` - Family rules
- `yara_sample_tokenlog_rules.yar` - Sample-specific rules
- `llm_bundles_*.json` - LLM-ready bundles

#### 2. Inference (generate_yara_from_hash.py)
Generate YARA rules for a single malware sample:

```bash
# Basic usage
python src/scripts/generate_yara_from_hash.py <sha256_hash>

# Save results to JSON
python src/scripts/generate_yara_from_hash.py <sha256_hash> --output results.json

# Show all extracted tokens
python src/scripts/generate_yara_from_hash.py <sha256_hash> --show-tokens

# Custom paths
python src/scripts/generate_yara_from_hash.py <sha256_hash> \
  --models ./custom_models \
  --reports /path/to/reports \
  --labels /path/to/labels.csv
```

**Example:**
```bash
# Analyze a sample from the dataset
python src/scripts/generate_yara_from_hash.py \
  05fe1601534d962e745acf8c0c577a2dbf87be8e62ea6672be043605d5906716
```

**Output:**
- Predicted malware family with confidence score
- Top discriminative behavioral tokens
- Token-based YARA rule (for behavioral analysis)
- Binary-scannable YARA rule (for PE file scanning)
- LLM-ready feature bundle (for rule refinement)

See [src/scripts/README_INFERENCE.md](src/scripts/README_INFERENCE.md) for detailed usage guide.

---

## Task Tracking

### ✅ Completed
- [x] Initial repository structure created
- [x] Docker environment setup and tested
- [x] Static data generation scripts integrated
- [x] MalwareBazaar API fetcher working
- [x] Training pipeline implemented (training_pipeline.ipynb)
- [x] Token extraction from CAPE reports (API calls, registry, files, imports)
- [x] ML classifier trained (Logistic Regression + CountVectorizer)
- [x] YARA rule generation (token-based + binary-scannable)
- [x] Single-sample inference script (generate_yara_from_hash.py)
- [x] LLM-ready feature bundles for rule refinement
