# Docker Setup for YARA Rule Generation Pipeline

## Quick Start

### 1. Build the Docker Image

```bash
docker-compose build
```

### 2. Run with Jupyter (Default)

```bash
docker-compose up
```

Access Jupyter at: **http://localhost:8888**

---

## Usage Modes

### Mode 1: Jupyter Notebook (Best for Development)

```bash
docker-compose up
```

- Runs Jupyter notebook server inside the container
- Access at `http://localhost:8888` on your host machine
- All project files are mounted, changes reflect immediately
- No token required (disabled for convenience in Docker)

**Inside Jupyter:**
1. Open `yara_rule_generation_pipeline.ipynb`
2. Run cells sequentially
3. View output and metrics in real-time

---

### Mode 2: Direct Script Execution (Non-Interactive)

```bash
docker-compose run --rm yara-generator script
```

- Runs the pipeline one time and exits
- No Jupyter interface
- Results saved to `/app/outputs/`
- Good for batch processing or CI/CD pipelines

---

### Mode 3: Interactive Bash Shell

```bash
docker-compose run --rm yara-generator bash
```

- Manual control in the container
- Explore directories: `ls -la src/*/`
- Run commands manually: `python -m pip list`, `yara --version`, etc.
- Exit with: `exit`

---

## Environment Setup

### 1. Create `.env` File

Copy `.env.example` and add your API keys:

```bash
cp .env.example .env
```

Edit `.env`:
```
GROQ_API_KEY=gsk_your_key_here
```

**Get Groq API Key:**
1. Visit: https://console.groq.com
2. Sign up or log in
3. Create API key
4. Paste in `.env`

### 2. Verify EMBER Dataset (Optional)

The pipeline expects EMBER data at:
```
src/staticdatagen/ember/
├── train_features_0.jsonl
├── train_features_1.jsonl
├── ... (train_features_2 through 5)
├── test_features.jsonl
└── ember_model_2017.txt
```

If not present, pipeline will still attempt to load but may fail gracefully.

---

## Common Commands

### Build & Start Fresh

```bash
docker-compose down
docker-compose build --no-cache
docker-compose up
```

### Stop the Container

```bash
docker-compose down
```

### View Logs

```bash
docker-compose logs -f
```

### Run One-Off Command in Container

```bash
docker-compose run --rm yara-generator python --version
docker-compose run --rm yara-generator pip list
docker-compose run --rm yara-generator yara --version
```

### Access Running Container's Shell

```bash
# While container is running
docker-compose exec yara-generator bash
```

---

## Ports

| Port | Service | Usage |
|------|---------|-------|
| 8888 | Jupyter | Notebook server - http://localhost:8888 |
| 5000 | API | Reserved for future REST API |

---

## Volume Mounts

Your project directories are mounted inside the container:

```
Host Machine              →  Docker Container
./src                     →  /app/src
./scripts                 →  /app/scripts
./data                    →  /app/data
./outputs                 →  /app/outputs
./research                →  /app/research
```

This means:
- [DONE] Edit files on your host, changes appear in container instantly
- [DONE] Generated output files appear in `./outputs/` automatically
- [DONE] No syncing delays

---

## System Requirements

- **Docker**: 20.10+
- **Docker Compose**: 1.29+
- **Disk Space**: ~2GB (image + outputs)
- **RAM**: 2GB minimum (4GB recommended)

---

## Troubleshooting

### "bind: address already in use"

Port 8888 is already in use:

```bash
# Kill existing container
docker-compose down

# Or use different port
docker-compose run -p 8889:8888 yara-generator
```

### "GROQ_API_KEY not found"

The pipeline will work but use mock fallback:

```bash
# Set in terminal before running
export GROQ_API_KEY=your_key
docker-compose up

# Or add to .env file (recommended)
```

### Jupyter Token Issue

If prompted for token but don't know it:

```bash
# Token is disabled in Docker, try refresh page
# If stuck, restart container:
docker-compose restart
```

### Container won't start

```bash
# Check logs
docker-compose logs

# Rebuild from scratch
docker-compose build --no-cache
docker-compose up
```

---

## Dynamic Analysis Pipeline (NEW)

The Docker setup now supports the **dynamic analysis pipeline** for generating YARA rules from CAPE (Cuckoo Automated Analysis Platform) reports.

