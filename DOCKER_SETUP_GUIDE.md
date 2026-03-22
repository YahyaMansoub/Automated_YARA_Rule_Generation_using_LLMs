# YARA Pipeline Docker - Complete Setup Guide

## What We've Set Up

You now have a complete Docker environment for your YARA rule generation pipeline:

[DONE] **Updated Dockerfile** with all dependencies (Jupyter, pandas, scikit-learn, groq SDK)  
[DONE] **Updated requirements.txt** with all ML/LLM packages  
[DONE] **Updated docker-compose.yml** with Jupyter port and environment variables  
[DONE] **start.sh script** - intelligent startup that handles multiple modes  
[DONE] **Makefile** - convenient shortcuts for common commands  
[DONE] **DOCKER.md** - comprehensive documentation  
[DONE] **.env.example** - template for configuration  

---

## Files Created/Updated

```
├── Dockerfile                    # [UPDATED] with Jupyter + all deps
├── requirements.txt              # [UPDATED] with ML packages
├── docker-compose.yml            # [UPDATED] with ports + env vars
├── start.sh                       # [NEW] smart startup script
├── Makefile                       # [NEW] convenient commands
├── .env.example                  # [NEW] API key template
├── DOCKER.md                      # [NEW] full Docker guide
├── DOCKER_QUICK_REF.sh           # [NEW] quick reference card
├── scripts/run_pipeline.py       # [NEW] non-interactive runner
└── README.md                      # [UPDATED] with Docker quick start
```

---

## First Time Setup (5 Minutes)

### Step 1: Create .env file

```bash
cp .env.example .env
```

Edit `.env`:
```
GROQ_API_KEY=gsk_your_actual_key_here
```

**Get your API key:**
1. Go to https://console.groq.com
2. Sign up or log in
3. Create new API key
4. Copy into `.env`

### Step 2: Build Docker image

```bash
docker-compose build
```

This downloads Python 3.11 slim, installs dependencies, and builds your image.  
Takes ~5-10 minutes first time.

### Step 3: Start Jupyter

```bash
docker-compose up
```

You'll see:
```
Jupyter notebook is running at: http://127.0.0.1:8888
```

Open that URL in your browser → Jupyter loads

---

## How to Use

### Mode 1: Jupyter Notebook (Default - Best for Development)

```bash
docker-compose up
```

Then:
1. Open http://localhost:8888
2. Navigate to: `src/staticdatagen/yara_rule_generation_pipeline.ipynb`
3. Run cells normally
4. All outputs saved automatically

**Stop:** Press `Ctrl+C` in terminal

---

### Mode 2: Direct Execution (Non-Interactive)

Useful for automation, CI/CD, overnight runs:

```bash
docker-compose run --rm yara-generator script
```

- Runs pipeline once
- Auto-exits when done
- Results in `outputs/`
- No Jupyter needed

---

### Mode 3: Interactive Shell

For debugging or manual exploration:

```bash
docker-compose run --rm yara-generator bash
```

Inside shell, you can:
```bash
ls -la src/
python -c "import yara; print(yara.__version__)"
jupyter notebook --help
pip list
```

Exit with: `exit`

---

## Using Make (Shortcut Commands)

If you have `make` installed:

```bash
make build                # Build image
make up                   # Start Jupyter
make down                 # Stop everything
make shell                # Interactive bash
make script               # Run pipeline directly
make logs                 # View live logs
make clean                # Remove everything and start fresh
make help                 # Show all commands
```

For Windows users without Make, use `docker-compose` commands directly (see DOCKER.md).

---

## Accessing Generated Files

Everything you generate is automatically synced:

```
Docker Container        →  Your Computer
/app/outputs/          →  ./outputs/
/app/src/              →  ./src/
/app/results/          →  ./results/
```

No manual syncing needed! Changes on your computer appear in Docker instantly.

---

## Checking Container Status

### Logs
```bash
docker-compose logs -f
```

### Process status
```bash
docker-compose ps
```

### Resource usage
```bash
docker stats
```

---

## Common Issues & Fixes

### "Port 8888 already in use"
```bash
docker-compose down
docker-compose up
```

### "GROQ_API_KEY not found warning"
- Make sure `.env` exists in project root (same level as docker-compose.yml)
- Has format: `GROQ_API_KEY=gsk_xxxxx`
- Not wrapped in quotes

### "Jupyter refuses connection"
- Try: http://localhost:8888 (not 127.0.0.1)
- Check Windows Firewall isn't blocking port 8888
- Restart Docker Desktop

### Container crashes on startup
```bash
docker-compose build --no-cache
docker-compose up
```

---

## Environment Spec

| Component | Version | Purpose |
|-----------|---------|---------|
| Python | 3.11 slim | Base runtime |
| Jupyter | Latest | Notebook server |
| YARA | Latest | Rule compilation |
| pandas | 2.1.3 | Data processing |
| scikit-learn | 1.3.2 | ML utilities |
| groq | 0.5.0 | LLM API |

---

## Volume Mounts (Live Syncing)

Your files are mounted into container:

```yaml
Host               Container
./src        →    /app/src
./scripts    →    /app/scripts
./outputs    →    /app/outputs
./data       →    /app/data
```

**Edit file on your PC → Changes in container instantly**

---

## Security Notes

- `.env` is in `.gitignore` (API keys won't leak!)
- Container has `PYTHONUNBUFFERED=1` (real-time logs)
- Jupyter token disabled for Docker convenience (not production-safe)

---

## Documentation Files

- **DOCKER.md** - Full Docker guide (50+ sections)
- **DOCKER_QUICK_REF.sh** - Print-friendly reference card
- **docker-compose.yml** - Container configuration
- **Dockerfile** - Image definition
- **start.sh** - Startup logic

---

## Example Workflows

### Workflow 1: Development with Jupyter
```bash
docker-compose up              # Start server
# Open http://localhost:8888
# Edit & run cells
Ctrl+C                         # Stop when done
```

### Workflow 2: Automated Run
```bash
docker-compose run --rm yara-generator script
# Wait for completion
ls outputs/                    # View results
```

### Workflow 3: Debug Issue
```bash
docker-compose run --rm yara-generator bash
# python -c "test code"
# ls -la src/
exit
```

---

## Next Steps

1. [DONE] Setup complete!
2. [BUILD] Build: `docker-compose build`
3. [START] Start: `docker-compose up`
4. [OPEN] Open: http://localhost:8888
5. [RUN] Run notebook cells

---

## Help

- Check DOCKER.md for detailed guide
- Run: `docker-compose logs -f` to see what's happening
- Try: `docker-compose down && docker-compose up` to restart fresh

Happy analyzing!
