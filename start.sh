#!/bin/bash

# =============================================================================
# YARA Rule Generation Pipeline - Docker Startup Script
# =============================================================================

set -e  # Exit on error

echo "╔════════════════════════════════════════════════════════════════════════════╗"
echo "║         YARA Rule Generation Pipeline - Docker Startup                    ║"
echo "╚════════════════════════════════════════════════════════════════════════════╝"

# =============================================================================
# Environment Setup
# =============================================================================

# Load .env file if it exists
if [ -f "/app/.env" ]; then
    echo "✓ Loading environment variables from .env"
    export $(cat /app/.env | grep -v '^#' | xargs)
elif [ -f "/app/../.env" ]; then
    echo "✓ Loading environment variables from project root .env"
    export $(cat /app/../.env | grep -v '^#' | xargs)
fi

# Check for GROQ_API_KEY
if [ -z "$GROQ_API_KEY" ]; then
    echo "⚠️  WARNING: GROQ_API_KEY not found"
    echo "   Set it in: .env file or via -e GROQ_API_KEY=your_key"
    echo "   Pipeline will use mock fallback for YARA rules"
else
    echo "✓ GROQ_API_KEY loaded"
fi

# Check for EMBER dataset
if [ ! -d "/app/src/staticdatagen/ember" ]; then
    echo "⚠️  WARNING: EMBER dataset not found at /app/src/staticdatagen/ember"
    echo "   The pipeline will attempt to load it, but may fail"
fi

# =============================================================================
# Python Environment
# =============================================================================

export PYTHONUNBUFFERED=1
export PYTHONPATH=/app:$PYTHONPATH

echo "✓ Python environment configured"
echo "  PYTHONPATH: $PYTHONPATH"

# =============================================================================
# Startup Mode Selection
# =============================================================================

# Default mode: Jupyter if no argument provided
MODE="${1:-jupyter}"

case "$MODE" in
    
    jupyter|lab)
        echo ""
        echo "╔════════════════════════════════════════════════════════════════════════════╗"
        echo "║                        Starting Jupyter Notebook                          ║"
        echo "╚════════════════════════════════════════════════════════════════════════════╝"
        echo ""
        echo "📓 Access Jupyter at: http://localhost:8888"
        echo "   Token/Password will be shown below"
        echo ""
        
        # Start Jupyter without requiring a token (safer for Docker)
        jupyter notebook \
            --ip=0.0.0.0 \
            --port=8888 \
            --allow-root \
            --no-browser \
            --NotebookApp.token='' \
            --NotebookApp.password='' \
            --notebook-dir=/app \
            --log-level=INFO
        ;;
    
    script)
        echo ""
        echo "╔════════════════════════════════════════════════════════════════════════════╗"
        echo "║                 Running YARA Pipeline (Direct Execution)                  ║"
        echo "╚════════════════════════════════════════════════════════════════════════════╝"
        echo ""
        
        # Execute the pipeline script
        python /app/src/staticdatagen/yara_rule_generation_pipeline.py
        
        echo ""
        echo "✓ Pipeline execution complete"
        echo "  Check /app/outputs/ for generated rules and metrics"
        ;;
    
    bash|shell|interactive)
        echo ""
        echo "╔════════════════════════════════════════════════════════════════════════════╗"
        echo "║                    Interactive Bash Shell                                 ║"
        echo "╚════════════════════════════════════════════════════════════════════════════╝"
        echo ""
        echo "📁 Project structure:"
        echo "   /app/src/staticdatagen/      - Main pipeline & dataset loading"
        echo "   /app/outputs/                - Generated rules & results"
        echo "   /app/src/staticdatagen/ember/ - EMBER dataset (if available)"
        echo ""
        echo "📓 To run Jupyter:  jupyter notebook --ip=0.0.0.0 --allow-root"
        echo "🐍 To run pipeline: python src/staticdatagen/yara_rule_generation_pipeline.py"
        echo ""
        
        /bin/bash
        ;;
    
    *)
        echo ""
        echo "Usage: ./start.sh [MODE]"
        echo ""
        echo "Available modes:"
        echo "  jupyter       - Start Jupyter Notebook server (default)"
        echo "  lab           - Start Jupyter Lab"
        echo "  script        - Run pipeline directly (non-interactive)"
        echo "  bash          - Interactive bash shell"
        echo "  interactive   - Alias for bash"
        echo ""
        echo "Example:"
        echo "  docker-compose up              # Starts with Jupyter (default)"
        echo "  docker-compose run --rm yara-generator script    # Direct execution"
        echo "  docker-compose run --rm yara-generator bash      # Interactive shell"
        echo ""
        exit 1
        ;;
esac
