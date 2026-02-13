# Persian Dastgah Detection Dataset

A tool for building structured audio datasets from YouTube videos for Persian dastgah classification and machine learning.

## Overview

This project provides tools to:
- Download audio from YouTube videos
- Trim audio clips to specific time ranges
- Organize datasets by monophonic/polyphonic texture, dastgah, and type
- Track metadata for machine learning workflows
- Cache downloads for efficient reuse

## Project Structure

```
dastgah-detection/
├── build_dataset.py          # Main dataset builder
├── urls.txt                   # Input file with video entries
├── youtube-downloader/        # YouTube download utilities
│   ├── youtube_audio_trimmer.py
│   └── requirements.txt
├── dataset/                   # Generated dataset
│   ├── monophonic/
│   │   └── {dastgah}/
│   │       └── {type}/
│   │           ├── {hash}.mp3
│   │           └── metadata.json
│   └── polyphonic/
│       └── {dastgah}/
│           └── {type}/
└── downloads/
    └── cache/                 # Cached full downloads
```

## Installation

### 1. Install Python Dependencies

```bash
pip install -r youtube-downloader/requirements.txt
```

Or manually:

```bash
pip install yt-dlp
```

**Optional (recommended for reliability):**

```bash
pip install bgutil-ytdlp-pot-provider
```

### 2. Install ffmpeg

**macOS:**
```bash
brew install ffmpeg
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt update
sudo apt install ffmpeg
```

