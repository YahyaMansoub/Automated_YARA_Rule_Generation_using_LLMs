#!/usr/bin/env python3
"""
Analyze Static Analysis Results
Generate statistics and insights from the collected static analysis data
"""

import json
from pathlib import Path
from collections import Counter, defaultdict

# Directories
SCRIPT_DIR = Path(__file__).parent
RESULTS_DIR = SCRIPT_DIR / "results"


def load_summary():
    """Load the summary file"""
    summary_file = RESULTS_DIR / "summary.json"
    if not summary_file.exists():
        print(f"Error: Summary file not found at {summary_file}")
        return None
    
    with open(summary_file, 'r', encoding='utf-8') as f:
        return json.load(f)


def analyze_results(summary):
    """Analyze and generate insights from results"""
    results = summary.get('results', [])
    
    if not results:
        print("No results to analyze")
        return
    
    print("\n" + "=" * 80)
    print("STATIC ANALYSIS SUMMARY")
    print("=" * 80)
    
    # Basic statistics
    stats = summary.get('statistics', {})
    print(f"\n📊 Processing Statistics:")
    print(f"   Total samples: {stats.get('total', 0)}")
    print(f"   Successfully processed: {stats.get('success', 0)}")
    print(f"   Not found: {stats.get('not_found', 0)}")
    print(f"   Errors: {stats.get('errors', 0)}")
    
    # Filter successful results
    successful = [r for r in results if r.get('sha1')]
    
    if not successful:
        print("\nNo successful results to analyze")
        return
    
    # Malware family distribution
    print(f"\n🦠 Malware Family Distribution (API):")
    families = Counter(r.get('signature') for r in successful if r.get('signature'))
    for family, count in families.most_common(20):
        print(f"   {family}: {count}")
    
    # CSV family distribution
    print(f"\n📋 Malware Family Distribution (CSV):")
    csv_families = Counter(r.get('csv_family') for r in results)
    for family, count in csv_families.most_common(20):
        print(f"   {family}: {count}")
    
    # File types
    print(f"\n📄 File Type Distribution:")
    file_types = Counter(r.get('file_type') for r in successful if r.get('file_type'))
    for ftype, count in file_types.most_common(10):
        print(f"   {ftype}: {count}")
    
    # File formats
    print(f"\n🗂️  File Format Distribution:")
    file_formats = Counter(r.get('file_format') for r in successful if r.get('file_format'))
    for fmt, count in file_formats.most_common(10):
        print(f"   {fmt}: {count}")
    
    # Architecture
    print(f"\n🏗️  Architecture Distribution:")
    architectures = Counter(r.get('file_arch') for r in successful if r.get('file_arch'))
    for arch, count in architectures.most_common():
        print(f"   {arch}: {count}")
    
    # YARA rules
    print(f"\n🔍 YARA Rules Coverage:")
    yara_count = sum(1 for r in successful if r.get('yara_rules'))
    print(f"   Samples with YARA rules: {yara_count}/{len(successful)}")
    
    if yara_count > 0:
        all_yara_rules = []
        for r in successful:
            rules = r.get('yara_rules', [])
            if isinstance(rules, list):
                all_yara_rules.extend(rules)
        
        if all_yara_rules:
            print(f"\n   Top YARA Rules:")
            yara_counter = Counter(all_yara_rules)
            for rule, count in yara_counter.most_common(15):
                print(f"      {rule}: {count}")
    
    # ClamAV detection
    print(f"\n🛡️  ClamAV Detection:")
    clamav_count = sum(1 for r in successful 
                       if r.get('intelligence', {}).get('clamav'))
    print(f"   Samples with ClamAV signatures: {clamav_count}/{len(successful)}")
    
    # Code signing
    print(f"\n✍️  Code Signing:")
    signed_count = sum(1 for r in successful if r.get('code_sign'))
    print(f"   Signed samples: {signed_count}/{len(successful)}")
    
    # Hash availability
    print(f"\n#️⃣  Hash Availability:")
    hash_types = {
        'imphash': sum(1 for r in successful if r.get('imphash')),
        'tlsh': sum(1 for r in successful if r.get('tlsh')),
        'telfhash': sum(1 for r in successful if r.get('telfhash')),
        'gimphash': sum(1 for r in successful if r.get('gimphash')),
        'ssdeep': sum(1 for r in successful if r.get('ssdeep')),
        'dhash_icon': sum(1 for r in successful if r.get('dhash_icon'))
    }
    for hash_type, count in hash_types.items():
        print(f"   {hash_type}: {count}/{len(successful)}")
    
    # Tags analysis
    print(f"\n🏷️  Tag Distribution:")
    all_tags = []
    for r in successful:
        tags = r.get('tags', [])
        if isinstance(tags, list):
            all_tags.extend(tags)
    
    if all_tags:
        tag_counter = Counter(all_tags)
        for tag, count in tag_counter.most_common(20):
            print(f"   {tag}: {count}")
    
    # Reporter statistics
    print(f"\n👤 Reporter Statistics:")
    reporters = Counter(r.get('reporter') for r in successful if r.get('reporter'))
    for reporter, count in reporters.most_common(10):
        print(f"   {reporter}: {count}")
    
    # Download/Upload statistics
    print(f"\n📥 Download/Upload Statistics:")
    total_downloads = sum(int(r.get('downloads', 0)) 
                         for r in successful 
                         if r.get('downloads') and str(r.get('downloads')).isdigit())
    total_uploads = sum(int(r.get('uploads', 0)) 
                       for r in successful 
                       if r.get('uploads') and str(r.get('uploads')).isdigit())
    print(f"   Total downloads: {total_downloads}")
    print(f"   Total uploads: {total_uploads}")
    
    # Year distribution (from first_seen)
    print(f"\n📅 First Seen Year Distribution:")
    years = []
    for r in successful:
        first_seen = r.get('first_seen')
        if first_seen:
            try:
                year = first_seen.split('-')[0]
                years.append(year)
            except:
                pass
    
    if years:
        year_counter = Counter(years)
        for year, count in sorted(year_counter.items()):
            print(f"   {year}: {count}")
    
    print("\n" + "=" * 80)


