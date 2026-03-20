# Static Data Generation & YARA Rule Pipeline

This folder contains the complete pipeline for generating YARA malware detection rules using LLM and static PE analysis.

---

## 📁 Folder Structure

### **Root Files**

#### `.env`
- **Purpose**: Environment configuration file
- **Contains**: API keys, credentials, and configuration settings
- **Usage**: Used by `acquire_samples.py` and other scripts to load credentials securely
- **Note**: Keep private - do NOT commit to git

#### `acquire_samples.py`
- **Purpose**: Standalone script to populate sample folders with malware and goodware binaries
- **Functionality**:
  - Downloads malware samples from MalwareBazaar API
  - Copies goodware samples from Windows System32
  - Creates mock PE files for testing
- **Usage**: `python acquire_samples.py`
- **Output**: Populates `malware_samples/` and `goodware_samples/` folders
- **Status**: Works for goodware; malware API requires authentication

#### `analyzer_walkthrough.ipynb`
- **Purpose**: Tutorial notebook showing static PE analysis techniques
- **Contains**: Step-by-step examples of extracting APIs from PE files
- **Usage**: Reference guide for understanding PE parsing
- **Related to**: `code/static_analysis/analyzer.py`

#### `yara_rule_generation_pipeline.ipynb`
- **Purpose**: Main Jupyter notebook - End-to-end YARA rule generation pipeline
- **Sections** (10 total):
  1. Setup & Dependencies - Initialize environment
  2. Dataset Loading - Load PE files from sample folders
  3. API Extraction - Extract imported APIs from binaries
  4. Dataset Construction - Build labeled dataset (malware=1, goodware=0)
  5. Train/Test Split - 75/25 stratified split (APIARY paper compliant)
  6. LLM YARA Rule Generation - Generate rules from API lists using `vtriple/Llama-3.1-8B-yara`
  7. YARA Rule Validation - Test rules on samples
  8. Evaluation Metrics - Accuracy, Precision, Recall, F1-Score
  9. Results Summary - Final results and comparison
  10. Justifications & Limitations - Future work and caveats
- **Requirements**: GPU/CUDA recommended for LLM inference
- **Output**: Generated rules saved to `results/yara_pipeline/`

---

### 📂 **code/** - Analysis & Processing Code

#### `analyzer.py`
- **Purpose**: Core PE file analysis library
- **Functions**:
  - `extract_apis()` - Extract imported API functions from PE files
  - `parse_pe_headers()` - Parse PE header structure
  - `get_api_statistics()` - Analyze API patterns
- **Usage**: Used by Jupyter notebook cells
- **Input**: Path to `.exe` or `.dll` file
- **Output**: List of imported API function names

#### `fetch_static_analysis.py`
- **Purpose**: Batch processing script for analyzing multiple PE files
- **Functionality**: Processes all samples in `malware_samples/` and `goodware_samples/`
- **Output**: JSON files with API analysis results in `results/`
- **Usage**: `python fetch_static_analysis.py`

#### `cli.py`
- **Purpose**: Command-line interface for the analysis pipeline
- **Commands**: Run static analysis, generate reports
- **Usage**: `python cli.py --help`

#### `results/` (in code/)
- **Purpose**: Output directory for analysis results
- **Contains**: JSON files with per-sample API extraction results
- **Format**: `{hash}.json` - one file per PE sample analyzed
- **Content Example**:
  ```json
  {
    "filename": "malware.exe",
    "apis": ["CreateFileA", "WriteFile", "ReadFile", ...],
    "num_apis": 24,
    "label": 1
  }
  ```

#### `static_analysis/` - Analysis Module
- **init__.py** - Module initialization
- **analyzer.py** - Main analysis functions (duplicate of above)
- **Constants and utilities** for PE analysis

#### `tests/`
- **Purpose**: Unit tests for the analysis code
- **Coverage**: Tests for API extraction, PE parsing, etc.
- **Usage**: `pytest tests/`

---

### 📂 **goodware_samples/** - Benign Binaries

