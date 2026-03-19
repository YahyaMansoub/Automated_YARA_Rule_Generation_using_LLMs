#!/usr/bin/env python3
"""
Automated YARA Rule Generation - Single Sample Inference

Given a malware sample hash, this script:
1. Locates the corresponding CAPE report
2. Extracts behavioral tokens using the trained pipeline
3. Predicts the malware family
4. Generates YARA rule candidates
5. Outputs LLM-ready feature bundles

Usage:
    python generate_yara_from_hash.py <sha256_hash>
    python generate_yara_from_hash.py <sha256_hash> --output results.json

Example:
    python generate_yara_from_hash.py 05fe1601534d962e745acf8c0c577a2dbf87be8e62ea6672be043605d5906716
"""

import json
import re
import sys
import argparse
from pathlib import Path
from collections import Counter

import numpy as np
import pandas as pd
import joblib

# ============================================================================
# CONFIGURATION - Update paths to match your environment
# ============================================================================

ROOT = Path(r"E:\datasets_ZIP\miniCAPEv2\Public_Avast_CTU_CAPEv2_Dataset_Small")
LABELS_CSV = ROOT / "public_labels.csv"
REPORTS_DIR = ROOT / "public_small_reports"

# Path to trained models (relative to this script or absolute)
MODELS_DIR = Path(__file__).parent.parent / "feature extraction" / "outputs" / "out_family_pipeline"

# ============================================================================
# TOKEN EXTRACTION FUNCTIONS (from training pipeline)
# ============================================================================

