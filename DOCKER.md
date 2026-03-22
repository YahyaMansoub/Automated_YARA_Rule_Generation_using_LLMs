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