**Windows:**
Download from [ffmpeg.org](https://ffmpeg.org/download.html) and add to PATH.

## Usage

### Input File Format

Create a text file (e.g., `urls.txt`) with entries in this format:

```
mono|poly - dastgah - type - url - start - end
```

**Example:**

```
# Persian Dastgah Dataset
# Format: mono|poly - dastgah - type - url - start - end

monophonic - mahoor - avaz - https://www.youtube.com/watch?v=abc123 - 0:10 - 1:49
monophonic - mahoor - daramad - https://www.youtube.com/watch?v=abc123 - 0:12 - 0:51
polyphonic - shur - pishdaramad - https://www.youtube.com/watch?v=xyz789 - 1:15 - 2:30
```

**Field Descriptions:**
1. **mono|poly**: `monophonic` or `polyphonic` (can abbreviate as `mono`/`poly`)
2. **dastgah**: Name of the dastgah (e.g., `mahoor`, `shur`, `segah`)
3. **type**: Type of piece (e.g., `avaz`, `daramad`, `pishdaramad`)
4. **url**: Full YouTube video URL
5. **start**: Start time (`MM:SS` or `HH:MM:SS`)
6. **end**: End time (`MM:SS` or `HH:MM:SS`)

### Basic Usage

```bash
python build_dataset.py urls.txt
```

This will:
1. Parse the input file
2. Show a summary and ask for confirmation
3. Download and process each entry
4. Create organized directory structure
5. Generate metadata files

### Command-Line Options

```bash
python build_dataset.py urls.txt [OPTIONS]
```

**Options:**

- `--output-dir DIR` - Output directory (default: `dataset/`)
- `--force` - Re-download even if file already exists
- `--verbose` - Show detailed yt-dlp and ffmpeg output
- `--quiet` - Minimal output, only show errors
- `--no-cache` - Don't cache full downloads for reuse
- `--dry-run` - Parse input and show plan without downloading
- `--yes` - Skip confirmation prompt and start immediately

**Examples:**

```bash
# Dry run to preview
python build_dataset.py urls.txt --dry-run

# Build with custom output directory
python build_dataset.py urls.txt --output-dir my_dataset

# Force re-download everything
python build_dataset.py urls.txt --force

# Verbose mode for debugging
python build_dataset.py urls.txt --verbose

# Automatic mode (no confirmation)
python build_dataset.py urls.txt --yes
```

## Dataset Structure

The generated dataset follows this hierarchy:

```
dataset/
├── monophonic/
│   ├── mahoor/
│   │   ├── avaz/
│   │   │   ├── a3f2e1b9c4d5.mp3
│   │   │   └── metadata.json
│   │   ├── daramad/
│   │   └── pishdaramad/
│   ├── shur/
│   └── segah/
├── polyphonic/
│   ├── mahoor/
│   ├── shur/
│   └── segah/
└── dataset_metadata.json
```

### Filename Convention

Audio files are named using a 12-character hash of the YouTube URL:
- Example: `a3f2e1b9c4d5.mp3`
- This prevents duplicate downloads
- Same video used multiple times = reused from cache

### Metadata Files

**Per-Directory Metadata** (`metadata.json`):

```json
{
  "dastgah": "mahoor",
  "monophonic": true,
  "type": "avaz",
  "samples": [
    {
      "filename": "a3f2e1b9c4d5.mp3",
      "url": "https://www.youtube.com/watch?v=...",
      "start_time": "0:10",
      "end_time": "1:49",
      "duration_seconds": 99.0,
      "url_hash": "a3f2e1b9c4d5",
      "download_date": "2026-02-13T15:30:45",
      "video_title": "ردیف میرزاعبدالله - ماهور"
    }
  ]
}
```

## Features

### ✅ Smart Caching

- Full YouTube downloads are cached in `downloads/cache/`
- Multiple clips from the same video reuse the cached download
- Saves bandwidth and time
- Use `--no-cache` to disable

### ✅ Skip Already Downloaded

- Checks if file exists and is in metadata
- Automatically skips re-downloading
- Use `--force` to override

### ✅ Error Handling

- Continues processing on errors
- Logs all operations to file
- Shows summary of successes/failures
- Errors saved to `dataset_build_errors.json`

### ✅ Progress Tracking

```
[001/156] monophonic/mahoor/avaz | a3f2e1b9c4d5.mp3
✓ Downloaded | ✓ Trimmed | ✓ Saved (99.0s)

[002/156] monophonic/mahoor/daramad | 7c8d9e0f1a2b.mp3
✓ Using cached source | ✓ Trimmed | ✓ Saved (39.0s)
```

## Troubleshooting

### YouTube Download Issues

If you encounter download errors:

1. **Update yt-dlp:**
   ```bash
   pip install --upgrade yt-dlp
   ```

2. **Install PO token provider:**
   ```bash
   pip install bgutil-ytdlp-pot-provider
   ```

3. **Check the URL:**
   - Ensure it's a public video
   - Remove playlist parameters if only downloading one video
   - The script automatically handles `--no-playlist`

### ffmpeg Errors

If trimming fails:

1. **Verify ffmpeg is installed:**
   ```bash
   ffmpeg -version
   ```

2. **Check time ranges:**
   - Ensure start time is before end time
   - Don't exceed video duration

### Parsing Errors

If entries are skipped:

- Check the format: `mono|poly - dastgah - type - url - start - end`
- Ensure exactly 6 fields separated by ` - ` (space-dash-space)
- Use `--verbose` to see detailed error messages

## Logs

Each build creates a timestamped log file:
- Filename: `dataset_build_YYYYMMDD_HHMMSS.log`
- Contains all operations and errors
- Use for debugging and tracking progress

## Tips

1. **Start with dry-run:**
   ```bash
   python build_dataset.py urls.txt --dry-run
   ```
   This shows what will be downloaded without actually downloading.

2. **Test with a few entries:**
   Create a small test file first to verify everything works.

3. **Use comments in input file:**
   ```
   # Mahoor samples
   monophonic - mahoor - avaz - https://... - 0:10 - 1:49

   # Shur samples
   monophonic - shur - daramad - https://... - 0:12 - 0:51
   ```

4. **Check cache before large builds:**
   If you have many clips from the same video, they'll all reuse one download.

## Example Workflow

```bash
# 1. Create input file
cat > my_dataset.txt << 'EOF'
monophonic - mahoor - avaz - https://www.youtube.com/watch?v=abc123 - 0:10 - 1:49
monophonic - mahoor - daramad - https://www.youtube.com/watch?v=abc123 - 2:00 - 3:30
EOF

# 2. Preview the plan
python build_dataset.py my_dataset.txt --dry-run

# 3. Build the dataset
python build_dataset.py my_dataset.txt

# 4. Verify the output
tree dataset/
cat dataset/monophonic/mahoor/avaz/metadata.json

# 5. Add more entries and rebuild
echo "polyphonic - shur - pishdaramad - https://... - 0:30 - 2:00" >> my_dataset.txt
python build_dataset.py my_dataset.txt  # Skips existing, adds new
```

## Contributing

Feel free to extend this project:
- Add support for more metadata fields
- Implement parallel downloads
- Add validation tools
- Create data loaders for PyTorch/TensorFlow

## License

This project is for educational and research purposes in Persian music analysis.

## Acknowledgments

Built with:
- [yt-dlp](https://github.com/yt-dlp/yt-dlp) - YouTube downloader
- [ffmpeg](https://ffmpeg.org/) - Audio processing
- [bgutil-ytdlp-pot-provider](https://github.com/Brainicism/bgutil-ytdlp-pot-provider) - PO token provider
