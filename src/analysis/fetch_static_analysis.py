#!/usr/bin/env python3
"""
MalwareBazaar Static Analysis Fetcher (Optimized)
Queries the MalwareBazaar API for static analysis information of malware samples
Uses concurrent requests for faster processing
"""


import requests
import json
import csv
import time
import os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from threading import Lock
import sys
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))


# API Configuration
API_URL = os.environ.get("API_URL", "https://mb-api.abuse.ch/api/v1/")
AUTH_KEY = os.environ.get("AUTH_KEY", "")
MAX_WORKERS = 10  # Number of concurrent requests (adjust based on API limits)
REQUEST_DELAY = 0.1  # Delay between requests in seconds (reduced for concurrent processing)
SAVE_INTERVAL = 100  # Save summary every N samples

# File paths
SCRIPT_DIR = Path(__file__).parent
PROJECT_ROOT = SCRIPT_DIR.parent.parent
CSV_FILE = PROJECT_ROOT / "data" / "raw" / "public_labels.csv"
OUTPUT_DIR = SCRIPT_DIR / "results"

# Create output directory if it doesn't exist
OUTPUT_DIR.mkdir(exist_ok=True)

# Thread-safe statistics
stats_lock = Lock()
print_lock = Lock()


def query_malware_info(sha256_hash):
    """
    Query MalwareBazaar API for malware information by SHA256 hash
    
    Args:
        sha256_hash (str): SHA256 hash of the malware sample
        
    Returns:
        dict: API response data or None if request fails
    """
    headers = {'Auth-Key': AUTH_KEY}
    data = {
        'query': 'get_info',
        'hash': sha256_hash
    }
    
    try:
        response = requests.post(API_URL, data=data, headers=headers, timeout=30)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return None


def extract_static_analysis(api_response, csv_data):
    """
    Extract relevant static analysis information from API response
    
    Args:
        api_response (dict): API response from MalwareBazaar
        csv_data (dict): Original data from CSV file
        
    Returns:
        dict: Extracted static analysis information
    """
    if not api_response or api_response.get('query_status') != 'ok':
        return {
            'sha256': csv_data['sha256'],
            'status': api_response.get('query_status', 'error') if api_response else 'connection_error',
            'csv_family': csv_data['classification_family'],
            'csv_type': csv_data['classification_type'],
            'csv_date': csv_data['date']
        }
    
    # Get the first data entry (should be only one for hash query)
    malware_data = api_response.get('data', [{}])[0]
    
    # Extract static analysis fields
    static_info = {
        'sha256': malware_data.get('sha256_hash', csv_data['sha256']),
        'sha1': malware_data.get('sha1_hash'),
        'md5': malware_data.get('md5_hash'),
        'sha3_384': malware_data.get('sha3_384_hash'),
        
        # File information
        'file_name': malware_data.get('file_name'),
        'file_size': malware_data.get('file_size'),
        'file_type': malware_data.get('file_type'),
        'file_type_mime': malware_data.get('file_type_mime'),
        'file_format': malware_data.get('file_format'),
        'file_arch': malware_data.get('file_arch'),
        
        # Timestamps
        'first_seen': malware_data.get('first_seen'),
        'last_seen': malware_data.get('last_seen'),
        
        # Signature and classification
        'signature': malware_data.get('signature'),
        'tags': malware_data.get('tags', []),
        
        # Hashes and identifiers
        'imphash': malware_data.get('imphash'),
        'tlsh': malware_data.get('tlsh'),
        'telfhash': malware_data.get('telfhash'),
        'gimphash': malware_data.get('gimphash'),
        'ssdeep': malware_data.get('ssdeep'),
        'dhash_icon': malware_data.get('dhash_icon'),
        'magika': malware_data.get('magika'),
        'trid': malware_data.get('trid'),
        
        # Code signing information
        'code_sign': malware_data.get('code_sign'),
        
        # Intelligence
        'intelligence': malware_data.get('intelligence', {}),
        'yara_rules': malware_data.get('yara_rules', []),
        
        # Reporter information
        'reporter': malware_data.get('reporter'),
        'anonymous': malware_data.get('anonymous'),
        
        # CSV original data
        'csv_family': csv_data['classification_family'],
        'csv_type': csv_data['classification_type'],
        'csv_date': csv_data['date'],
        
        # Statistics
        'downloads': malware_data.get('intelligence', {}).get('downloads'),
        'uploads': malware_data.get('intelligence', {}).get('uploads')
    }
    
    return static_info


