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

---

## Task Tracking

### ✅ Completed
- [x] Initial repository structure created
- [x] Docker environment setup and tested
- [x] Static data generation scripts integrated
- [x] MalwareBazaar API fetcher working