- **Purpose**: Clean, legitimate Windows executables used as negative labels (label=0)
- **Content**: 15-25 sample files (mix of:
  - Real Windows system binaries (notepad.exe, calc.exe, etc.)
  - Mock PE files (minimal valid PE headers for testing)
- **Source**: Windows System32 or procedurally generated
- **Used By**: Dataset construction in `yara_rule_generation_pipeline.ipynb`

---

### 📂 **malware_samples/** - Malicious Binaries

- **Purpose**: Malware samples used as positive labels (label=1)
- **Content**: 10-30 samples of known malware
- **Source**: MalwareBazaar API (requires authentication)
- **Status**: May be empty if API authentication failed
- **Fallback**: Mock PE files generated for testing
- **Used By**: Dataset construction in `yara_rule_generation_pipeline.ipynb`

---

## 🔄 Pipeline Workflow

```
1. Raw PE Files
   ├─ malware_samples/*.exe
   └─ goodware_samples/*.exe
        ↓
2. acquire_samples.py
   (Populate sample folders)
        ↓
3. yara_rule_generation_pipeline.ipynb
   ├─ Extract APIs → API lists
   ├─ Build Dataset → DataFrame
   ├─ Train/Test Split → 75/25
   ├─ LLM Generation → YARA rules
   ├─ Validate Rules → Test on samples
   └─ Evaluate → Metrics
        ↓
4. results/yara_pipeline/
   ├─ generated_malware_rules.yar (YARA rule file)
   ├─ evaluation_metrics.json (Performance scores)
   ├─ predictions.json (Per-sample predictions)
   ├─ train_test_split.json (Split statistics)
   └─ logs/pipeline.log (Execution log)
```

---

## 🎯 Key Files for Your Teammate

**Start Here:**
1. ✅ **yara_rule_generation_pipeline.ipynb** - Main notebook, run this first
2. 📖 **analyzer_walkthrough.ipynb** - Understand PE analysis
3. 🔧 **acquire_samples.py** - How to populate samples

**For Developers:**
- `code/static_analysis/analyzer.py` - Core analysis library
- `code/fetch_static_analysis.py` - Batch processing
- `code/cli.py` - CLI interface

**For Results:**
- `results/yara_pipeline/generated_malware_rules.yar` - Generated rules
- `results/yara_pipeline/evaluation_metrics.json` - Performance scores

---

## 📋 Methodology

### Paper Reference
Inspired by **APIARY** (*API-based automatic rule generator for YARA to enhance malware detection*)

### Approach
1. **Static Analysis**: Extract imported APIs from PE files (no execution required)
2. **Feature Representation**: Create API lists (8-20 APIs per sample)
3. **LLM-Based Generation**: Use `vtriple/Llama-3.1-8B-yara` to generate rules
4. **Evaluation**: Test rules on held-out test set with standard metrics

### Why This Works
- ✅ APIs are explicit indicators of malware behavior
- ✅ Hard to obfuscate without breaking functionality
- ✅ Static analysis is safe (no code execution)
- ✅ LLM-generated rules are human-interpretable

---

## ⚙️ Setup Instructions

### Requirements
```bash
pip install pefile yara-python pandas scikit-learn transformers peft torch
```

### For HuggingFace LLM Access
The main notebook uses `vtriple/Llama-3.1-8B-yara` which requires:
1. HuggingFace account
2. Request access to `meta-llama/Llama-3.1-8B-Instruct`
3. Generate **HF_TOKEN** from https://huggingface.co/settings/tokens
4. Authenticate: `huggingface-cli login` or set `HF_TOKEN` in `.env`

### Run Pipeline
```bash
# Option 1: Jupyter Notebook (Recommended)
jupyter notebook yara_rule_generation_pipeline.ipynb

# Option 2: Acquire samples first
python acquire_samples.py
# Then run notebook cells sequentially
```

---

## 📊 Output Files

All results saved to `results/yara_pipeline/`:

- **generated_malware_rules.yar** - YARA rules (can be used in production)
- **evaluation_metrics.json** - Performance: Accuracy, Precision, Recall, F1
- **predictions.json** - Per-sample predictions
- **train_test_split.json** - Dataset split statistics
- **logs/pipeline.log** - Full execution log

---

## 🚀 Next Steps

1. ✅ Populate `malware_samples/` and `goodware_samples/`
2. ✅ Run `yara_rule_generation_pipeline.ipynb` end-to-end
3. 📊 Evaluate generated rules in `results/yara_pipeline/`
4. 🔄 Iterate: Fine-tune prompts, adjust features, test on new samples
5. 🎯 Deploy: Use generated `.yar` rules in production YARA scanner

---

## ❓ Common Issues

**Issue**: LLM model returns 401 error  
**Solution**: Check HuggingFace token in `.env`, run `huggingface-cli login`

**Issue**: Sample folders empty  
**Solution**: Run `python acquire_samples.py` or copy samples manually

**Issue**: Notebook runs slow  
**Solution**: LLM inference uses GPU. Check CUDA availability or reduce batch size

**Issue**: Out of memory  
**Solution**: Use smaller LLM or reduce number of samples in dataset

---

## 👥 For Questions

Refer to:
- **APIARY Paper**: Original methodology
- **Comments in code**: Inline explanations
- **analyzer_walkthrough.ipynb**: Detailed examples
- **Issues in generated rules**: Check `logs/pipeline.log`

---

**Last Updated**: March 20, 2026  
**Status**: Active Development  
**Maintainer**: Development Team
