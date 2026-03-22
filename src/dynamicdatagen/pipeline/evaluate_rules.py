import re
from pathlib import Path
from typing import List, Dict, Any, Optional
from .schemas import GeneratedYARA, EvaluationMetrics
from .config import EXISTING_YARA_FAMILY_BINARYLIKE


def evaluate_rules(rules: List[GeneratedYARA]) -> EvaluationMetrics:
    """Compute evaluation metrics for generated rules."""
    
    total = len(rules)
    valid_count = sum(1 for r in rules if r.is_valid)
    syntax_rate = valid_count / total if total > 0 else 0.0

    complexities = [r.rule_complexity for r in rules if r.rule_complexity > 0]
    avg_complexity = sum(complexities) / len(complexities) if complexities else 0.0

    urls_count = sum(1 for r in rules if _has_string_pattern(r.rule_text, "http"))
    domains_count = sum(
        1 for r in rules if _has_string_pattern(r.rule_text, "[a-z0-9]")
    )
    mutexes_count = sum(1 for r in rules if _has_string_pattern(r.rule_text, "mutex"))
    registry_count = sum(
        1 for r in rules if _has_string_pattern(r.rule_text, "HKEY")
    )

    return EvaluationMetrics(
        total_rules=total,
        valid_syntax=valid_count,
        syntax_validity_rate=syntax_rate,
        avg_rule_complexity=avg_complexity,
        rules_with_urls=urls_count,
        rules_with_domains=domains_count,
        rules_with_mutexes=mutexes_count,
        rules_with_registry=registry_count,
    )


def compare_with_existing_rules(
    generated_rules: List[GeneratedYARA],
    existing_rules_path: Optional[Path] = None,
) -> Dict[str, Any]:
    """Compare generated rules against existing YARA rules."""
    
    if existing_rules_path is None:
        existing_rules_path = EXISTING_YARA_FAMILY_BINARYLIKE

    if not existing_rules_path.exists():
        return {
            "comparison_available": False,
            "reason": f"Existing rules not found at {existing_rules_path}",
        }

    comparison = {
        "comparison_available": True,
        "generated_rule_count": len(generated_rules),
        "string_overlap": [],
        "common_families": [],
    }

    existing_content = existing_rules_path.read_text(encoding="utf-8", errors="ignore")
    existing_strings = _extract_strings_from_yara(existing_content)

    for rule in generated_rules:
        generated_strings = _extract_strings_from_yara(rule.rule_text)
        overlap = set(generated_strings) & set(existing_strings)
        if overlap:
            comparison["string_overlap"].append(
                {
                    "family": rule.predicted_family,
                    "overlap_count": len(overlap),
                    "overlap_samples": list(overlap)[:3],
                }
            )

    return comparison


def _has_string_pattern(rule_text: str, pattern: str) -> bool:
    """Check if rule contains a pattern."""
    return pattern.lower() in rule_text.lower()


def _extract_strings_from_yara(yara_text: str) -> List[str]:
    """Extract string literals from YARA rule."""
    pattern = r'"\s*([^"]+)\s*"'
    matches = re.findall(pattern, yara_text)
    return [m.strip() for m in matches if m.strip()]


def compute_family_specificity(
    family: str, rules: List[GeneratedYARA]
) -> Dict[str, Any]:
    """Compute specificity metrics for a family."""
    
    if not rules:
        return {"family": family, "specificity_score": 0.0}

    total_complexity = sum(r.rule_complexity for r in rules)
    valid_rules = sum(1 for r in rules if r.is_valid)
    avg_indicators = _count_indicators(rules)

    specificity_score = (
        (valid_rules / len(rules) if rules else 0) * 0.5
        + (min(total_complexity / 100, 1.0)) * 0.3
        + (min(avg_indicators / 50, 1.0)) * 0.2
    )

    return {
        "family": family,
        "specificity_score": specificity_score,
        "valid_rules": valid_rules,
        "total_rules": len(rules),
        "avg_indicators": avg_indicators,
    }


def _count_indicators(rules: List[GeneratedYARA]) -> float:
    """Count average indicators per rule."""
    counts = [
        len(re.findall(r'\$[a-zA-Z_][a-zA-Z0-9_]*', r.rule_text)) for r in rules
    ]
    return sum(counts) / len(counts) if counts else 0.0
