from pathlib import Path
import os
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).parent.parent.parent.parent
DYNAMICDATAGEN_ROOT = PROJECT_ROOT / "src" / "dynamicdatagen"

load_dotenv(PROJECT_ROOT / ".env")

# ============================================================================
# Dataset and model paths
# ============================================================================
# Support environment variables for Docker deployment:
# - CAPE_DATASET_PATH: Path to CAPE dataset (default from .env or hardcoded)
# - TRAINED_MODELS_PATH: Path to trained models (default from .env or hardcoded)
# 
# Priority: Environment Variable > .env > Hardcoded local path

DATASET_ROOT = Path(
    os.getenv(
        "CAPE_DATASET_PATH",
        os.getenv("DATASET_PATH", r"E:\datasets_ZIP\miniCAPEv2\Public_Avast_CTU_CAPEv2_Dataset_Small")
    )
)

TRAINED_MODELS_PATH = Path(
    os.getenv(
        "TRAINED_MODELS_PATH",
        os.getenv("MODELS_PATH", r"E:\out_family_pipeline")
    )
)

# Pipeline output paths
OUTPUT_DIR = DYNAMICDATAGEN_ROOT / "outputs"
GENERATED_RULES_DIR = OUTPUT_DIR / "generated_rules"
INTERMEDIATE_DIR = OUTPUT_DIR / "intermediate"
EVALUATION_DIR = OUTPUT_DIR / "evaluation"

# Existing artifact paths
COUNT_VECTORIZER_PATH = TRAINED_MODELS_PATH / "count_vectorizer.joblib"
FEATURE_VECTORIZER_PATH = TRAINED_MODELS_PATH / "vectorizer.joblib"
FAMILY_MODEL_PATH = TRAINED_MODELS_PATH / "logreg_family_model.joblib"
SVD_PATH = TRAINED_MODELS_PATH / "svd_100.joblib"
KMEANS_PATH = TRAINED_MODELS_PATH / "kmeans_k.joblib"
TOP_TOKENS_FAMILY_PATH = TRAINED_MODELS_PATH / "top_tokens_per_family.json"
TOP_TOKENS_SAMPLES_PATH = TRAINED_MODELS_PATH / "top_tokens_per_sample.json"
LLM_BUNDLES_FAMILY_PATH = TRAINED_MODELS_PATH / "llm_bundles_family.json"
LLM_BUNDLES_SAMPLES_PATH = TRAINED_MODELS_PATH / "llm_bundles_samples.json"
EXISTING_YARA_FAMILY_BINARYLIKE = TRAINED_MODELS_PATH / "yara_family_binarylike_rules.yar"
DOCS_INDEX_PATH = TRAINED_MODELS_PATH / "docs_index.csv"

# Groq API
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = "mixtral-8x7b-32768"

# Feature extraction config
BINARY_OBSERVABLE_CATEGORIES = {
    "urls",
    "domains",
    "ips",
    "mutexes",
    "dropped_files",
    "registry_keys",
    "service_names",
    "static_pe_features",
}

RUNTIME_ONLY_CATEGORIES = {
    "file_paths",
    "command_lines",
    "process_names",
}

# Report loading config
REPORT_SEARCH_PATTERNS = ["*.json", "*.JSON"]
