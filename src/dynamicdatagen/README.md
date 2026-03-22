# Dynamic Analysis Pipeline

This directory contains the complete pipeline for generating YARA rules from dynamic malware analysis reports. The pipeline leverages behavioral data from the CAPE sandbox to train machine learning models and uses Large Language Models (LLMs) to refine and generate family-specific YARA rules.

## Core Components

The pipeline is structured into several key components:

- **`feature_extraction/`**: This is the heart of the dynamic analysis pipeline.
  - **`notebooks/`**: Contains Jupyter notebooks for different stages of the pipeline.
    - `01_reuse_existing_family_pipeline.ipynb`: Trains a model on existing malware families.
    - `02_dynamic_to_yara_generation.ipynb`: Generates YARA rules from dynamic analysis reports.
    - `03_rule_validation_and_evaluation.ipynb`: Validates and evaluates the generated YARA rules.
  - **`data/`**: Contains the pre-processed CAPE sandbox reports used for training and inference. No additional downloads are required for these.

- **`pipeline/`**: A Python package containing the core logic for the dynamic pipeline.
  - `extract_dynamic_features.py`: Scripts for extracting features from CAPE reports.
  - `generate_yara.py`: Contains the logic for generating YARA rules using LLMs.
  - `evaluate_rules.py`: Scripts to evaluate the performance of the generated rules.
  - `config.py`: Configuration file for the pipeline.

- **`scripts/`**: Utility scripts for running parts of the pipeline.
  - `generate_yara_from_hash.py`: A script to generate a YARA rule for a single malware sample given its hash.

- **`outputs/`**: Default directory for generated artifacts.
  - `generated_rules/`: Where the final YARA rules (`.yar`) and their JSON metadata are saved.
  - `evaluation/`: Stores results from rule evaluation.

- **`training/`**: Contains notebooks for training the machine learning models used in the pipeline.
  - `training_pipeline.ipynb`: The primary notebook for training the classifiers on behavioral features.
  - `inference_pipeline.ipynb`: A notebook for running inference with the trained models.

## How to Use

### Training the Models

Before generating rules, you can train the machine learning models using the provided notebooks.

1.  **Navigate** to `src/dynamicdatagen/feature_extraction/notebooks/training/`.
2.  **Open** `training_pipeline.ipynb`.
3.  **Run the cells** to train the ML models on the CAPE dataset features. The trained models will be saved and used in the rule generation step.

### Generating YARA Rules

The primary way to run the dynamic analysis pipeline is through the Jupyter notebooks located in `src/dynamicdatagen/feature_extraction/notebooks/project/`.

1.  **Start the Jupyter Environment**: Follow the setup guide in the main project `README.md` to build the Docker container and start the Jupyter server.
2.  **Navigate to the Notebooks**: Once in the Jupyter interface, go to `src/dynamicdatagen/feature_extraction/notebooks/project/`.
3.  **Run the Pipeline**:
    - Open `02_dynamic_to_yara_generation.ipynb`.
    - Follow the steps and run the cells sequentially to see the process of feature extraction, model inference, and YARA rule generation.

### Dataset Information

The dynamic analysis pipeline uses behavioral reports from the **CAPE sandbox**. A pre-processed set of these reports is already included in the `src/dynamicdatagen/feature_extraction/data/` directory.

- **No Downloads Needed**: You do not need to download any additional datasets to run the core dynamic pipeline notebooks. The required data is part of this repository.
- **Running on New Samples**: To generate rules for new malware samples, you would first need to run them through a CAPE sandbox to get a behavioral report in JSON format. You can then place that report in the appropriate data directory for processing.
