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

## Quick Start with Docker 🐳

### Prerequisites
- **Docker Desktop** installed (https://www.docker.com/products/docker-desktop/)
- **Docker Compose** (comes with Docker Desktop)
- **GROQ API key** (free, 5-minute setup at https://console.groq.com)

### What is Docker?
Docker is a **containerization tool** that packages your application with all dependencies in an isolated environment. Think of it as a virtual machine, but lightweight. Benefits:
- ✅ No "works on my machine" problems
- ✅ Jupyter server runs reliably
- ✅ All dependencies pre-installed
- ✅ Your friend can run the exact same setup on their computer

---

## Setup Instructions (Step-by-Step) 📖

### Step 1: Clone the Repository
```bash
git clone <repository-url>
cd Automated_YARA_Rule_Generation_using_LLMs
```

### Step 2: Create Configuration File (.env)
```bash
cp .env.example .env
```

**What this does:** Copies the template file to create your actual configuration.

Open `.env` in your text editor and add your GROQ API key:
```
GROQ_API_KEY=gsk_your_actual_key_here
```

**How to get GROQ API key:**
1. Go to https://console.groq.com
2. Sign up (free, no credit card needed)
3. Go to API Keys section
4. Create new API key
5. Copy the key starting with `gsk_`
6. Paste into `.env`

### Step 3: Build the Docker Image
```bash
docker-compose build
```

**What this does:**
- Downloads Python 3.11 (lightweight version)
- Installs all required packages (jupyter, yara-python, pandas, scikit-learn, groq SDK)
- Creates a Docker image (~2GB)
- Takes 5-10 minutes first time

**Output you'll see:**
```
Building yara-generator
Step 1/15 : FROM python:3.11-slim
...
Successfully built 8f3e4c2a1b2c
```

### Step 4: Start the Pipeline
```bash
docker-compose up
```

**What this does:**
- Starts a container with your configured environment
- Starts Jupyter notebook server inside the container
- Makes it accessible at http://localhost:8888

**Output you'll see:**
```
yara_llm_research  | Jupyter notebook is running at: http://127.0.0.1:8888
yara_llm_research  | Or copy and paste one of these URLs:
yara_llm_research  |     http://127.0.0.1:8888/
```

### Step 5: Access Jupyter in Your Browser
Open your browser and go to:
```
http://localhost:8888
```

You'll see Jupyter file browser. Navigate to:
```
src/staticdatagen/yara_rule_generation_pipeline.ipynb
```

Click to open the notebook and start running cells!

---

## 💡 Understanding How It Works

### Your Computer ↔️ Docker Container (File Sync)

```
YOUR COMPUTER                 DOCKER CONTAINER
┌──────────────────────┐     ┌──────────────────────┐
│  ./src/              │────→│  /app/src/           │
│  ./outputs/          │←────│  /app/outputs/       │
│  ./scripts/          │────→│  /app/scripts/       │
│  ./.env              │────→│  /app/.env           │
└──────────────────────┘     └──────────────────────┘
  (Your Files)               (Container Files)
```

**Key point:** Changes you make on your computer instantly appear in Docker, and files generated in Docker appear on your computer!

### When You Run Cells in Jupyter

```
┌─────────────────────────────────────────┐
│ YOUR JUPYTER NOTEBOOK                   │
│ (Running inside Docker)                 │
├─────────────────────────────────────────┤
│ 1. Load EMBER dataset                   │
│    ↓                                    │
│ 2. Extract APIs                         │
│    ↓                                    │
│ 3. Generate YARA rules (LLM)            │
│    ↓                                    │
│ 4. Evaluate with voting classifier      │
│    ↓                                    │
│ 5. Generate metrics & save to outputs/  │
└─────────────────────────────────────────┘
```

---

## Usage Modes: Choose What Works Best 🎯

### Mode 1: Jupyter (Interactive - Best for Learning/Development)
```bash
docker-compose up
```
- 📓 Jupyter notebook server running
- 🖥️ Access at http://localhost:8888
- ⌨️ Run cells one at a time
- 👀 See results instantly
- 💾 Outputs saved automatically

**When to use:** Development, debugging, experimentation

---

### Mode 2: Direct Script (Non-Interactive - Best for Automation)
```bash
docker-compose run --rm yara-generator script
```
- 🤖 Runs pipeline from start to finish
- ⏱️ Outputs when complete
- 📊 Results in `./outputs/`
- 🚫 No Jupyter interface
- 🔄 Good for CI/CD, overnight runs, batch processing

**When to use:** Running the complete pipeline unattended

---

### Mode 3: Interactive Shell (Best for Debugging)
```bash
docker-compose run --rm yara-generator bash
```
- 🔧 Full control of container
- 📁 Explore filesystem
- 🐍 Run Python commands manually
- 🧪 Test individual components
- 📋 Check logs and outputs

**When to use:** Troubleshooting, exploring, testing  
**Exit with:** Type `exit`

---

## Stopping Docker 🛑

When you're done, stop the container:
```bash
# Press Ctrl+C in the terminal (if using docker-compose up)
# Or in another terminal:
docker-compose down
```

This stops the container and cleans up resources.

---

## Convenient Shortcuts with Make 📋

If you have `make` installed (Mac/Linux users, Windows users can skip):

```bash
make build                # docker-compose build
make up                   # docker-compose up
make down                 # docker-compose down
make shell                # docker-compose run --rm yara-generator bash
make script               # docker-compose run --rm yara-generator script
make logs                 # docker-compose logs -f
make clean                # Remove everything, start fresh
make help                 # Show all commands
```

---

## Checking What's Running 🔍

### View container status
```bash
docker-compose ps
```

### View live logs
```bash
docker-compose logs -f
```

### Check resource usage
```bash
docker stats
```

---

## Troubleshooting 🔧

### Problem: "Port 8888 already in use"
**Cause:** Another application is using port 8888  
**Solution:**
```bash
docker-compose down
docker-compose up
```

Or use a different port:
```bash
docker-compose run -p 8889:8888 yara-generator
```

---

### Problem: "GROQ_API_KEY not found" warning
**Cause:** .env file missing or empty  
**Solution:**
1. Make sure `.env` exists in project root (same directory as docker-compose.yml)
2. Check it contains: `GROQ_API_KEY=gsk_xxxxx` (not empty)
3. Don't wrap in quotes
4. Restart container

---

### Problem: Container won't start / keeps crashing
**Cause:** Docker image build issue  
**Solution:**
```bash
docker-compose build --no-cache
docker-compose up
```

---

### Problem: "Cannot connect to Jupyter at localhost:8888"
**Solutions to try:**
1. Use http://127.0.0.1:8888 instead
2. Wait 10 seconds after `docker-compose up` and refresh
3. Check Windows Firewall (port 8888 might be blocked)
4. Restart Docker Desktop

---

### Problem: Files from Jupyter aren't appearing on my computer
**Cause:** Files saved outside `/app/` directory  
**Solution:** Save files in:
- `/app/outputs/` - Results
- `/app/results/` - Metrics
- `/app/src/` - Source code

These directories are synced with your computer automatically.

---

## What Gets Generated 📊

After running the pipeline, check `./outputs/`:

```
outputs/
├── yara_pipeline/
│   ├── generated_rules/
│   │   ├── few_shot_rules.yar
│   │   ├── compact_rules.yar
│   │   └── ... (other techniques)
│   ├── logs/
│   │   ├── pipeline.log
│   │   └── train_test_split.json
│   └── results/
│       └── metrics.json
```

**Key files:**
- `*.yar` - Generated YARA rules (5 different prompt techniques)
- `metrics.json` - Accuracy, precision, recall, F1-score
- `pipeline.log` - Detailed execution logs

---

## Docker Files Explained 📁

| File | Purpose |
|------|---------|
| `Dockerfile` | Defines the Docker image (Python + dependencies) |
| `docker-compose.yml` | Configuration for running the container (ports, volumes, env vars) |
| `start.sh` | Startup script that decides which mode to run |
| `.env.example` | Template for your API keys (copy to `.env`) |
| `.env` | Your actual configuration (gitignored for security) |
| `requirements.txt` | Python packages to install |

---

## For Your Friend: Copy-Paste Quick Start 👥

Share this with your friend:

```bash
# 1. Clone repo
git clone <your-repo-url>
cd Automated_YARA_Rule_Generation_using_LLMs

# 2. Get GROQ API key from https://console.groq.com (free)

# 3. Setup
cp .env.example .env
# Edit .env: Add your GROQ_API_KEY

# 4. Build
docker-compose build

# 5. Start
docker-compose up

# 6. Open browser
# → http://localhost:8888

# 7. Run notebook cells!
```

That's it! Everything else is handled by Docker.

---

## Additional Resources 📚

- **DOCKER.md** - Comprehensive Docker reference (~200 lines)
- **DOCKER_SETUP_GUIDE.md** - Step-by-step setup guide  
- **DOCKER_QUICK_REF.sh** - Printable quick reference card
- **src/staticdatagen/yara_rule_generation_pipeline.ipynb** - The main pipeline notebook

---

## Environment Specification 🔧

| Component | Version | Purpose |
|-----------|---------|---------|
| Python | 3.11 slim | Base runtime |
| Jupyter | Latest | Notebook interface |
| YARA | Latest | Rule compilation/scanning |
| pandas | 2.1.3 | Data manipulation |
| scikit-learn | 1.3.2 | ML utilities |
| groq | 0.5.0 | LLM API client |
| yara-python | 4.5.0 | Python YARA bindings |

---

## Local Setup (Without Docker)

If you prefer not to use Docker:

```bash
# Requirements
# - Python 3.11+
# - YARA CLI installed
# - pip package manager

pip install -r docker/requirements.txt
export GROQ_API_KEY=your_key_here
jupyter notebook
```

**⚠️ Note:** Docker is recommended for consistency across machines.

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
