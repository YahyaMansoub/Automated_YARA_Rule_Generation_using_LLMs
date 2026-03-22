from datetime import datetime
from typing import List
from .schemas import GeneratedYARA, YARAGenerationInput
from .groq_client import get_groq_client
from .build_llm_input import build_yara_llm_prompt, build_bulk_yara_llm_prompt


def generate_yara_for_sample(
    generation_input: YARAGenerationInput,
    temperature: float = 0.7,
    max_tokens: int = 2048,
) -> GeneratedYARA:
    """Generate a YARA rule for a single sample.
    
    Raises and reports errors clearly. Does not silently return empty rules.
    """
    
    prompt = build_yara_llm_prompt(generation_input)
    
    try:
        client = get_groq_client()
        rule_text = client.generate(
            prompt=prompt,
            temperature=temperature,
            max_tokens=max_tokens,
        )
    except Exception as e:
        error_msg = str(e)
        return GeneratedYARA(
            rule_text="",
            sample_sha256=generation_input.sample_metadata.sample_sha256,
            predicted_family=generation_input.family_prediction.predicted_family,
            generation_timestamp=datetime.now().isoformat(),
            source_report=generation_input.sample_metadata.report_path,
            is_valid=False,
            is_generation_success=False,
            validation_error=f"Generation failed: {error_msg}",
            generation_error=error_msg,
            prompt_text=prompt,
            raw_response=None,
        )

    rule_text_stripped = rule_text.strip() if rule_text else ""
    
    if not rule_text_stripped:
        return GeneratedYARA(
            rule_text="",
            sample_sha256=generation_input.sample_metadata.sample_sha256,
            predicted_family=generation_input.family_prediction.predicted_family,
            generation_timestamp=datetime.now().isoformat(),
            source_report=generation_input.sample_metadata.report_path,
            is_valid=False,
            is_generation_success=False,
            validation_error="Generation returned empty rule text",
            generation_error="Empty response from LLM",
            prompt_text=prompt,
            raw_response=rule_text,
        )

    return GeneratedYARA(
        rule_text=rule_text_stripped,
        sample_sha256=generation_input.sample_metadata.sample_sha256,
        predicted_family=generation_input.family_prediction.predicted_family,
        generation_timestamp=datetime.now().isoformat(),
        source_report=generation_input.sample_metadata.report_path,
        is_valid=False,
        is_generation_success=True,
        rule_complexity=_estimate_rule_complexity(rule_text_stripped),
        prompt_text=prompt,
        raw_response=rule_text,
    )


def generate_yara_for_family(
    family: str,
    aggregated_features: dict,
    family_bundle: dict = None,
    num_samples: int = 0,
    temperature: float = 0.7,
    max_tokens: int = 2048,
) -> List[GeneratedYARA]:
    """Generate YARA rules for an aggregated family.
    
    Raises and reports errors clearly. Does not silently return empty rules.
    """
    
    prompt = build_bulk_yara_llm_prompt(
        family=family,
        aggregated_features=aggregated_features,
        family_bundle=family_bundle,
        num_samples=num_samples,
    )

    try:
        client = get_groq_client()
        result_text = client.generate(
            prompt=prompt,
            temperature=temperature,
            max_tokens=max_tokens,
        )
    except Exception as e:
        error_msg = str(e)
        return [
            GeneratedYARA(
                rule_text="",
                sample_sha256=None,
                predicted_family=family,
                generation_timestamp=datetime.now().isoformat(),
                source_report="aggregated",
                is_valid=False,
                is_generation_success=False,
                validation_error=f"Generation failed: {error_msg}",
                generation_error=error_msg,
                prompt_text=prompt,
                raw_response=None,
            )
        ]

    if not result_text or not result_text.strip():
        return [
            GeneratedYARA(
                rule_text="",
                sample_sha256=None,
                predicted_family=family,
                generation_timestamp=datetime.now().isoformat(),
                source_report="aggregated",
                is_valid=False,
                is_generation_success=False,
                validation_error="Generation returned empty rule text",
                generation_error="Empty response from LLM",
                prompt_text=prompt,
                raw_response=result_text,
            )
        ]

    rules = _parse_multiple_rules(result_text, family)

    if not rules:
        return [
            GeneratedYARA(
                rule_text="",
                sample_sha256=None,
                predicted_family=family,
                generation_timestamp=datetime.now().isoformat(),
                source_report="aggregated",
                is_valid=False,
                is_generation_success=False,
                validation_error="No valid YARA rules found in response",
                generation_error="Parser found no rules",
                prompt_text=prompt,
                raw_response=result_text,
            )
        ]

    return [
        GeneratedYARA(
            rule_text=rule,
            sample_sha256=None,
            predicted_family=family,
            generation_timestamp=datetime.now().isoformat(),
            source_report="aggregated",
            is_valid=False,
            is_generation_success=True,
            rule_complexity=_estimate_rule_complexity(rule),
            prompt_text=prompt,
            raw_response=result_text,
        )
        for rule in rules
    ]


def _parse_multiple_rules(text: str, family: str) -> List[str]:
    """Parse multiple YARA rules from generated text."""
    rules = []
    lines = text.split("\n")
    current_rule = []
    in_rule = False
    brace_count = 0

    for line in lines:
        stripped = line.strip()

        if stripped.startswith("rule "):
            in_rule = True
            brace_count = 0
            current_rule = [line]
        elif in_rule:
            current_rule.append(line)
            brace_count += line.count("{") - line.count("}")

            if brace_count == 0 and line.strip().endswith("}"):
                rules.append("\n".join(current_rule))
                current_rule = []
                in_rule = False

    # Handle last rule if incomplete
    if current_rule and in_rule:
        rules.append("\n".join(current_rule))

    return [r for r in rules if r.strip()]


def _estimate_rule_complexity(rule_text: str) -> int:
    """Estimate rule complexity based on content."""
    complexity = 0
    complexity += rule_text.count("strings:")
    complexity += rule_text.count("condition:")
    complexity += rule_text.count("}") * 2
    complexity += len([l for l in rule_text.split("\n") if l.strip().startswith("$")])
    return max(1, complexity)
