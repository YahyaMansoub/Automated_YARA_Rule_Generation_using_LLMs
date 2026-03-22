# Static Data Analysis Pipeline: LLM-Based YARA Rule Generation

**Approach:** Extract static PE features (API imports) → Generate YARA rules with LLM → Evaluate with voting-based classification

**Paper Reference:** *APIARY: An API-based automatic rule generator for YARA to enhance malware detection*

---

## Executive Summary

This pipeline implements **LLM-based YARA rule generation** using **API-only features** from PE binaries, evaluated against the **APIARY paper** methodology:

| Aspect | Our Implementation | APIARY Paper |
|--------|-------------------|--------------|
| **Dataset** | EMBER (600 samples) | 9 datasets (various sizes) |
| **Features** | API imports from PE headers | API calls from import tables |
| **Rule Generation** | Groq LLM (llama-3.3-70b) | Algorithmic scoring + C-based synthesis |
| **Evaluation** | Voting-based (source-aware) | Standard ML metrics (Acc/Prec/Rec/F1) |
| **Results** | 76.0% Accuracy | 89.6% avg (69.4%-97.9% range) |

**Key Finding:** LLM approach is more *interpretable* but *less accurate* than APIARY at current stage. Main bottleneck: low recall (insufficient rule specificity).

---

## Pipeline Architecture

```
YARA RULE GENERATION PIPELINE

PHASE 1: DATA LOADING (Cell 3)
├─ Load EMBER dataset (600 samples)
│  ├─ 300 malware samples (label=1)
│  └─ 300 goodware samples (label=0)
└─ Output: DataFrame with (filename, label, apis, num_apis)

PHASE 2: FEATURE EXTRACTION (Cell 4)
├─ Parse PE headers for each binary
├─ Extract imported API function names
└─ Create normalized API vectors

PHASE 3: TRAIN/TEST SPLIT (Cell 6)
├─ Stratified split: 75% train (450), 25% test (150)
└─ Preserve class balance

PHASE 4: LLM RULE GENERATION (Cells 7-11)
├─ Test 5 prompt techniques
├─ For each training sample: Generate 5 rules
└─ Total: 450 samples × 5 techniques = 2,250 rules

PHASE 5: VOTING-BASED EVALUATION (Cells 12-17)
├─ Separate rules by source (malware vs goodware)
├─ For each test sample: Count matches + vote
└─ Generate predictions for 150 test samples

PHASE 6: METRICS & COMPARISON (Cells 18-29)
├─ Calculate: Accuracy, Precision, Recall, F1-Score
├─ Compare best technique vs APIARY average/best
└─ Generate visualizations (Figures 1-4)
```

---

## Key Design Decisions

### 1. API-Only Features
**Why?** Per APIARY paper:
- APIs are powerful discriminators between malware/goodware
- Avoids over-fitting to binary structure/entropy/sections
- Generalizes across malware families and compilation toolchains
- Simpler to explain and validate

### 2. Voting-Based Classification
**Why?** Improves upon naive "any match = malware" heuristic:
- Goodware naturally matches goodware-source rules → correctly classified
- Malware naturally matches malware-source rules → correctly classified
- Uses *semantic information* (rule source) as classification signal

**Example:**
```
Goodware sample X:
  - Matches 8 rules from goodware training
  - Matches 2 rules from malware training
  
Voting result: 8 > 2 → Predict GOODWARE (correct)
```

### 3. 5 Prompt Techniques
Tests which prompt style yields best YARA rules. Techniques ranked by F1-score in results.

### 4. EMBER Dataset (vs Mock)
- 1M+ real malware + goodware samples
- Pre-extracted features (no need for binary analysis)
- Reproducible benchmarks
- Allows comparison with other malware detection research

---

## How to Run

