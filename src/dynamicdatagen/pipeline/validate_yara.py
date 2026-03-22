import subprocess
import tempfile
from pathlib import Path
from typing import Tuple, Optional
from .schemas import GeneratedYARA


def validate_yara_syntax(yara_rule: GeneratedYARA) -> GeneratedYARA:
    """Validate YARA rule syntax using yara-python or yara CLI."""
    
    if not yara_rule.rule_text or not yara_rule.rule_text.strip():
        yara_rule.is_valid = False
        yara_rule.validation_error = "Empty rule text"
        return yara_rule

    # Try yara-python first
    try:
        import yara
        try:
            yara.compile(source=yara_rule.rule_text)
            yara_rule.is_valid = True
            yara_rule.validation_error = None
            return yara_rule
        except Exception as e:
            yara_rule.is_valid = False
            yara_rule.validation_error = str(e)
            return yara_rule
    except ImportError:
        pass

    # Fall back to yara CLI
    try:
        return _validate_with_cli(yara_rule)
    except Exception as e:
        yara_rule.is_valid = False
        yara_rule.validation_error = f"Validation failed: {str(e)}"
        return yara_rule


def _validate_with_cli(yara_rule: GeneratedYARA) -> GeneratedYARA:
    """Validate using yara command line tool."""
    
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".yar", delete=False, encoding="utf-8"
    ) as f:
        f.write(yara_rule.rule_text)
        temp_path = f.name

    try:
        result = subprocess.run(
            ["yara", "-c", temp_path],
            capture_output=True,
            text=True,
            timeout=10,
        )

        if result.returncode == 0:
            yara_rule.is_valid = True
            yara_rule.validation_error = None
        else:
            yara_rule.is_valid = False
            yara_rule.validation_error = result.stderr or "Syntax error"

    except FileNotFoundError:
        raise RuntimeError("yara CLI not found and yara-python not installed")
    except Exception as e:
        raise RuntimeError(f"CLI validation error: {str(e)}")
    finally:
        Path(temp_path).unlink(missing_ok=True)

    return yara_rule


def validate_batch(rules: list) -> list:
    """Validate a batch of YARA rules."""
    return [validate_yara_syntax(rule) for rule in rules]
