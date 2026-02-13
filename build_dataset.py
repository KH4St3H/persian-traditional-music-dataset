#!/usr/bin/env python3
"""
Persian Dastgah Detection Dataset Builder

Builds a structured dataset from YouTube videos for dastgah classification.
Downloads audio clips from YouTube based on an input file and organizes them
by monophonic/polyphonic, dastgah, and type.

Usage:
    python build_dataset.py urls.txt
    python build_dataset.py urls.txt --force --verbose
"""

import sys
import os
import json
import hashlib
import logging
import shutil
import re
import argparse
import time
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Tuple, Optional

# Add youtube-downloader to path and import existing functions
sys.path.insert(0, str(Path(__file__).parent / "youtube-downloader"))
from youtube_audio_trimmer import download_audio, trim_audio, parse_time_to_seconds


# ============================================================================
# Configuration
# ============================================================================

DEFAULT_OUTPUT_DIR = "dataset"
DEFAULT_CACHE_DIR = "downloads/cache"
DEFAULT_TEMP_DIR = "downloads/temp"


# ============================================================================
# Helper Functions
# ============================================================================

def url_to_hash(url: str) -> str:
    """Generate 12-character hash from URL for unique filename."""
    return hashlib.sha256(url.encode('utf-8')).hexdigest()[:12]


def sanitize_name(name: str) -> str:
    """
    Convert name to filesystem-safe format.
    Removes special characters, replaces spaces with underscores, lowercase.
    """
    # Remove special chars, keep only word chars, spaces, and hyphens
    safe_name = re.sub(r'[^\w\s-]', '', name.strip())
    # Replace spaces and multiple hyphens with single underscore
    safe_name = re.sub(r'[-\s]+', '_', safe_name)
    return safe_name.lower()


def get_output_path(output_dir: str, monophonic: bool, dastgah: str,
                   type_name: str, hash_id: str) -> Path:
    """Construct output file path based on directory structure."""
    mono_poly = "monophonic" if monophonic else "polyphonic"
    dastgah_safe = sanitize_name(dastgah)
    type_safe = sanitize_name(type_name)

    return Path(output_dir) / mono_poly / dastgah_safe / type_safe / f"{hash_id}.mp3"


def parse_monophonic(value: str) -> bool:
    """
    Parse monophonic field.
    Accepts: monophonic/polyphonic, mono/poly, true/false, yes/no, 1/0
    """
    value = value.strip().lower()

    if value in ('monophonic', 'mono', 'true', 'yes', '1', 't', 'y'):
        return True
    elif value in ('polyphonic', 'poly', 'false', 'no', '0', 'f', 'n'):
        return False
    else:
        raise ValueError(f"Invalid monophonic value: {value}")


# ============================================================================
# Input File Parsing
# ============================================================================

def parse_input_file(filepath: str) -> List[Dict]:
    """
    Parse input file and return list of entries.

    Format: mono|poly - dastgah - type - url - start - end

    Returns:
        List of dicts with keys: monophonic, dastgah, type, url, start, end
    """
    entries = []

    with open(filepath, 'r', encoding='utf-8') as f:
        for line_num, line in enumerate(f, start=1):
            # Skip empty lines and comments
            line = line.strip()
            if not line or line.startswith('#'):
                continue

            # Split by ' - '
            parts = [p.strip() for p in line.split(' - ')]

            # Validate field count
            if len(parts) != 6:
                logging.warning(f"Line {line_num}: Expected 6 fields, got {len(parts)}. Skipping.")
                continue

            try:
                # Parse fields
                monophonic = parse_monophonic(parts[0])
                dastgah = parts[1]
                type_name = parts[2]
                url = parts[3]
                start_time = parts[4]
                end_time = parts[5]

                # Validate URL
                if not url.startswith(('http://', 'https://')):
                    logging.warning(f"Line {line_num}: Invalid URL format. Skipping.")
                    continue

                # Validate times (will raise ValueError if invalid)
                parse_time_to_seconds(start_time)
                parse_time_to_seconds(end_time)

                entries.append({
                    'monophonic': monophonic,
                    'dastgah': dastgah,
                    'type': type_name,
                    'url': url,
                    'start': start_time,
                    'end': end_time,
                    'line_num': line_num
                })

            except ValueError as e:
                logging.warning(f"Line {line_num}: {e}. Skipping.")
                continue

    return entries


# ============================================================================
# Metadata Management
# ============================================================================

def load_metadata(filepath: Path) -> Dict:
    """Load metadata JSON file or return empty structure."""
    if filepath.exists():
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    else:
        return {"samples": []}


