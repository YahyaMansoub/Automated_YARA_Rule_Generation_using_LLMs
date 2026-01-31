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
├── data/                   # All input and processed data (empty for now)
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
│   ├── analysis/           # Static & dynamic analysis (empty for now)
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

---

## Task Tracking

### ✅ Completed
- [x] Initial repository structure created
- [x] Docker environment setup and tested