def save_result(result, output_format='json'):
    """
    Save individual result to file
    
    Args:
        result (dict): Static analysis result
        output_format (str): Output format ('json' or 'txt')
    """
    sha256 = result['sha256']
    
    if output_format == 'json':
        output_file = OUTPUT_DIR / f"{sha256}.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
    elif output_format == 'txt':
        output_file = OUTPUT_DIR / f"{sha256}.txt"
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(f"Static Analysis Report for {sha256}\n")
            f.write("=" * 80 + "\n\n")
            for key, value in result.items():
                f.write(f"{key}: {value}\n")


def result_exists(sha256):
    """
    Check if result already exists for a hash
    
    Args:
        sha256 (str): SHA256 hash
        
    Returns:
        bool: True if result file exists
    """
    result_file = OUTPUT_DIR / f"{sha256}.json"
    return result_file.exists()


def load_existing_results():
    """
    Load existing results from the results directory
    
    Returns:
        dict: Dictionary of sha256 -> result
    """
    existing = {}
    if not OUTPUT_DIR.exists():
        return existing
    
    for json_file in OUTPUT_DIR.glob("*.json"):
        if json_file.name == "summary.json":
            continue
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                result = json.load(f)
                sha256 = result.get('sha256')
                if sha256:
                    existing[sha256] = result
        except Exception as e:
            pass
    
    return existing