def save_metadata(filepath: Path, data: Dict):
    """Save metadata JSON file atomically."""
    # Create directory if needed
    filepath.parent.mkdir(parents=True, exist_ok=True)

    # Write to temp file then rename (atomic)
    temp_file = filepath.with_suffix('.tmp')
    with open(temp_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    temp_file.replace(filepath)


def update_directory_metadata(output_path: Path, entry_data: Dict,
                              monophonic: bool, dastgah: str, type_name: str):
    """Update metadata.json in the output directory."""
    metadata_path = output_path.parent / "metadata.json"

    # Load existing metadata
    metadata = load_metadata(metadata_path)

    # Set directory-level info
    metadata['dastgah'] = dastgah
    metadata['monophonic'] = monophonic
    metadata['type'] = type_name

    # Add or update sample entry
    samples = metadata.get('samples', [])

    # Check if sample already exists (by url_hash)
    existing_idx = None
    for i, sample in enumerate(samples):
        if sample.get('url_hash') == entry_data['url_hash']:
            existing_idx = i
            break

    if existing_idx is not None:
        samples[existing_idx] = entry_data
    else:
        samples.append(entry_data)

    metadata['samples'] = samples

    # Save
    save_metadata(metadata_path, metadata)


def is_in_metadata(output_path: Path, hash_id: str) -> bool:
    """Check if file with given hash is in metadata."""
    metadata_path = output_path.parent / "metadata.json"

    if not metadata_path.exists():
        return False

    metadata = load_metadata(metadata_path)
    samples = metadata.get('samples', [])

    return any(s.get('url_hash') == hash_id for s in samples)


# ============================================================================
# Download & Processing
# ============================================================================

def process_entry(entry: Dict, output_dir: str, cache_dir: str,
                 force: bool = False, verbose: bool = False) -> str:
    """
    Process a single entry: download, cache, trim, save.

    Returns: 'success', 'skipped', or 'failed'
    """
    # Extract fields
    monophonic = entry['monophonic']
    dastgah = entry['dastgah']
    type_name = entry['type']
    url = entry['url']
    start_time = entry['start']
    end_time = entry['end']

    # Generate hash and paths
    hash_id = url_to_hash(url)
    output_path = get_output_path(output_dir, monophonic, dastgah, type_name, hash_id)
    cache_path = Path(cache_dir) / f"{hash_id}_full.mp3"

    # Check if already processed
    if not force and output_path.exists() and is_in_metadata(output_path, hash_id):
        logging.info(f"  ⊘ Skipping {hash_id} (already exists)")
        return 'skipped'

    try:
        # Check cache for source file
        if cache_path.exists():
            source_file = str(cache_path)
            logging.info(f"  ✓ Using cached source: {hash_id}")
        else:
            # Download and cache
            logging.info(f"  ↓ Downloading: {url}")

            # Download to temp directory
            source_file = download_audio(url, DEFAULT_TEMP_DIR)

            if source_file is None:
                logging.error(f"  ✗ Download failed for {url}")
                return 'failed'

            # Copy to cache
            cache_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(source_file, cache_path)
            logging.info(f"  ✓ Cached: {hash_id}")

        # Trim audio
        logging.info(f"  ✂ Trimming {start_time} to {end_time}")

        # Create output directory
        output_path.parent.mkdir(parents=True, exist_ok=True)

        # Trim
        result = trim_audio(source_file, start_time, end_time, str(output_path))

        if result is None:
            logging.error(f"  ✗ Trim failed for {hash_id}")
            return 'failed'

        # Calculate duration
        start_seconds = parse_time_to_seconds(start_time)
        end_seconds = parse_time_to_seconds(end_time)
        duration = end_seconds - start_seconds

        # Get video title from yt-dlp metadata if available
        video_title = "Unknown"

        # Update metadata
        entry_data = {
            'filename': f"{hash_id}.mp3",
            'url': url,
            'start_time': start_time,
            'end_time': end_time,
            'duration_seconds': duration,
            'url_hash': hash_id,
            'download_date': datetime.now().isoformat(),
            'video_title': video_title
        }

        update_directory_metadata(output_path, entry_data, monophonic, dastgah, type_name)

        logging.info(f"  ✓ Saved: {output_path.name} ({duration:.1f}s)")
        return 'success'

    except Exception as e:
        logging.error(f"  ✗ Error processing {url}: {e}")
        return 'failed'


# ============================================================================
# Progress & Summary
# ============================================================================

def show_summary_prompt(entries: List[Dict]) -> bool:
    """
    Show summary of entries and ask for confirmation.
    Returns True if user confirms, False otherwise.
    """
    # Count entries
    total = len(entries)
    mono_count = sum(1 for e in entries if e['monophonic'])
    poly_count = total - mono_count

    # Count unique URLs
    unique_urls = len(set(e['url'] for e in entries))

    print("\n" + "=" * 60)
    print("Dataset Build Plan")
    print("=" * 60)
    print(f"Total entries: {total}")
    print(f"  - Monophonic: {mono_count}")
    print(f"  - Polyphonic: {poly_count}")
    print(f"Unique videos: {unique_urls}")
    print("=" * 60)

    # Ask for confirmation
    response = input("\nProceed with download? [y/N]: ").strip().lower()
    return response in ('y', 'yes')


def generate_summary(results: Dict[str, int], start_time: float, output_dir: str):
    """Generate and display final summary."""
    elapsed = time.time() - start_time
    hours = int(elapsed // 3600)
    minutes = int((elapsed % 3600) // 60)
    seconds = int(elapsed % 60)

    print("\n" + "=" * 60)
    print("Dataset Build Complete")
    print("=" * 60)
    print(f"✓ Processed: {results['success']}")
    print(f"⊘ Skipped: {results['skipped']} (already exists)")
    print(f"✗ Failed: {results['failed']}")
    print(f"\nElapsed time: {hours}h {minutes}m {seconds}s")
    print(f"Output: {output_dir}/")
    print("=" * 60)


# ============================================================================
# Main
# ============================================================================

def main():
    """Main entry point."""
    # Parse arguments
    parser = argparse.ArgumentParser(
        description='Build Persian dastgah detection dataset from YouTube videos'
    )
    parser.add_argument('input_file', help='Input text file with video entries')
    parser.add_argument('--output-dir', default=DEFAULT_OUTPUT_DIR,
                       help=f'Output directory (default: {DEFAULT_OUTPUT_DIR})')
    parser.add_argument('--force', action='store_true',
                       help='Re-download even if file exists')
    parser.add_argument('--verbose', action='store_true',
                       help='Show detailed output')
    parser.add_argument('--quiet', action='store_true',
                       help='Minimal output, only errors')
    parser.add_argument('--no-cache', action='store_true',
                       help="Don't cache full downloads")
    parser.add_argument('--dry-run', action='store_true',
                       help='Parse input and show plan without downloading')
    parser.add_argument('--yes', action='store_true',
                       help='Skip confirmation prompt')

    args = parser.parse_args()

    # Setup logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    if args.quiet:
        log_level = logging.ERROR

    log_file = f"dataset_build_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"

    logging.basicConfig(
        level=log_level,
        format='%(message)s',
        handlers=[
            logging.FileHandler(log_file, encoding='utf-8'),
            logging.StreamHandler()
        ]
    )

    # Parse input file
    logging.info(f"Reading input file: {args.input_file}")

    try:
        entries = parse_input_file(args.input_file)
    except FileNotFoundError:
        logging.error(f"Error: Input file not found: {args.input_file}")
        return 1

    if not entries:
        logging.error("No valid entries found in input file")
        return 1

    logging.info(f"Found {len(entries)} valid entries")

    # Dry run mode - just show summary
    if args.dry_run:
        # Count entries
        total = len(entries)
        mono_count = sum(1 for e in entries if e['monophonic'])
        poly_count = total - mono_count
        unique_urls = len(set(e['url'] for e in entries))

        print("\n" + "=" * 60)
        print("Dataset Build Plan (DRY RUN)")
        print("=" * 60)
        print(f"Total entries: {total}")
        print(f"  - Monophonic: {mono_count}")
        print(f"  - Polyphonic: {poly_count}")
        print(f"Unique videos: {unique_urls}")
        print("=" * 60)
        print("\n[Dry run mode - no files will be downloaded]")
        return 0

    # Show summary and get confirmation
    if not args.yes:
        if not show_summary_prompt(entries):
            logging.info("Cancelled by user")
            return 0

    # Setup directories
    cache_dir = DEFAULT_CACHE_DIR if not args.no_cache else None

    # Process entries
    start_time = time.time()
    results = {'success': 0, 'skipped': 0, 'failed': 0}

    print("\n" + "=" * 60)
    print("Processing Entries")
    print("=" * 60)

    for i, entry in enumerate(entries, start=1):
        # Progress indicator
        mono_poly = "monophonic" if entry['monophonic'] else "polyphonic"
        dastgah = sanitize_name(entry['dastgah'])
        type_name = sanitize_name(entry['type'])
        hash_id = url_to_hash(entry['url'])

        progress = f"[{i:03d}/{len(entries):03d}]"
        location = f"{mono_poly}/{dastgah}/{type_name}"

        print(f"\n{progress} {location} | {hash_id}.mp3")

        # Process
        result = process_entry(entry, args.output_dir, cache_dir or DEFAULT_CACHE_DIR,
                              args.force, args.verbose)

        results[result] += 1

    # Generate summary
    generate_summary(results, start_time, args.output_dir)

    logging.info(f"\nLog saved to: {log_file}")

    return 0 if results['failed'] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
