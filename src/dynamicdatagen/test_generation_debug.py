#!/usr/bin/env python
"""
Direct test of YARA generation pipeline without notebooks.
Run this to diagnose why generation returns empty rule_text.
"""

import sys
from pathlib import Path
import json

dynamicdatagen_root = Path(__file__).parent
if str(dynamicdatagen_root) not in sys.path:
    sys.path.insert(0, str(dynamicdatagen_root))

import pipeline as pl


def test_single_generation():
    """Test generation on a single report."""
    
    print("\n" + "="*80)
    print("YARA GENERATION DEBUG TEST")
    print("="*80)
    
    try:
        print("\n[1] Loading models...")
        loader = pl.get_loader()
        print("    ✓ Models loaded")
    except Exception as e:
        print(f"    ✗ Failed to load models: {e}")
        return
    
    try:
        print("\n[2] Finding reports...")
        reports = sorted(pl.find_reports(pl.DATASET_ROOT))
        print(f"    ✓ Found {len(reports)} reports")
        
        if not reports:
            print("    ✗ No reports found!")
            return
        
        report_path = reports[0]
        print(f"    Using: {report_path.name}")
    except Exception as e:
        print(f"    ✗ Failed to find reports: {e}")
        return
    
    try:
        print("\n[3] Loading report...")
        report_data = pl.load_report(report_path)
        print(f"    ✓ Report loaded ({len(str(report_data))} chars)")
    except Exception as e:
        print(f"    ✗ Failed to load report: {e}")
        return
    
    try:
        print("\n[4] Extracting metadata...")
        metadata = pl.extract_metadata(report_path, report_data)
        print(f"    SHA256: {metadata.sample_sha256}")
        print(f"    Family (CSV): {metadata.family_label}")
        print(f"    ✓ Metadata extracted")
    except Exception as e:
        print(f"    ✗ Failed to extract metadata: {e}")
        return
    
    try:
        print("\n[5] Extracting dynamic features...")
        features = pl.extract_dynamic_features(report_data)
        binary_obs = features.binary_observable
        
        total_indicators = sum(len(v) for v in binary_obs.values())
        print(f"    Total indicators: {total_indicators}")
        for key, vals in binary_obs.items():
            if vals:
                print(f"      {key}: {len(vals)} items")
        print(f"    ✓ Features extracted")
    except Exception as e:
        print(f"    ✗ Failed to extract features: {e}")
        return
    
    try:
        print("\n[6] Predicting family...")
        token_list = [str(k) for k in binary_obs.keys()]
        family_pred = loader.vectorize_and_predict_family(token_list)
        print(f"    Predicted: {family_pred.predicted_family}")
        print(f"    Confidence: {family_pred.confidence:.1%}")
        print(f"    ✓ Family predicted")
    except Exception as e:
        print(f"    ✗ Failed to predict family: {e}")
        import traceback
        traceback.print_exc()
        return
    
    try:
        print("\n[7] Getting family bundle...")
        family_bundle = loader.get_family_bundle(family_pred.predicted_family)
        if family_bundle:
            print(f"    Bundle keys: {list(family_bundle.keys())}")
        else:
            print(f"    Bundle: None")
        print(f"    ✓ Bundle retrieved")
    except Exception as e:
        print(f"    ✗ Failed to get bundle: {e}")
        family_bundle = None
    
    try:
        print("\n[8] Building generation input...")
        gen_input = pl.YARAGenerationInput(
            sample_metadata=metadata,
            family_prediction=family_pred,
            binary_observable_features=binary_obs,
            family_bundle=family_bundle,
        )
        print(f"    ✓ Generation input created")
    except Exception as e:
        print(f"    ✗ Failed to build input: {e}")
        return
    
    try:
        print("\n[9] Generating YARA rule...")
        gen_result = pl.generate_yara_for_sample(gen_input)
        
        print(f"\n    ✓ Generation completed")
        print(f"    is_generation_success: {gen_result.is_generation_success}")
        print(f"    rule_text length: {len(gen_result.rule_text)}")
        print(f"    rule_complexity: {gen_result.rule_complexity}")
        
        if gen_result.generation_error:
            print(f"\n    [ERROR] {gen_result.generation_error}")
        
        if gen_result.validation_error:
            print(f"    [VALIDATION ERROR] {gen_result.validation_error}")
        
        if gen_result.raw_response:
            resp_len = len(gen_result.raw_response)
            print(f"\n    Raw response length: {resp_len} chars")
            if resp_len < 500:
                print(f"    Raw response:\n{gen_result.raw_response}")
            else:
                print(f"    Raw response (first 500 chars):\n{gen_result.raw_response[:500]}...")
        
        if gen_result.prompt_text:
            prompt_len = len(gen_result.prompt_text)
            print(f"\n    Prompt length: {prompt_len} chars")
            if prompt_len < 1000:
                print(f"    Prompt:\n{gen_result.prompt_text}")
            else:
                print(f"    Prompt (first 800 chars):\n{gen_result.prompt_text[:800]}...")
        
        if gen_result.rule_text:
            print(f"\n    === GENERATED RULE ===")
            print(gen_result.rule_text)
            print(f"    === END RULE ===")
        else:
            print(f"\n    [WARNING] Empty rule_text returned!")
        
    except Exception as e:
        print(f"    ✗ Generation failed: {e}")
        import traceback
        traceback.print_exc()
        return
    
    print("\n" + "="*80)
    print("TEST COMPLETE")
    print("="*80)


if __name__ == "__main__":
    test_single_generation()