HEX_RE = re.compile(r"\b[0-9a-fA-F]{8,}\b")
GUID_RE = re.compile(r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b")
NUM_RE = re.compile(r"\b\d+\b")
SPLIT_CAMEL = re.compile(r"(?<!^)(?=[A-Z])")

def norm_text(s: str) -> str:
    """Normalize text: lowercase, placeholders for hex/guid/numbers"""
    s = str(s).strip().lower().replace("\x00", "")
    s = s.replace("\\", "/")
    s = GUID_RE.sub("<guid>", s)
    s = HEX_RE.sub("<hex>", s)
    s = NUM_RE.sub("<num>", s)
    s = re.sub(r"\s+", " ", s)
    return s

def safe_token(s: str) -> str:
    """Create valid token identifier"""
    return norm_text(s).replace(" ", "_")

def dig(d, path, default=None):
    """Safe nested dictionary access"""
    cur = d
    for p in path:
        if isinstance(cur, dict) and p in cur:
            cur = cur[p]
        else:
            return default
    return cur

def tok_path(p: str, max_dirs: int = 4):
    """Tokenize file path hierarchically"""
    p0 = norm_text(p)
    parts = [x for x in p0.split("/") if x]
    toks = [f"path:{safe_token(p0)}"]
    if parts:
        base = parts[-1]
        toks.append(f"base:{safe_token(base)}")
        if "." in base and not base.startswith("."):
            toks.append(f"ext:{safe_token('.' + base.split('.')[-1])}")
        for d in parts[:-1][-max_dirs:]:
            toks.append(f"dir:{safe_token(d)}")
        if re.match(r"^[a-z]:$", parts[0]):
            toks.append(f"drive:{parts[0]}")
    return toks

def tok_reg(k: str, max_segs: int = 6):
    """Tokenize registry key hierarchically"""
    k0 = norm_text(k).replace("/", "\\")
    segs = [s for s in k0.split("\\") if s]
    toks = []
    if segs:
        toks.append(f"regroot:{safe_token(segs[0])}")
        for s in segs[1:1+max_segs]:
            toks.append(f"regseg:{safe_token(s)}")
        toks.append(f"regfull:{safe_token(k0)}")
    else:
        toks.append(f"regfull:{safe_token(k0)}")
    return toks

def tok_import_fn(name: str):
    """Tokenize PE import function name"""
    n0 = str(name)
    toks = [f"import_fn:{safe_token(n0)}"]
    for part in SPLIT_CAMEL.split(n0.replace("__","_").replace("-","_"))[:12]:
        p = safe_token(part)
        if p:
            toks.append(f"import_sub:{p}")
    return toks

# Allowed argument keys for API calls
ARG_ALLOW = {
    "filepath","path","file","filename","dst","src",
    "regkey","key","subkey","valuename","value","data",
    "command","cmd","application","module","dll",
    "domain","hostname","ip","port","url","uri",
    "process","processname","mutex","service","servicename",
}

def normalize_arg_value(v):
    """Normalize API call argument values"""
    if v is None:
        return None
    if isinstance(v, (int, float, bool)):
        return safe_token(v)
    if isinstance(v, str):
        return safe_token(v)
    if isinstance(v, dict):
        if "value" in v:
            return safe_token(v["value"])
        if "name" in v:
            return safe_token(v["name"])
        return safe_token(str(v))
    if isinstance(v, list):
        if not v:
            return None
        return safe_token(str(v[0]))
    return safe_token(str(v))

def extract_call_event_tokens(call: dict, max_args: int = 6):
    """Extract tokens from a single API call event"""
    toks = []
    api = call.get("api") or call.get("function") or call.get("name")
    if not api:
        return toks

    api_t = f"api:{safe_token(api)}"
    toks.append(api_t)

    # return / status
    ret = call.get("return") or call.get("return_value") or call.get("retval")
    status = call.get("status")
    if status is not None:
        toks.append(f"ret_status:{safe_token(status)}")
    if ret is not None:
        toks.append(f"ret_val:{safe_token(ret)}")

    # arguments
    args = call.get("arguments") or call.get("args") or []
    picked = 0
    if isinstance(args, dict):
        for k, v in args.items():
            if picked >= max_args:
                break
            if k.lower() in ARG_ALLOW:
                vv = normalize_arg_value(v)
                if vv:
                    toks.append(f"arg_{safe_token(k)}:{vv}")
                    picked += 1
    elif isinstance(args, list):
        for a in args:
            if picked >= max_args:
                break
            if isinstance(a, dict):
                k = (a.get("name") or a.get("key") or "").lower()
                v = a.get("value")
                if k and k in ARG_ALLOW:
                    vv = normalize_arg_value(v)
                    if vv:
                        toks.append(f"arg_{safe_token(k)}:{vv}")
                        picked += 1
    return toks

def extract_dynamic_event_tokens(report: dict, max_calls_per_process: int = 4000):
    """Extract tokens from dynamic behavioral events (API calls)"""
    toks = []
    procs = dig(report, ("behavior","processes"), []) or []
    if not isinstance(procs, list) or not procs:
        return toks

    toks.append("SRC:behavior_calls")

    for p in procs:
        calls = p.get("calls") or []
        if not isinstance(calls, list):
            continue
        for call in calls[:max_calls_per_process]:
            toks.extend(extract_call_event_tokens(call))
    return toks

SUSP_REG_KWS = (
    "run","runonce","services","winlogon","shell","policy","policies",
    "firewall","defender","antivirus","security","uac","startup","notify","disable"
)

def filter_tokens(tokens):
    """Filter tokens to reduce noise"""
    out = []
    for t in tokens:
        if t.startswith("regseg:") and not any(k in t for k in SUSP_REG_KWS):
            continue
        if len(t) > 380:
            continue
        out.append(t)
    return out

def extract_summary_static_tokens(report: dict, cap_per_list: int = 2000, max_imports: int = 2000):
    """Extract tokens from behavioral summary and static PE analysis"""
    toks = []
    bs = dig(report, ("behavior","summary"), {}) or {}
    toks.append("SRC:behavior_summary")

    for k in bs.get("keys", [])[:cap_per_list]:
        toks += tok_reg(k)
    for k in bs.get("read_keys", [])[:cap_per_list]:
        toks += [f"read_{x}" for x in tok_reg(k)]
    for k in bs.get("write_keys", [])[:cap_per_list]:
        toks += [f"write_{x}" for x in tok_reg(k)]
    for k in bs.get("delete_keys", [])[:cap_per_list]:
        toks += [f"del_{x}" for x in tok_reg(k)]

    for c in bs.get("executed_commands", [])[:cap_per_list]:
        toks.append(f"cmd:{safe_token(c)}")
        toks += tok_path(c)

    for p in bs.get("files", [])[:cap_per_list]:
        toks += tok_path(p)
    for p in bs.get("read_files", [])[:cap_per_list]:
        toks += [f"read_{x}" for x in tok_path(p)]
    for p in bs.get("write_files", [])[:cap_per_list]:
        toks += [f"write_{x}" for x in tok_path(p)]
    for p in bs.get("delete_files", [])[:cap_per_list]:
        toks += [f"del_{x}" for x in tok_path(p)]

    for s in bs.get("started_services", [])[:cap_per_list]:
        toks.append(f"svc_started:{safe_token(s)}")
    for s in bs.get("created_services", [])[:cap_per_list]:
        toks.append(f"svc_created:{safe_token(s)}")
    for m in bs.get("mutexes", [])[:cap_per_list]:
        toks.append(f"mutex:{safe_token(m)}")

    pe = dig(report, ("static","pe"), {}) or {}
    toks.append("SRC:static_pe")
    for k in ["imphash","timestamp","entrypoint","imported_dll_count","osversion"]:
        v = pe.get(k, None)
        if v is not None:
            toks.append(f"pe_{k}:{safe_token(v)}")

    count = 0
    for imp in (pe.get("imports", []) or []):
        dll = imp.get("dll")
        if dll:
            toks.append(f"import_dll:{safe_token(dll)}")
        for fn in (imp.get("imports", []) or []):
            if count >= max_imports:
                break
            if fn.get("name"):
                toks += tok_import_fn(fn["name"])
            count += 1
        if count >= max_imports:
            break

    return toks

def extract_tokens(report: dict):
    """Master token extraction function"""
    call_toks = extract_dynamic_event_tokens(report)
    base_toks = extract_summary_static_tokens(report)
    toks = call_toks + base_toks
    toks = [t for t in toks if t and not t.startswith("SRC:")]
    return filter_tokens(toks)

# ============================================================================
# YARA RULE GENERATION
# ============================================================================

def yara_escape(s: str) -> str:
    """Escape special characters for YARA syntax"""
    return s.replace("\\", "\\\\").replace('"', '\\"')

def yara_rule_k_of(rule_name: str, tokens, k=8, meta_extra=None):
    """Generate a k-of-n YARA rule from tokens"""
    lines = [
        f"rule {rule_name}",
        "{",
        "  meta:",
        '    author = "auto-pipeline"',
    ]
    
    if meta_extra:
        for key, val in meta_extra.items():
            lines.append(f'    {key} = "{val}"')
    
    lines.append("  strings:")
    
    for i, t in enumerate(tokens):
        lines.append(f'    $s{i} = "{yara_escape(t)}" ascii nocase')
    
    lines += [
        "  condition:",
        f"    {k} of them",
        "}"
    ]
    return "\n".join(lines)

def pick_binary_like_strings(tokens, maxn=25):
    """
    Extract binary-scannable strings (registry paths, file paths, imports).
    These can be used with traditional YARA scanning on PE files.
    """
    BIN_PREFIX_OK = ("regfull:", "path:", "cmd:", "import_dll:", "import_fn:")
    out = []
    for t in tokens:
        if any(t.startswith(p) for p in BIN_PREFIX_OK):
            payload = t.split(":", 1)[1] if ":" in t else t
            if payload not in out and len(payload) >= 6:
                out.append(payload)
        if len(out) >= maxn:
            break
    return out

# ============================================================================
# INFERENCE PIPELINE
# ============================================================================

class YARAGenerator:
    """
    Loads trained models and generates YARA rules for single samples
    """
    
    def __init__(self, models_dir: Path):
        self.models_dir = Path(models_dir)
        self.vectorizer = None
        self.classifier = None
        self.feature_names = None
        self.classes = None
        self.coef = None
        
        self._load_models()
    
    def _load_models(self):
        """Load trained models from disk"""
        print(f"Loading models from: {self.models_dir}")
        
        vec_path = self.models_dir / "count_vectorizer.joblib"
        clf_path = self.models_dir / "logreg_family_model.joblib"
        
        if not vec_path.exists():
            raise FileNotFoundError(f"Vectorizer not found: {vec_path}")
        if not clf_path.exists():
            raise FileNotFoundError(f"Classifier not found: {clf_path}")
        
        self.vectorizer = joblib.load(vec_path)
        self.classifier = joblib.load(clf_path)
        
        self.feature_names = np.array(self.vectorizer.get_feature_names_out())
        self.classes = self.classifier.classes_
        self.coef = self.classifier.coef_
        
        print(f"✓ Loaded vectorizer: {len(self.feature_names)} features")
        print(f"✓ Loaded classifier: {len(self.classes)} families")
    
    def find_report(self, sha256: str, reports_dir: Path, labels_csv: Path = None):
        """
        Find report file for given SHA256 hash
        
        Returns:
            tuple: (report_path, true_family) or (report_path, None)
        """
        sha256 = sha256.lower().strip()
        
        # Try to find in labels CSV if provided
        true_family = None
        if labels_csv and labels_csv.exists():
            try:
                df = pd.read_csv(labels_csv)
                df = df.rename(columns={
                    "classification_family": "family",
                    "classification_type": "ctype",
                })
                df["sha256"] = df["sha256"].astype(str).str.lower()
                match = df[df["sha256"] == sha256]
                if not match.empty:
                    true_family = match.iloc[0]["family"]
            except Exception as e:
                print(f"Warning: Could not load labels CSV: {e}")
        
        # Find report file
        report_path = None
        json_files = list(Path(reports_dir).rglob("*.json"))
        
        for p in json_files:
            if p.stem.lower() == sha256:
                report_path = p
                break
        
        if not report_path:
            raise FileNotFoundError(
                f"No report found for hash: {sha256}\n"
                f"Searched in: {reports_dir}"
            )
        
        return report_path, true_family
    
    def analyze_sample(self, sha256: str, reports_dir: Path, labels_csv: Path = None):
        """
        Complete analysis pipeline for a single sample
        
        Returns:
            dict: Analysis results with predictions and YARA rules
        """
        # Find report
        print(f"\n{'='*70}")
        print(f"Analyzing sample: {sha256}")
        print(f"{'='*70}\n")
        
        report_path, true_family = self.find_report(sha256, reports_dir, labels_csv)
        print(f"✓ Found report: {report_path}")
        if true_family:
            print(f"✓ True family: {true_family}")
        
        # Load and parse report
        try:
            report_json = json.loads(report_path.read_text(encoding="utf-8", errors="ignore"))
        except Exception as e:
            raise ValueError(f"Failed to parse report JSON: {e}")
        
        # Extract tokens
        print(f"\nExtracting behavioral tokens...")
        tokens = extract_tokens(report_json)
        print(f"✓ Extracted {len(tokens)} tokens")
        
        # Create document
        doc = " ".join(tokens)
        
        # Vectorize
        X = self.vectorizer.transform([doc])
        print(f"✓ Vectorized to {X.shape[1]} features ({X.nnz} non-zero)")
        
        # Predict
        pred_family = self.classifier.predict(X)[0]
        pred_proba = self.classifier.predict_proba(X)[0]
        pred_idx = np.where(self.classes == pred_family)[0][0]
        confidence = pred_proba[pred_idx]
        
        print(f"\n{'='*70}")
        print(f"PREDICTION RESULTS")
        print(f"{'='*70}")
        print(f"Predicted Family: {pred_family}")
        print(f"Confidence: {confidence:.2%}")
        if true_family:
            match = "✓ CORRECT" if pred_family == true_family else "✗ INCORRECT"
            print(f"True Family: {true_family} {match}")
        
        # Get top tokens for predicted family
        top_tokens = self._get_top_tokens_for_sample(X, pred_idx, topn=60)
        
        print(f"\n{'='*70}")
        print(f"TOP DISCRIMINATIVE TOKENS (for {pred_family})")
        print(f"{'='*70}")
        for i, (token, weight) in enumerate(top_tokens[:20], 1):
            print(f"{i:2d}. {token:50s} (weight: {weight:.3f})")
        
        # Generate YARA rules
        print(f"\n{'='*70}")
        print(f"GENERATING YARA RULES")
        print(f"{'='*70}\n")
        
        results = {
            "sha256": sha256,
            "report_path": str(report_path),
            "true_family": true_family,
            "predicted_family": pred_family,
            "confidence": float(confidence),
            "top_families": [
                {"family": self.classes[i], "probability": float(pred_proba[i])}
                for i in np.argsort(pred_proba)[-5:][::-1]
            ],
            "token_count": len(tokens),
            "feature_count": int(X.nnz),
            "top_tokens": [{"token": t, "weight": float(w)} for t, w in top_tokens],
            "yara_rules": {}
        }
        
        # 1. Token-based rule (for behavioral scanning)
        rule_tokens = [t for t, w in top_tokens[:40]]
        k_token = max(8, min(15, len(rule_tokens) // 2))
        rule_name_token = f"token_{re.sub(r'[^A-Za-z0-9_]+', '_', pred_family)}_{sha256[:12]}"
        
        token_rule = yara_rule_k_of(
            rule_name_token,
            rule_tokens,
            k=k_token,
            meta_extra={
                "family": pred_family,
                "sha256": sha256,
                "confidence": f"{confidence:.2%}",
                "description": "Token-based rule for behavioral analysis"
            }
        )
        results["yara_rules"]["token_based"] = token_rule
        print("✓ Generated token-based YARA rule")
        print(f"  - {len(rule_tokens)} strings, {k_token}-of-{len(rule_tokens)} condition")
        
        # 2. Binary-like rule (for PE scanning)
        binary_strings = pick_binary_like_strings([t for t, w in top_tokens], maxn=30)
        if binary_strings:
            k_binary = max(3, min(8, len(binary_strings) // 2))
            rule_name_binary = f"binary_{re.sub(r'[^A-Za-z0-9_]+', '_', pred_family)}_{sha256[:12]}"
            
            binary_rule = yara_rule_k_of(
                rule_name_binary,
                binary_strings,
                k=k_binary,
                meta_extra={
                    "family": pred_family,
                    "sha256": sha256,
                    "confidence": f"{confidence:.2%}",
                    "description": "Binary-scannable rule for PE files"
                }
            )
            results["yara_rules"]["binary_scannable"] = binary_rule
            print("✓ Generated binary-scannable YARA rule")
            print(f"  - {len(binary_strings)} strings, {k_binary}-of-{len(binary_strings)} condition")
        
        # 3. LLM-ready bundle
        llm_bundle = {
            "sample_id": sha256,
            "predicted_family": pred_family,
            "confidence": float(confidence),
            "true_family": true_family,
            "top_discriminative_features": [
                {"token": t, "weight": float(w), "type": self._classify_token_type(t)}
                for t, w in top_tokens[:30]
            ],
            "behavioral_summary": self._create_behavioral_summary(top_tokens),
            "suggested_yara_strings": rule_tokens[:25],
            "binary_scannable_strings": binary_strings[:15] if binary_strings else [],
        }
        results["llm_bundle"] = llm_bundle
        print("✓ Generated LLM-ready feature bundle")
        
        return results
    
    def _get_top_tokens_for_sample(self, x_row, class_idx: int, topn=60):
        """Get top tokens present in sample for given class"""
        nz = x_row.indices
        if len(nz) == 0:
            return []
        
        w = self.coef[class_idx, nz]
        order = np.argsort(w)[-topn:][::-1]
        out = [(self.feature_names[nz[i]], w[i]) for i in order if w[i] > 0]
        return out
    
    def _classify_token_type(self, token: str) -> str:
        """Classify token by type for better understanding"""
        if token.startswith("api:"):
            return "API_CALL"
        elif token.startswith("regfull:") or token.startswith("regroot:") or token.startswith("regseg:"):
            return "REGISTRY"
        elif token.startswith("path:") or token.startswith("base:") or token.startswith("ext:"):
            return "FILE_PATH"
        elif token.startswith("import_dll:") or token.startswith("import_fn:"):
            return "PE_IMPORT"
        elif token.startswith("cmd:"):
            return "COMMAND"
        elif token.startswith("mutex:"):
            return "MUTEX"
        elif token.startswith("svc_"):
            return "SERVICE"
        elif token.startswith("pe_"):
            return "PE_METADATA"
        else:
            return "OTHER"
    
    def _create_behavioral_summary(self, top_tokens):
        """Create human-readable behavioral summary from top tokens"""
        summary = {
            "api_calls": [],
            "registry_operations": [],
            "file_operations": [],
            "pe_imports": [],
            "commands": [],
            "persistence_indicators": [],
            "other_iocs": []
        }
        
        persistence_keywords = ["run", "runonce", "startup", "services", "winlogon"]
        
        for token, weight in top_tokens[:40]:
            token_type = self._classify_token_type(token)
            
            if token_type == "API_CALL":
                summary["api_calls"].append(token.split(":", 1)[1])
            elif token_type == "REGISTRY":
                reg_val = token.split(":", 1)[1] if ":" in token else token
                summary["registry_operations"].append(reg_val)
                if any(kw in reg_val.lower() for kw in persistence_keywords):
                    summary["persistence_indicators"].append(reg_val)
            elif token_type == "FILE_PATH":
                summary["file_operations"].append(token.split(":", 1)[1])
            elif token_type == "PE_IMPORT":
                summary["pe_imports"].append(token.split(":", 1)[1])
            elif token_type == "COMMAND":
                summary["commands"].append(token.split(":", 1)[1])
            elif token_type in ["MUTEX", "SERVICE"]:
                summary["other_iocs"].append(token)
        
        # Limit lengths
        for key in summary:
            summary[key] = summary[key][:10]
        
        return summary

# ============================================================================
# MAIN ENTRY POINT
# ============================================================================

def main():
    parser = argparse.ArgumentParser(
        description="Generate YARA rules from malware hash using trained pipeline",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python generate_yara_from_hash.py 05fe1601534d962e745acf8c0c577a2dbf87be8e62ea6672be043605d5906716
  python generate_yara_from_hash.py abc123def --output results.json
  python generate_yara_from_hash.py abc123def --models ./custom_models --no-yara
        """
    )
    
    parser.add_argument(
        "hash",
        help="SHA256 hash of the malware sample"
    )
    
    parser.add_argument(
        "-o", "--output",
        help="Output JSON file for results (default: print to stdout)",
        default=None
    )
    
    parser.add_argument(
        "--models",
        help=f"Path to models directory (default: {MODELS_DIR})",
        default=MODELS_DIR,
        type=Path
    )
    
    parser.add_argument(
        "--reports",
        help=f"Path to reports directory (default: {REPORTS_DIR})",
        default=REPORTS_DIR,
        type=Path
    )
    
    parser.add_argument(
        "--labels",
        help=f"Path to labels CSV (default: {LABELS_CSV})",
        default=LABELS_CSV,
        type=Path
    )
    
    parser.add_argument(
        "--no-yara",
        help="Skip YARA rule generation, only show analysis",
        action="store_true"
    )
    
    parser.add_argument(
        "--show-tokens",
        help="Show all extracted tokens (verbose)",
        action="store_true"
    )
    
    args = parser.parse_args()
    
    try:
        # Initialize generator
        generator = YARAGenerator(args.models)
        
        # Analyze sample
        results = generator.analyze_sample(
            args.hash,
            args.reports,
            args.labels if args.labels.exists() else None
        )
        
        # Display YARA rules
        if not args.no_yara and results["yara_rules"]:
            print(f"\n{'='*70}")
            print(f"GENERATED YARA RULES")
            print(f"{'='*70}\n")
            
            for rule_type, rule_content in results["yara_rules"].items():
                print(f"--- {rule_type.upper().replace('_', ' ')} ---\n")
                print(rule_content)
                print()
        
        # Show tokens if requested
        if args.show_tokens:
            print(f"\n{'='*70}")
            print(f"ALL TOP TOKENS")
            print(f"{'='*70}\n")
            for i, item in enumerate(results["top_tokens"], 1):
                token_type = generator._classify_token_type(item["token"])
                print(f"{i:3d}. [{token_type:15s}] {item['token']:50s} (weight: {item['weight']:.3f})")
        
        # Show behavioral summary
        if results.get("llm_bundle", {}).get("behavioral_summary"):
            summary = results["llm_bundle"]["behavioral_summary"]
            print(f"\n{'='*70}")
            print(f"BEHAVIORAL SUMMARY")
            print(f"{'='*70}\n")
            for category, items in summary.items():
                if items:
                    print(f"{category.upper().replace('_', ' ')}:")
                    for item in items[:5]:
                        print(f"  - {item}")
                    print()
        
        # Save to file if requested
        if args.output:
            output_path = Path(args.output)
            output_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
            print(f"✓ Results saved to: {output_path}")
        
        print(f"\n{'='*70}")
        print(f"ANALYSIS COMPLETE")
        print(f"{'='*70}\n")
        
    except FileNotFoundError as e:
        print(f"\n❌ Error: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