def export_csv_report():
    """Export a CSV report with key fields"""
    summary = load_summary()
    if not summary:
        return
    
    import csv
    
    output_file = RESULTS_DIR / "static_analysis_report.csv"
    results = summary.get('results', [])
    successful = [r for r in results if r.get('sha1')]
    
    if not successful:
        print("No successful results to export")
        return
    
    fieldnames = [
        'sha256', 'md5', 'sha1', 'file_name', 'file_type', 'file_size',
        'signature', 'tags', 'first_seen', 'last_seen', 'yara_rules',
        'clamav', 'imphash', 'ssdeep', 'reporter', 'csv_family', 'csv_type'
    ]
    
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        
        for result in successful:
            row = {
                'sha256': result.get('sha256', ''),
                'md5': result.get('md5', ''),
                'sha1': result.get('sha1', ''),
                'file_name': result.get('file_name', ''),
                'file_type': result.get('file_type', ''),
                'file_size': result.get('file_size', ''),
                'signature': result.get('signature', ''),
                'tags': '|'.join(result.get('tags', [])) if isinstance(result.get('tags'), list) else '',
                'first_seen': result.get('first_seen', ''),
                'last_seen': result.get('last_seen', ''),
                'yara_rules': '|'.join(result.get('yara_rules', [])) if isinstance(result.get('yara_rules'), list) else '',
                'clamav': result.get('intelligence', {}).get('clamav', '') if isinstance(result.get('intelligence'), dict) else '',
                'imphash': result.get('imphash', ''),
                'ssdeep': result.get('ssdeep', ''),
                'reporter': result.get('reporter', ''),
                'csv_family': result.get('csv_family', ''),
                'csv_type': result.get('csv_type', '')
            }
            writer.writerow(row)
    
    print(f"\n✅ CSV report exported to: {output_file}")


def main():
    """Main execution function"""
    summary = load_summary()
    if not summary:
        return
    
    analyze_results(summary)
    export_csv_report()


if __name__ == "__main__":
    main()
