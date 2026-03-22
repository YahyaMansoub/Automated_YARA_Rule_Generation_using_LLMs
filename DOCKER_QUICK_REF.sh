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
  3. docker-compose build


🚀 RUN MODES
─────────────────────────────────────────────────────────────────────────────

  JUPYTER (Development)      | docker-compose up
                              | Open: http://localhost:8888
                              | ✓ Interactive coding
                              | ✓ Real-time results
  ──────────────────────────────────────────────────────────────────────
  DIRECT SCRIPT             | docker-compose run --rm yara-generator script
                            | ✓ Non-interactive
                            | ✓ Auto-exit
                            | ✓ For CI/CD
  ──────────────────────────────────────────────────────────────────────
  BASH SHELL               | docker-compose run --rm yara-generator bash
                           | ✓ Manual control
                           | ✓ Explore filesystem
                           | ✓ Debug issues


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
  make up                        | Start Jupyter
  make down                      | Stop container
  make shell                     | Bash shell
  make script                    | Run pipeline
  make clean                     | Remove all
  make help                      | Show all commands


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
