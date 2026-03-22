from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any
from datetime import datetime


@dataclass
class DynamicFeatures:
    """Extracted dynamic analysis features from a CAPE report."""
    urls: List[str] = field(default_factory=list)
    domains: List[str] = field(default_factory=list)
    ips: List[str] = field(default_factory=list)
    mutexes: List[str] = field(default_factory=list)
    file_paths: List[str] = field(default_factory=list)
    dropped_files: List[str] = field(default_factory=list)
    registry_keys: List[str] = field(default_factory=list)
    service_names: List[str] = field(default_factory=list)
    command_lines: List[str] = field(default_factory=list)
    process_names: List[str] = field(default_factory=list)
    static_pe_features: List[str] = field(default_factory=list)
    signatures: List[str] = field(default_factory=list)

    @property
    def binary_observable(self) -> Dict[str, List[str]]:
        """Return only features observable in binary static analysis."""
        return {
            "urls": self.urls,
            "domains": self.domains,
            "ips": self.ips,
            "mutexes": self.mutexes,
            "dropped_files": self.dropped_files,
            "registry_keys": self.registry_keys,
            "service_names": self.service_names,
            "static_pe_features": self.static_pe_features,
        }

    @property
    def runtime_only(self) -> Dict[str, List[str]]:
        """Return features that are runtime-only."""
        return {
            "file_paths": self.file_paths,
            "command_lines": self.command_lines,
            "process_names": self.process_names,
        }


@dataclass
class SampleMetadata:
    """Metadata for a CAPE report sample."""
    report_path: str
    sample_sha256: Optional[str] = None
    sample_id: Optional[str] = None
    family_label: Optional[str] = None
    timestamp: Optional[str] = None


@dataclass
class FamilyPrediction:
    """Family prediction from the trained model."""
    predicted_family: str
    confidence: float
    top_families: Dict[str, float] = field(default_factory=dict)


@dataclass
class YARAGenerationInput:
    """Input for YARA generation."""
    sample_metadata: SampleMetadata
    family_prediction: FamilyPrediction
    binary_observable_features: Dict[str, List[str]]
    family_bundle: Optional[Dict[str, Any]] = None
    model_tokens: Optional[Dict[str, List[str]]] = None


@dataclass
class GeneratedYARA:
    """Generated YARA rule."""
    rule_text: str
    sample_sha256: Optional[str]
    predicted_family: str
    generation_timestamp: str
    source_report: str
    is_valid: bool = False
    validation_error: Optional[str] = None
    rule_complexity: int = 0
    raw_response: Optional[str] = None
    prompt_text: Optional[str] = None
    generation_error: Optional[str] = None
    is_generation_success: bool = True


@dataclass
class EvaluationMetrics:
    """Evaluation metrics for generated rules."""
    total_rules: int
    valid_syntax: int
    syntax_validity_rate: float
    avg_rule_complexity: float
    rules_with_urls: int
    rules_with_domains: int
    rules_with_mutexes: int
    rules_with_registry: int
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