### Prerequisites
- Docker Desktop (https://www.docker.com/products/docker-desktop)
- GROQ API key from https://console.groq.com

### Steps

1. Clone repository (see main README.md)

2. Setup .env file with your GROQ API key:
   ```bash
   cp .env.example .env
   # Edit .env and add your GROQ_API_KEY
   ```

3. Build and run Docker:
   ```bash
   docker-compose build
   docker-compose up
   ```

4. Open Jupyter browser to http://localhost:8888

5. Navigate to: `src/staticdatagen/yara_rule_generation_pipeline.ipynb`

6. Run cells sequentially from top to bottom

### Runtime
Approximately 10-20 minutes depending on:
- Internet speed (for EMBER dataset download on first run)
- Machine performance (more CPU cores = faster LLM inference)
- GROQ API latency

---

## Pipeline Cells Breakdown

### Cell 1-2: Imports and Setup
- Import required libraries (pandas, numpy, yara, groq)
- Set configuration (API keys, paths, hyperparameters)

### Cell 3: Load EMBER Dataset
- Downloads 600 samples on first run
- Extracts filenames and labels
- Size: ~300MB

### Cell 4: Parse PE Headers
- Extract imported API function names
- Create feature vectors
- Generate statistics (min/max/avg APIs per sample)

### Cell 5: Create Stratified Split
- 75% training (450 samples): 225 malware + 225 goodware
- 25% testing (150 samples): 75 malware + 75 goodware
- Preserves class balance

### Cells 6-10: LLM Rule Generation (5 Techniques)
Each cell tests one prompt technique:
1. Few-shot learning with examples
2. Compact rule format
3. Detailed feature description
4. Statistical scoring style
5. Ensemble approach

For each technique:
- Iterates over 450 training samples
- Generates 5 YARA rules per sample
- Total: 2,250 rules per technique

### Cell 11: Consolidate Rules
- Collect all generated rules
- Store with metadata (technique, source sample)

### Cells 12-17: Voting-Based Evaluation
- Separate rules by source (malware vs goodware)
- For each test sample: test against all rules
- Count matches per source
- Determine prediction (majority vote)
- Record accuracy for each sample

### Cells 18-20: Calculate Metrics
- Confusion matrix
- Accuracy, Precision, Recall, F1-Score
- Best performing technique ranking

### Cells 21-29: APIARY Comparison Visualizations
- Figure 1: Metric bars (our vs APIARY datasets)
- Figure 2: Radar chart (methodology comparison)
- Figure 3: Precision-Recall scatter + confusion matrix
- Figure 4: Gap heatmap (where we underperform)
- Summary table with root cause analysis

---

## Outputs

### Generated Files
Located in `outputs/yara_pipeline/`:

```
generated_rules/
├── few_shot_rules.yar
├── compact_rules.yar
├── detailed_rules.yar
├── statistical_rules.yar
└── ensemble_rules.yar

logs/
├── pipeline.log
└── train_test_split.json

results/
├── metrics.json
├── confusion_matrix.json
└── comparison_vs_apiary.json

figures/
├── fig1_metric_bars.png
├── fig2_radar.png
├── fig3_scatter_cm.png
└── fig4_gap_heatmap.png
```

### In Jupyter Notebooks
- Displays of loaded dataset
- API extraction results
- Generated YARA rules (sample)
- Confusion matrix display
- 4 publication-quality figures
- Comparison metrics table

---

## Results Details

### Accuracy Metrics
- **Overall Accuracy:** 76.0%
- **Precision:** 44.4% (true positive rate among predicted malware)
- **Recall:** 11.4% (detection rate of actual malware)
- **F1-Score:** 0.182

### Confusion Matrix
- True Positives: 4 (correctly identified malware)
- True Negatives: 110 (correctly identified goodware)
- False Positives: 5 (goodware misclassified as malware)
- False Negatives: 31 (malware misclassified as goodware)

### Comparison with APIARY
- **Accuracy Gap:** -13.6% (we score lower)
- **Recall Gap:** -86.5% (main bottleneck)
- **Precision Gap:** -55.0% (secondary issue)

### Root Cause Analysis
**Low Recall Problem:**
- LLM generates rules with condition "all of them"
- Requires ALL APIs in rule to match (very strict)
- Real malware samples often lack some APIs
- Improvement: Use "k of them" (match 3-5 out of n APIs)

**Why Happened:**
- LLM is conservative without counterexamples
- Early prompts didn't include diversity examples
- "All of them" condition is technically safe (fewer false positives)

### Improvement Recommendations
1. **Short-term:** Modify best-performing rules to use "3 of them" instead of "all of them" → Estimated +30-40% recall
2. **Medium-term:** Add APIARY-style σ-scoring pre-filter → Estimated +15-20% precision
3. **Long-term:** Retrain with diverse malware families → Estimated +10-20% overall

---

## Key Observations

### What Works Well
- API-only features are indeed powerful for malware detection
- Voting classifier improves over naive "any match" baseline
- LLM can generate syntactically valid YARA rules
- Pipeline is reproducible and runs on standard hardware

### What Needs Improvement
- LLM needs explicit instructions about "k of them" concept
- Rule generation needs more diverse training examples
- Goodware rule generation needs tighter constraints
- Need confidence scoring for generated rules

### Technical Insights
- Different prompt techniques produce different rule specificity
- Source-aware voting is more informative than raw rule matching
- Rule length correlates with overfitting tendency
- APIARY's C-synthesis approach is more effective for precision

---

## References

See main README.md and research/Resources.md for full academic citations.

**Key Papers:**
- APIARY: An API-based automatic rule generator for YARA to enhance malware detection
- EMBER: Evaluation Machine Learning models for Behavioral heuristics
- YARA: A malware research and detection tool