### Prerequisites

Before running the dynamic pipeline, you need:

1. **CAPE Dataset** - Dynamic analysis reports
   - Location: `E:\datasets_ZIP\miniCAPEv2\Public_Avast_CTU_CAPEv2_Dataset_Small` (Windows)
   - Or modify as needed for your system

2. **Trained Models** - Pre-trained feature extractors and classifiers
   - Location: `E:\out_family_pipeline` (Windows)
   - Required files:
     - `count_vectorizer.joblib`
     - `vectorizer.joblib`
     - `logreg_family_model.joblib`
     - `svd_100.joblib`, `kmeans_k.joblib`
     - `top_tokens_per_family.json`
     - `llm_bundles_family.json`
     - etc.

3. **GROQ API Key** - Already configured in `.env`

### Setup for Docker

Edit `docker-compose.yml` to mount your external datasets:

**Windows Example:**
```yaml
volumes:
  - ./src:/app/src
  - ./scripts:/app/scripts
  - ./data:/app/data
  - ./outputs:/app/outputs
  - ./research:/app/research
  # Add these lines:
  - E:\datasets_ZIP\miniCAPEv2:/app/data/cape_dataset
  - E:\out_family_pipeline:/app/data/trained_models
```

**Linux/Mac Example:**
```yaml
volumes:
  # ... existing volumes ...
  - /mnt/datasets/cape:/app/data/cape_dataset
  - /mnt/datasets/models:/app/data/trained_models
```

### Running Dynamic Pipeline

#### Option 1: Jupyter Notebooks (Recommended for Development)

```bash
docker-compose run --rm yara-generator dynamic-notebook
# Or using Make:
make dynamic
```

Navigate to: `src/dynamicdatagen/feature extraction/notebooks/project/`

**Run notebooks in order:**
1. `01_reuse_existing_family_pipeline.ipynb` - Load & verify models
2. `02_dynamic_to_yara_generation.ipynb` - Generate YARA rules from CAPE reports
3. `03_rule_validation_and_evaluation.ipynb` - Validate & evaluate rules

#### Option 2: Direct Script (if available)

```bash
docker-compose run --rm yara-generator bash
cd src/dynamicdatagen
python -m pipeline.generate_yara  # or your entry point
```

### Output

Generated outputs are automatically saved to:

```
./outputs/
├── generated_rules/
│   ├── *.yar        # Generated YARA rule files
│   └── *.json       # Rule metadata
├── intermediate/
│   └── *_log.json   # Processing logs
└── evaluation/
    └── *.json       # Evaluation metrics
```

### Troubleshooting Dynamic Pipeline

**Models not found:**
```
Error: FileNotFoundError: [Errno 2] No such file or directory: '/app/data/trained_models/...'
```

Solution: Verify volume mounts in `docker-compose.yml` match your actual paths

**Dataset not found:**
```
Error: No reports found at /app/data/cape_dataset
```

Solution: Check `CAPE_DATASET_PATH` in `docker-compose.yml`

**Running without external datasets:**

If you don't have external datasets, use the interactive shell to develop locally:
```bash
docker-compose run --rm yara-generator bash
cd src/dynamicdatagen
python
>>> from pipeline import config
>>> print(config.DATASET_ROOT)
```

Then adjust paths as needed for your environment.

---

## Advanced: Building for Production

For deployment (not for development):

```bash
# Build for specific Python version
docker-compose build --build-arg PYTHON_VERSION=3.12

# Build on Apple Silicon (ARM64)
docker buildx build --platform linux/arm64 -t yara-llm:latest .

# Push to registry
docker tag yara-llm:latest your-registry/yara-llm:latest
docker push your-registry/yara-llm:latest
```

---

## Docker Compose Configuration

See `docker-compose.yml` for:
- Image build context
- Volume mounts
- Port mappings
- Environment variables
- Working directory

---

## Next Steps

1. [DONE] Install Docker & Docker Compose
2. [DONE] Create `.env` with GROQ_API_KEY
3. [DONE] Run: `docker-compose build`
4. [DONE] Run: `docker-compose up`
5. [DONE] Open: http://localhost:8888
6. [DONE] Start your notebook!

Good luck!
