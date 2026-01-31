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
├── docker/                 # Docker environment configuration (empty for now)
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

## Task Tracking

### ✅ Completed
- [x] Initial repository structure created
