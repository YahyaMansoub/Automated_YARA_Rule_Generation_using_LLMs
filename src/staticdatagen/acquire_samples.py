#!/usr/bin/env python3
"""
Sample Acquisition Script
Acquires malware samples from MalwareBazaar and goodware samples from system/mock.
Run once to populate malware_samples/ and goodware_samples/ folders.
"""

import requests
import zipfile
import shutil
import time
import logging
from pathlib import Path
from typing import List, Optional
from struct import pack
import os
import sys

# ============================================================================
# SETUP
# ============================================================================

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("sample_acquisition.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Create directories
MALWARE_DIR = Path("./malware_samples")
GOODWARE_DIR = Path("./goodware_samples")

MALWARE_DIR.mkdir(exist_ok=True)
GOODWARE_DIR.mkdir(exist_ok=True)

logger.info("="*80)
logger.info("SAMPLE ACQUISITION SCRIPT")
logger.info("="*80)

# ============================================================================
# MALWARE ACQUISITION (MalwareBazaar)
# ============================================================================

def download_malware_samples(num_samples: int = 20) -> int:
    """
    Download PE malware samples from MalwareBazaar API.
    
    Args:
        num_samples: Number of samples to download
    
    Returns:
        Number of successfully downloaded samples
    """
    logger.info(f"\n📥 MALWARE ACQUISITION: Downloading {num_samples} samples from MalwareBazaar")
    print(f"\n{'='*80}")
    print(f"DOWNLOADING MALWARE SAMPLES ({num_samples} samples)")
    print(f"{'='*80}\n")
    
    url = "https://mb-api.abuse.ch/api/v1/"
    downloaded = 0
    failed = 0
    
    # Proper headers for MalwareBazaar API (required for most requests)
    headers = {
        "User-Agent": "curl/7.64.1",
        "Accept": "application/json"
    }
    
    try:
        # Query recent samples
        logger.info("Querying MalwareBazaar for recent samples...")
        query_data = {
            "query": "get_recent",
            "limit": num_samples
        }
        
        response = requests.post(url, data=query_data, headers=headers, timeout=30)
        response.raise_for_status()
        
        samples = response.json().get("data", [])
        logger.info(f"Query returned {len(samples)} samples")
        
        if not samples:
            logger.warning("No samples returned from query")
            print("❌ MalwareBazaar returned no samples. This might be a temporary issue.")
            return 0
        
        for idx, sample in enumerate(samples):
            try:
                sha256 = sample.get("sha256_hash")
                if not sha256:
                    continue
                
                file_path = MALWARE_DIR / f"{sha256}.exe"
                
                # Skip already downloaded
                if file_path.exists():
                    logger.info(f"[{idx+1}/{len(samples)}] {sha256[:12]}... already exists (skipped)")
                    downloaded += 1
                    continue
                
                # Download
                print(f"[{idx+1}/{len(samples)}] Downloading {sha256[:16]}...", end=" ", flush=True)
                download_data = {
                    "query": "get_file",
                    "sha256_hash": sha256
                }
                
                file_response = requests.post(url, data=download_data, headers=headers, timeout=30)
                file_response.raise_for_status()
                
                content_size = len(file_response.content)
                
                # Handle ZIP response
                if file_response.headers.get('content-type') == 'application/zip':
                    zip_path = MALWARE_DIR / f"{sha256}.zip"
                    with open(zip_path, "wb") as f:
                        f.write(file_response.content)
                    
                    try:
                        with zipfile.ZipFile(zip_path, 'r') as z:
                            z.extractall(MALWARE_DIR)
                        zip_path.unlink()  # Delete zip
                        print(f"✓ ({content_size} bytes, extracted)")
                    except Exception as e:
                        logger.warning(f"Failed to extract {sha256}: {str(e)}")
                        zip_path.unlink()
                        print(f"✗ (extraction failed)")
                else:
                    # Save as executable
                    with open(file_path, "wb") as f:
                        f.write(file_response.content)
                    print(f"✓ ({content_size} bytes)")
                
                downloaded += 1
                logger.info(f"Downloaded {sha256[:12]}... ({content_size} bytes)")
                
                # Rate limiting
                time.sleep(0.5)
            
            except Exception as e:
                failed += 1
                print(f"✗ (error: {str(e)[:30]})")
                logger.warning(f"Failed to download sample {idx}: {str(e)}")
                continue
        
        logger.info(f"✓ Malware acquisition complete: {downloaded} downloaded, {failed} failed")
        print(f"\n{'─'*80}")
        print(f"✓ Downloaded {downloaded} malware samples to {MALWARE_DIR}")
        print(f"  Failed: {failed}")
        
        return downloaded
    
    except requests.exceptions.HTTPError as e:
        error_msg = str(e)
        logger.error(f"MalwareBazaar API HTTP error: {error_msg}")
        print(f"\n❌ API Error: {error_msg}")
        if "401" in error_msg:
            print(f"\n   The API returned 401 Unauthorized.")
            print(f"   This can happen due to:")
            print(f"   • Rate limiting (too many requests)")
            print(f"   • API changes or restrictions")
            print(f"   • Temporary service issues")
        print(f"\n   ℹ️  Fallback: Using mock/system goodware samples instead.")
        print(f"   📝 To download real malware samples, try:")
        print(f"      1. Wait a few minutes and retry")
        print(f"      2. Download samples manually from MalwareBazaar website")
        print(f"      3. Use --mock flag to skip malware and use goodware only")
        return 0
    except requests.exceptions.ConnectionError as e:
        logger.error(f"Connection error: {str(e)}")
        print(f"\n❌ Connection Error: Check your internet connection")
        return 0
    except Exception as e:
        logger.error(f"MalwareBazaar acquisition failed: {str(e)}")
        print(f"\n❌ Error: {str(e)}")
        return 0


# ============================================================================
# GOODWARE ACQUISITION
# ============================================================================

def create_mock_goodware(num_samples: int = 15) -> int:
    """
    Create mock PE files for goodware testing.
    
    Args:
        num_samples: Number of mock PE files to create
    
    Returns:
        Number of created files
    """
    logger.info(f"Creating {num_samples} mock goodware PE files...")
    print(f"\n{'='*80}")
    print(f"CREATING GOODWARE SAMPLES ({num_samples} mock PE files)")
    print(f"{'='*80}\n")
    
    created = 0
    
    for i in range(num_samples):
        try:
            file_name = f"goodware_sample_{i:03d}.exe"
            file_path = GOODWARE_DIR / file_name
            
            # Create minimal valid PE header
            dos_header = b'MZ' + b'\x00' * 58 + pack('<I', 64)  # e_lfanew
            pe_sig = b'PE\x00\x00'
            
            # COFF header
            coff_header = pack('<H', 0x14c)   # Machine (i386)
            coff_header += pack('<H', 0)      # NumberOfSections
            coff_header += pack('<I', 0)      # TimeDateStamp
            coff_header += pack('<I', 0)      # PointerToSymbolTable
            coff_header += pack('<I', 0)      # NumberOfSymbols
            coff_header += pack('<H', 224)    # SizeOfOptionalHeader
            coff_header += pack('<H', 0x10f)  # Characteristics
            
            # Minimal optional header
            opt_header = pack('<H', 0x10b)    # Magic (PE32)
            opt_header += b'\x00' * 222
            
            pe_data = dos_header + b'\x00' * 4 + pe_sig + coff_header + opt_header
            
            # Pad to minimum size
            pe_data += os.urandom(4096 - len(pe_data))
            
            with open(file_path, "wb") as f:
                f.write(pe_data)
            
            created += 1
            print(f"  ✓ Created {file_name} ({len(pe_data)} bytes)")
            logger.info(f"Created mock PE: {file_name}")
        
        except Exception as e:
            logger.warning(f"Failed to create mock PE {i}: {str(e)}")
            print(f"  ✗ Failed to create sample {i}: {str(e)}")
    
    logger.info(f"✓ Created {created} mock goodware samples")
    print(f"\n{'─'*80}")
    print(f"✓ Created {created} mock goodware samples to {GOODWARE_DIR}")
    
    return created


def copy_system_goodware(num_samples: int = 20) -> int:
    """
    Copy legitimate Windows binaries from System32 as goodware.
    
    Args:
        num_samples: Maximum number of samples to copy
    
    Returns:
        Number of copied files
    """
    logger.info(f"Attempting to copy system binaries...")
    print(f"\n{'='*80}")
    print(f"COPYING SYSTEM GOODWARE")
    print(f"{'='*80}\n")
    
    system32_path = Path("C:\\Windows\\System32")
    
    if not system32_path.exists():
        logger.warning("System32 not found (not on Windows or System32 inaccessible)")
        print("❌ System32 not found. (Are you on Windows?)")
        return 0
    
    # Safe system binaries to copy
    safe_binaries = [
        "notepad.exe", "calc.exe", "mspaint.exe", "wordpad.exe",
        "cmd.exe", "powershell.exe", "explorer.exe", "svchost.exe",
        "lsass.exe", "services.exe", "winlogon.exe", "userinit.exe"
    ]
    
    copied = 0
    
    for binary in safe_binaries:
        if copied >= num_samples:
            break
        
        try:
            src = system32_path / binary
            if not src.exists():
                logger.debug(f"System binary not found: {binary}")
                continue
            
            dst = GOODWARE_DIR / binary
            if dst.exists():
                logger.debug(f"Already copied: {binary}")
                print(f"  ⊘ {binary} (already exists)")
                copied += 1
                continue
            
            # Check file size
            src_size = src.stat().st_size
            shutil.copy2(src, dst)
            
            copied += 1
            print(f"  ✓ Copied {binary} ({src_size} bytes)")
            logger.info(f"Copied system binary: {binary}")
        
        except PermissionError:
            logger.warning(f"Permission denied for {binary}")
            print(f"  ✗ Permission denied: {binary}")
        except Exception as e:
            logger.warning(f"Failed to copy {binary}: {str(e)}")
            print(f"  ✗ Failed to copy {binary}")
    
    logger.info(f"✓ Copied {copied} system binaries")
    print(f"\n{'─'*80}")
    print(f"✓ Copied {copied} system goodware samples to {GOODWARE_DIR}")
    
    return copied


# ============================================================================
# MAIN
# ============================================================================

def main():
    """Main execution."""
    
    print("\n" + "="*80)
    print("SAMPLE ACQUISITION - ONE-TIME EXECUTION")
    print("="*80)
    
    print("\n⚠️  NOTE: MalwareBazaar API Status")
    print("   The API may return 401 Unauthorized due to rate limiting.")
    print("   If this happens, the script will use goodware samples only.")
    print("   You can download malware samples manually from abuse.ch later.\n")
    
    # Check existing samples
    malware_count = len(list(MALWARE_DIR.glob("*.exe")))
    goodware_count = len(list(GOODWARE_DIR.glob("*.exe")))
    
    print(f"📊 Current state:")
    print(f"   Malware samples: {malware_count}")
    print(f"   Goodware samples: {goodware_count}")
    
    # Get user input
    print(f"\n{'='*80}")
    print("OPTIONS:")
    print("="*80)
    print("1. Download malware from MalwareBazaar (requires internet)")
    print("2. Copy system binaries as goodware (Windows only)")
    print("3. Create mock goodware PE files (always works)")
    print("4. Do all of the above (recommended for first run)")
    print("5. Exit")
    
    try:
        choice = input("\nSelect option (1-5): ").strip()
    except KeyboardInterrupt:
        print("\n\nAborted.")
        return
    
    if choice == "1":
        num = input("How many malware samples? (default=20): ").strip()
        num = int(num) if num.isdigit() else 20
        download_malware_samples(num)
    
    elif choice == "2":
        num = input("How many system binaries? (default=20): ").strip()
        num = int(num) if num.isdigit() else 20
        copy_system_goodware(num)
    
    elif choice == "3":
        num = input("How many mock goodware? (default=15): ").strip()
        num = int(num) if num.isdigit() else 15
        create_mock_goodware(num)
    
    elif choice == "4":
        print("\nExecuting all acquisition methods...\n")
        m = download_malware_samples(20)
        g1 = copy_system_goodware(10)
        if g1 < 15:
            g2 = create_mock_goodware(15 - g1)
            print(f"\nGoodware: {g1} from system + {g2} mock = {g1+g2} total")
        else:
            print(f"\nGoodware: {g1} from system")
    
    elif choice == "5":
        print("Exiting.")
        return
    
    else:
        print("Invalid choice.")
        return
    
    # Final summary
    malware_count = len(list(MALWARE_DIR.glob("*.exe")))
    goodware_count = len(list(GOODWARE_DIR.glob("*.exe")))
    
    print(f"\n{'='*80}")
    print("FINAL SUMMARY")
    print("="*80)
    print(f"✓ Malware samples: {malware_count} in {MALWARE_DIR}")
    print(f"✓ Goodware samples: {goodware_count} in {GOODWARE_DIR}")
    print(f"\nReady for pipeline! Update paths in yara_rule_generation_pipeline.ipynb")
    print("="*80 + "\n")
    
    logger.info("Sample acquisition complete")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nInterrupted by user.")
        logger.info("Script interrupted by user")
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        print(f"\n❌ Error: {str(e)}")
