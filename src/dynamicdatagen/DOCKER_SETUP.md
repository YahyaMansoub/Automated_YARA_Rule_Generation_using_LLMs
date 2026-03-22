# Dynamic Analysis Pipeline - Docker Setup Guide

## Overview

This guide explains how to run the dynamic analysis YARA generation pipeline inside Docker alongside the existing static pipeline.

---

## Prerequisites Checklist

- [x] Docker & Docker Compose installed
- [ ] GROQ_API_KEY configured in `.env` (project root)
- [ ] CAPE dataset downloaded/available
- [ ] Trained models downloaded/available
- [ ] Read `../QUICK_START.txt` for pipeline overview

---

## Step 1: Configure Docker Volumes

The dynamic pipeline needs access to external datasets and models. Edit `docker-compose.yml` in the project root.

### Find the volumes section (around line 12-24):

```yaml
volumes:
  - ./src:/app/src
  - ./scripts:/app/scripts
  - ./data:/app/data
  - ./outputs:/app/outputs
  - ./research:/app/research
  
  # UNCOMMENT AND MODIFY FOR YOUR PATHS:
  # - E:\datasets_ZIP\miniCAPEv2:/app/data/cape_dataset
  # - E:\out_family_pipeline:/app/data/trained_models
```

### Make it look like (Windows example):

```yaml
volumes:
  - ./src:/app/src
  - ./scripts:/app/scripts
  - ./data:/app/data
  - ./outputs:/app/outputs
  - ./research:/app/research
  - E:\datasets_ZIP\miniCAPEv2:/app/data/cape_dataset
  - E:\out_family_pipeline:/app/data/trained_models
```

### For Linux/Mac:

```yaml
volumes:
  - ./src:/app/src
  - ./scripts:/app/scripts
  - ./data:/app/data
  - ./outputs:/app/outputs
  - ./research:/app/research
  - /mnt/data/cape_dataset:/app/data/cape_dataset
  - /mnt/data/trained_models:/app/data/trained_models
```

---

## Step 2: Understand Path Mapping

After Docker changes, your paths map as follows:

| Outside Docker (Your Computer) | Inside Docker Container |
|--------------------------------|-------------------------|
| `E:\datasets_ZIP\miniCAPEv2` | `/app/data/cape_dataset` |
| `E:\out_family_pipeline` | `/app/data/trained_models` |
| `./outputs` | `/app/outputs` |
| `./src` | `/app/src` |

**Important:** The pipeline's `config.py` automatically uses:
- `CAPE_DATASET_PATH` environment variable → `/app/data/cape_dataset`
- `TRAINED_MODELS_PATH` environment variable → `/app/data/trained_models`

These are already set in `docker-compose.yml`. You just need to map the volumes correctly!

---

## Step 3: Build Docker Image

```bash
cd /path/to/project
docker-compose build
```

This will:
- Download Python 3.11 base image
- Install YARA CLI
- Install Python dependencies (including `joblib` for models)
- Set up environment variables

---

## Step 4: Start Dynamic Pipeline Jupyter

```bash
docker-compose run --rm yara-generator dynamic-notebook
```

Or using Make:
```bash
make dynamic
```

**Output:**
```
...
✓ GROQ_API_KEY loaded
✓ Python environment configured

╔════════════════════════════════════════════════════════════════════════════╗
║              Starting Jupyter for Dynamic Analysis Pipeline                ║
╚════════════════════════════════════════════════════════════════════════════╝

📓 Access Jupyter at: http://localhost:8888
   Navigate to: src/dynamicdatagen/feature\ extraction/notebooks/project/
```

Open **http://localhost:8888** in your browser

---

## Step 5: Run Pipeline Notebooks

Inside Jupyter, navigate to:

```
src/
  dynamicdatagen/
    feature extraction/
      notebooks/
        project/
          ├── 01_reuse_existing_family_pipeline.ipynb
          ├── 02_dynamic_to_yara_generation.ipynb
          └── 03_rule_validation_and_evaluation.ipynb
```

**Run in this order:**

### Notebook 1: Load & Verify Models
- **File:** `01_reuse_existing_family_pipeline.ipynb`
- **What it does:** Loads trained models, finds CAPE reports, tests feature extraction
- **Expected result:** Models load successfully, features extract, family predicted

### Notebook 2: Generate YARA Rules
- **File:** `02_dynamic_to_yara_generation.ipynb`
- **What it does:** Creates YARA rules from CAPE report features using Groq LLM
- **Configuration in notebook:** Change `sample_size = min(5, len(reports))`
- **Expected output:** 
  - `outputs/generated_rules/*.yar` files
  - `outputs/generated_rules/*.json` metadata
  - `outputs/intermediate/*_log.json` processing log