def save_summary(stats, all_results):
    """
    Save summary file with current progress
    
    Args:
        stats (dict): Statistics dictionary
        all_results (list): List of all results
    """
    summary_file = OUTPUT_DIR / "summary.json"
    summary = {
        'statistics': stats.copy(),
        'results': all_results,
        'last_updated': time.strftime('%Y-%m-%d %H:%M:%S')
    }
    
    # Write to temporary file first, then rename (atomic operation)
    temp_file = OUTPUT_DIR / "summary.json.tmp"
    with open(temp_file, 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    
    temp_file.replace(summary_file)


def process_single_hash(sample, stats):
    """
    Process a single hash (thread worker function)
    
    Args:
        sample (dict): Sample data from CSV
        stats (dict): Statistics dictionary (thread-safe with lock)
        
    Returns:
        dict: Processing result
    """
    sha256 = sample['sha256']
    
    try:
        # Check if already processed (skip)
        if result_exists(sha256):
            with print_lock:
                print(f"  ⏭️  Skipping {sha256[:16]}... (already processed)")
            
            # Load existing result
            result_file = OUTPUT_DIR / f"{sha256}.json"
            with open(result_file, 'r', encoding='utf-8') as f:
                result = json.load(f)
            
            with stats_lock:
                stats['processed'] += 1
                stats['skipped'] += 1
            
            return result
        
        # Query API
        time.sleep(REQUEST_DELAY)  # Small delay to avoid hammering API
        api_response = query_malware_info(sha256)
        
        # Extract static analysis
        result = extract_static_analysis(api_response, sample)
        
        # Update statistics (thread-safe)
        with stats_lock:
            stats['processed'] += 1
            status = result.get('status', 'ok')
            if status == 'ok' or 'sha1' in result:
                # Only save result if successfully found
                save_result(result, output_format='json')
                stats['success'] += 1
                with print_lock:
                    print(f"  ✓ {sha256[:16]}... - {result.get('signature', 'N/A')}")
            elif status == 'hash_not_found':
                stats['not_found'] += 1
                with print_lock:
                    print(f"  ✗ {sha256[:16]}... - Not found")
            else:
                stats['errors'] += 1
                with print_lock:
                    print(f"  ✗ {sha256[:16]}... - Error: {status}")
        
        return result
        
    except Exception as e:
        with stats_lock:
            stats['processed'] += 1
            stats['errors'] += 1
        
        with print_lock:
            print(f"  ✗ {sha256[:16]}... - Exception: {str(e)[:50]}")
        
        return {
            'sha256': sha256,
            'status': 'exception',
            'error': str(e),
            'csv_family': sample['classification_family'],
            'csv_type': sample['classification_type'],
            'csv_date': sample['date']
        }


def main():
    """Main execution function with concurrent processing"""
    start_time = time.time()
    
    print("MalwareBazaar Static Analysis Fetcher (OPTIMIZED)")
    print("=" * 80)
    print(f"Reading hashes from: {CSV_FILE}")
    print(f"Output directory: {OUTPUT_DIR}")
    print(f"Concurrent workers: {MAX_WORKERS}")
    print("=" * 80 + "\n")
    
    # Check if CSV file exists
    if not CSV_FILE.exists():
        print(f"Error: CSV file not found at {CSV_FILE}")
        return
    
    # Read CSV file
    print("Loading CSV file...")
    samples = []
    with open(CSV_FILE, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        samples = list(reader)
    
    print(f"Found {len(samples)} samples to process")
    
    # Load existing results to resume processing
    print("Checking for existing results...")
    existing_results = load_existing_results()
    already_processed = len(existing_results)
    
    if already_processed > 0:
        print(f"Found {already_processed} already processed samples - will skip these")
    
    print(f"\n{'='*80}")
    print(f"Starting concurrent processing with {MAX_WORKERS} workers...")
    print(f"{'='*80}\n")
    
    # Statistics
    stats = {
        'total': len(samples),
        'processed': 0,
        'success': 0,
        'not_found': 0,
        'errors': 0,
        'skipped': 0
    }
    
    all_results = []
    summary_file = OUTPUT_DIR / "summary.json"
    
    # Process samples concurrently
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        # Submit all tasks
        future_to_sample = {
            executor.submit(process_single_hash, sample, stats): sample 
            for sample in samples
        }
        
        # Process completed tasks
        for future in as_completed(future_to_sample):
            result = future.result()
            all_results.append(result)
            
            # Save progress periodically
            if len(all_results) % SAVE_INTERVAL == 0:
                save_summary(stats, all_results)
                with print_lock:
                    elapsed = time.time() - start_time
                    rate = stats['processed'] / elapsed if elapsed > 0 else 0
                    remaining = (stats['total'] - stats['processed']) / rate if rate > 0 else 0
                    print(f"\n📊 Progress: {stats['processed']}/{stats['total']} " +
                          f"({stats['processed']/stats['total']*100:.1f}%) | " +
                          f"Rate: {rate:.1f}/s | " +
                          f"ETA: {remaining/60:.1f} min\n")
    
    # Final save
    save_summary(stats, all_results)
    
    # Calculate elapsed time
    elapsed_time = time.time() - start_time
    
    # Print final statistics
    print("\n" + "=" * 80)
    print("Processing Complete!")
    print("=" * 80)
    print(f"Total samples: {stats['total']}")
    print(f"Processed: {stats['processed']}")
    print(f"  - Skipped (already done): {stats['skipped']}")
    print(f"  - Success: {stats['success']}")
    print(f"  - Not found: {stats['not_found']}")
    print(f"  - Errors: {stats['errors']}")
    print(f"\nTime elapsed: {elapsed_time/60:.1f} minutes ({elapsed_time:.1f} seconds)")
    print(f"Average rate: {stats['processed']/elapsed_time:.2f} samples/second")
    print(f"\nResults saved to: {OUTPUT_DIR}")
    print(f"Summary saved to: {summary_file}")


if __name__ == "__main__":
    main()
