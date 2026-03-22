from typing import Dict, List, Any, Optional
from .schemas import YARAGenerationInput, FamilyPrediction, SampleMetadata


def build_yara_llm_prompt(generation_input: YARAGenerationInput) -> str:
    """Build a structured prompt for YARA rule generation."""
    
    features = generation_input.binary_observable_features
    family = generation_input.family_prediction.predicted_family
    confidence = generation_input.family_prediction.confidence

    # Build feature summary
    feature_summary = _format_features(features)

    # Optional: include family bundle context
    bundle_context = ""
    if generation_input.family_bundle:
        bundle_context = _format_bundle_context(generation_input.family_bundle)

    prompt = f"""You are a YARA rule expert. Generate a file-scanning YARA rule for identifying malware samples based on extracted dynamic analysis indicators.

**Predicted Malware Family:** {family} (confidence: {confidence:.2%})

**Extracted Binary-Observable Indicators:**
{feature_summary}

{bundle_context}

**Instructions:**
1. Generate YARA rule text suitable for static/dynamic binary file scanning
2. Use indicators from the extracted features above
3. Focus on strings, PE imports, registry keys, dropped files, and network artifacts that are observable in the binary
4. Avoid runtime-only or execution-log indicators
5. Include meaningful comment metadata about the rule
6. Ensure the rule compiles correctly
7. The rule name should be descriptive of the family and indicators
8. Make the rule specific enough to catch variants but general enough to avoid false positives

**Required Output Format:**
Provide ONLY the valid YARA rule text, starting with the rule definition and ending cleanly.
Do not include any explanations or comments outside the rule itself."""

    return prompt


def _format_features(features: Dict[str, List[str]]) -> str:
    """Format extracted features for the prompt (max 5 per category)."""
    lines = []

    if features.get("urls"):
        lines.append(f"URLs: {', '.join(features['urls'][:3])}")
    
    if features.get("domains"):
        lines.append(f"Domains: {', '.join(features['domains'][:3])}")
    
    if features.get("ips"):
        lines.append(f"IP Addresses: {', '.join(features['ips'][:3])}")
    
    if features.get("mutexes"):
        lines.append(f"Mutexes: {', '.join(features['mutexes'][:3])}")
    
    if features.get("dropped_files"):
        lines.append(f"Dropped Files: {', '.join(features['dropped_files'][:3])}")
    
    if features.get("registry_keys"):
        lines.append(f"Registry Keys: {', '.join(features['registry_keys'][:3])}")
    
    if features.get("service_names"):
        lines.append(f"Services: {', '.join(features['service_names'][:3])}")
    
    if features.get("static_pe_features"):
        lines.append(f"PE Features: {', '.join(features['static_pe_features'][:3])}")

    return "\n".join(lines) if lines else "No binary-observable indicators extracted."


def _format_bundle_context(bundle: Dict[str, Any]) -> str:
    """Format family bundle context."""
    lines = ["\n**Family-Specific Context (from training data):**"]
    
    if "keywords" in bundle:
        keywords = bundle["keywords"]
        if isinstance(keywords, list):
            lines.append(f"Known keywords: {', '.join(keywords[:5])}")
    
    if "description" in bundle:
        lines.append(f"Description: {bundle['description']}")
    
    if "typical_indicators" in bundle:
        indicators = bundle["typical_indicators"]
        if isinstance(indicators, dict):
            for key, values in indicators.items():
                if isinstance(values, list):
                    lines.append(f"  - {key}: {', '.join(str(v) for v in values[:3])}")

    return "\n".join(lines)


def build_bulk_yara_llm_prompt(
    family: str,
    aggregated_features: Dict[str, List[str]],
    family_bundle: Optional[Dict[str, Any]] = None,
    num_samples: int = 0,
) -> str:
    """Build a prompt for generating YARA rules for an aggregated family."""
    
    feature_summary = _format_features(aggregated_features)

    bundle_context = ""
    if family_bundle:
        bundle_context = _format_bundle_context(family_bundle)

    prompt = f"""You are a YARA rule expert. Generate file-scanning YARA rules for identifying {family} malware based on aggregated dynamic analysis indicators from multiple samples.

**Malware Family:** {family}
**Samples Analyzed:** {num_samples}

**Aggregated Binary-Observable Indicators:**
{feature_summary}

{bundle_context}

**Instructions:**
1. Generate one or more self-consistent YARA rules
2. Use the most distinctive indicators from the aggregated features
3. Each rule should target a specific variant or sub-family if patterns exist
4. Focus on file-observable artifacts
5. Ensure all generated rules compile correctly
6. Use meaningful rule names and add comment metadata

**Output Format:**
Provide only valid YARA rule text. Separate multiple rules with blank lines."""

    return prompt