### Notebook 3: Validate & Evaluate
- **File:** `03_rule_validation_and_evaluation.ipynb`
- **What it does:** Validates YARA syntax and computes quality metrics
- **Expected output:**
  - `outputs/evaluation/evaluation_metrics_*.json`
  - `outputs/evaluation/detailed_evaluation_report_*.json`

---

## Troubleshooting

### Problem: "No such file or directory: /app/data/cape_dataset"

**Cause:** Volume not mounted correctly in `docker-compose.yml`

**Solution:**
1. Stop container: `docker-compose down`
2. Edit `docker-compose.yml` - verify mount paths match your drives
3. Test mount: `docker-compose run --rm yara-generator bash`
4. Inside container: `ls -la /app/data/` (should show `cape_dataset`, `trained_models`)

### Problem: Models fail to load

**Error:** `FileNotFoundError: count_vectorizer.joblib`

**Cause:** Trained models path incorrect

**Solution:**
```bash
# Inside container bash:
ls -la /app/data/trained_models/
# Should show: count_vectorizer.joblib, vectorizer.joblib, etc.
```

### Problem: "GROQ_API_KEY not found"

**Cause:** `.env` file missing or incorrect

**Solution:**
```bash
# In project root:
cat .env  # Should show GROQ_API_KEY=gsk_...

# If missing:
cp .env.example .env
# Edit .env with your API key from https://console.groq.com
```

### Problem: Jupyter token required but disabled

**Solution:** Usually not an issue - refresh the page

```bash
# If stuck:
docker-compose down
docker-compose run --rm yara-generator dynamic-notebook
```

---

## Checking Everything Works

### Option 1: Quick Test in Shell

```bash
docker-compose run --rm yara-generator bash
python -c "from pipeline import config; print(f'Dataset: {config.DATASET_ROOT}'); print(f'Models: {config.TRAINED_MODELS_PATH}')"
```

Should output paths on your machine (e.g., `/app/data/cape_dataset`)

### Option 2: Test Model Loading

```bash
docker-compose run --rm yara-generator bash
cd src/dynamicdatagen
python -c "from pipeline import get_loader; loader = get_loader(); print('✓ Models loaded successfully!')"
```

Should print: `✓ Models loaded successfully!`

### Option 3: Full Integration in Jupyter

Run the first notebook cell in `01_reuse_existing_family_pipeline.ipynb` - it validates everything.

---

## Output Files

All generated files go to `./outputs/` on your host machine:

```
outputs/
├── generated_rules/          # Your YARA rule files (.yar)
│   ├── Qakbot_20260322_175628.yar
│   ├── Swisyn_20260322_175628.yar
│   └── *.json               # Metadata for each rule
├── intermediate/            # Processing logs
│   └── dynamic_to_yara_processing_log_20260322_174157.json
└── evaluation/              # Quality metrics
    └── *.json               # Evaluation reports
```

These appear on your host machine automatically due to volume mounting.

---

## Using Both Pipelines

You can run **static** and **dynamic** pipelines independently:

```bash
# Static pipeline (existing)
docker-compose up                    # Jupyter
docker-compose run --rm yara-generator script

# Dynamic pipeline (new)
docker-compose run --rm yara-generator dynamic-notebook
docker-compose run --rm yara-generator bash

# Or using Make:
make up           # Static Jupyter
make dynamic      # Dynamic Jupyter
make shell        # Interactive bash
```

---

## Common Commands Reference

```bash
# Build image
docker-compose build

# Start dynamic pipeline Jupyter
make dynamic
# OR
docker-compose run --rm yara-generator dynamic-notebook

# Interactive bash (to explore/debug)
make shell
# OR
docker-compose run --rm yara-generator bash

# Stop container
docker-compose down

# View logs
docker-compose logs -f

# Clean up (remove containers, images, volumes)
make clean

# Check file mounts
docker-compose run --rm yara-generator bash -c "ls -la /app/data/"
```

---

## Next Steps

1. ✅ Configure `docker-compose.yml` volume mounts
2. ✅ Run: `docker-compose build`
3. ✅ Run: `make dynamic` (or `docker-compose run --rm yara-generator dynamic-notebook`)
4. ✅ Open Jupyter at http://localhost:8888
5. ✅ Navigate to notebooks and run sequentially
6. ✅ Check `./outputs/` for generated rules

Good luck! 🚀

---

## Additional Resources

- **Dynamic Pipeline Details:** `../QUICK_START.txt`
- **Feature Extraction:** `../feature extraction/README.md`
- **Docker General:** `../../DOCKER.md`
- **Pipeline Modules:** `../pipeline/` directory
