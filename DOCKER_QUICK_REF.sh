#!/usr/bin/env bash
# 
# YARA Pipeline - Docker Quick Reference Card
# Print this for your desk! 📋
#

cat << 'EOF'

╔═══════════════════════════════════════════════════════════════════════════╗
║                 YARA PIPELINE - DOCKER QUICK REFERENCE                   ║
╚═══════════════════════════════════════════════════════════════════════════╝

📋 SETUP (First Time Only)
─────────────────────────────────────────────────────────────────────────────
  1. cp .env.example .env
  2. Edit .env → Add GROQ_API_KEY
  3. Edit docker-compose.yml → Uncomment/configure dynamic pipeline volumes
  4. docker-compose build


🚀 RUN MODES
─────────────────────────────────────────────────────────────────────────────

  JUPYTER (Static)           | docker-compose up
                              | Open: http://localhost:8888
  ──────────────────────────────────────────────────────────────────────
  JUPYTER (Dynamic) [NEW]    | docker-compose run --rm yara-generator dynamic-notebook
                              | Open: http://localhost:8888
                              | Navigate: src/dynamicdatagen/.../notebooks/project/
  ──────────────────────────────────────────────────────────────────────
  DIRECT SCRIPT (Static)     | docker-compose run --rm yara-generator script
                            | ✓ Non-interactive
  ──────────────────────────────────────────────────────────────────────
  BASH SHELL                | docker-compose run --rm yara-generator bash
                           | ✓ Manual control, Debug issues


🛑 STOP CONTAINER
─────────────────────────────────────────────────────────────────────────────
  docker-compose down


📊 VIEW LOGS
─────────────────────────────────────────────────────────────────────────────
  docker-compose logs -f


🧹 CLEANUP
─────────────────────────────────────────────────────────────────────────────
  docker-compose down -v         | Stop + remove volumes
  docker system prune            | Clean unused images/containers


🗂️  KEY DIRECTORIES (Inside Container)
─────────────────────────────────────────────────────────────────────────────
  /app/src/staticdatagen/        | Main pipeline code
  /app/outputs/                  | Generated rules & metrics
  /app/src/staticdatagen/ember/  | EMBER dataset


⚡ MAKE COMMANDS (If you have Make installed)
─────────────────────────────────────────────────────────────────────────────
  make build                     | Build image
  make up                        | Start Jupyter (static)
  make dynamic                   | Start Jupyter (dynamic) [NEW]
  make down                      | Stop container
  make shell                     | Bash shell
  make script                    | Run static pipeline
  make clean                     | Remove all
  make help                      | Show all commands


🔧 DYNAMIC PIPELINE SETUP [NEW]
─────────────────────────────────────────────────────────────────────────────
  1. Edit docker-compose.yml (around line 17):
     - Uncomment example volume mappings
     - Replace paths with your CAPE dataset & trained models locations
  
  2. Edit .env → Ensure GROQ_API_KEY is set
  
  3. Run: docker-compose build
  
  4. Start Jupyter:
     make dynamic
     OR
     docker-compose run --rm yara-generator dynamic-notebook
  
  5. Navigate to: src/dynamicdatagen/feature\ extraction/notebooks/project/
  
  6. Run notebooks in order:
     - 01_reuse_existing_family_pipeline.ipynb
     - 02_dynamic_to_yara_generation.ipynb
     - 03_rule_validation_and_evaluation.ipynb
  
  📍 See: src/dynamicdatagen/DOCKER_SETUP.md for detailed guide


🐛 TROUBLESHOOTING
─────────────────────────────────────────────────────────────────────────────

  Port 8888 in use?
  → docker-compose down && docker-compose up

  Container won't start?
  → docker-compose build --no-cache

  API key not loading?
  → Edit .env with GROQ_API_KEY (must be in project root)

  Need shell while Jupyter running?
  → docker-compose exec yara-generator bash


📖 FULL DOCUMENTATION
─────────────────────────────────────────────────────────────────────────────
  See: DOCKER.md


═══════════════════════════════════════════════════════════════════════════

EOF
