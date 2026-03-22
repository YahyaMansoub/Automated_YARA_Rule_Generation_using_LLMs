#!/usr/bin/env python3
"""
YARA Rule Generation Pipeline - Non-Interactive Execution Script

This script allows running the YARA pipeline without Jupyter,
useful for Docker, CI/CD, or batch processing.

Usage:
    python run_pipeline.py
    python run_pipeline.py --help
"""

import subprocess
import sys
from pathlib import Path

def main():
    """Run the YARA pipeline using jupyter nbconvert."""
    
    # Find the notebook
    repo_root = Path(__file__).parent.parent
    notebook_path = repo_root / "src" / "staticdatagen" / "yara_rule_generation_pipeline.ipynb"
    output_dir = repo_root / "outputs" / "notebook_runs"
    
    if not notebook_path.exists():
        print(f"❌ Notebook not found: {notebook_path}")
        sys.exit(1)
    
    # Create output directory
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print("╔════════════════════════════════════════════════════════════════════════════╗")
    print("║              YARA Rule Generation Pipeline - Running                      ║")
    print("╚════════════════════════════════════════════════════════════════════════════╝")
    print()
    print(f"📓 Notebook: {notebook_path}")
    print(f"📁 Output:   {output_dir}")
    print()
    
    # Convert notebook to Python script and execute
    try:
        # Method 1: Use nbconvert (if available)
        result = subprocess.run(
            [
                sys.executable, "-m", "nbconvert",
                "--to", "python",
                "--execute",
                "--ExecutePreprocessor.timeout=600",
                "--output-dir", str(output_dir),
                str(notebook_path)
            ],
            capture_output=False
        )
        
        if result.returncode == 0:
            print()
            print("✅ Pipeline executed successfully!")
            print(f"📊 Results: {output_dir}")
        else:
            print()
            print("❌ Notebook execution failed")
            sys.exit(1)
            
    except Exception as e:
        print(f"❌ Error running pipeline: {e}")
        print()
        print("💡 Alternative: Try running via Jupyter:")
        print(f"   jupyter notebook {notebook_path}")
        sys.exit(1)

if __name__ == "__main__":
    main()
