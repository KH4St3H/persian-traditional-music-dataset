# Contributing to Persian Dastgah Dataset

Thank you for your interest in contributing to the Persian Dastgah Detection dataset! This guide will help you add new audio samples to the dataset.

## How to Contribute

The easiest way to contribute is by adding entries to the [`urls.txt`](urls.txt) file. Each entry represents a specific audio clip from a YouTube video that will be downloaded, trimmed, and added to the dataset.

## Entry Format

Each line in `urls.txt` follows this format:

```
instruments - dastgah - type - url - start - end
```

### Fields Explained

1. **instruments** (Comma-separated List)
   - Single instrument: `setar`, `tar`, `ney`, `voice`, `kamancheh`, `santoor`, etc.
   - Multiple instruments (ensemble): `setar,santoor`, `voice,tar`, `ney,tonbak`
   - Use lowercase
   - No spaces after commas

2. **dastgah** (Modal System)
   - Name of the dastgah or avaz
   - Use standard transliterations
   - Keep consistent with existing entries
   - Valid names:
      - shur
      - segah
      - chahargah
      - homayun
      - mahur
      - nava
      - rast-panjgah
   - Valid Avaz names:
      - abu-ata
      - bayate-e-tork
      - afshari
      - dashti
      - bayat-e-esfehan

3. **type** (Performance Type)
      1. `pishdaramad` A composed, metered instrumental piece performed at the beginning. It introduces the mood and modal space of the Dastgāh.
      2. `daramad` Usually non-metric (free rhythm). It establishes the main melodic identity and tonal center of the Dastgāh.
      3. `avaz` The central, non-metric section. The performer improvises while exploring different melodic pieces (gushehs) within the mode.
      4. `goosheh` Individual melodic units that make up a Dastgāh. Each Dastgāh consists of many gushehs, which are performed during the Avaz.
      5. `chaharmezrab` A fast, rhythmic instrumental piece that showcases the performer’s technical skill. Usually played between vocal sections.
      6. `tasnif` A composed, metered song with poetry. It has a clear rhythm and is often lyrical and expressive.
      7. `reng` A lively, rhythmic instrumental piece, usually in 6/8 meter. Often performed at the end of the program.
      8. `moqaddameh` A short instrumental opening, similar to Pishdaramad but usually shorter and less formal.
      9. `kereshmeh` A rhythmic melodic pattern or gusheh with a specific repeating rhythmic feel.
      10. `zarbi` Any composed piece with a steady meter, inserted between non-metric sections.
      11. `Masnavi` A vocal section performed in free rhythm using Masnavi-style poetry (rhyming couplets).

4. **url** (YouTube URL)
   - Full YouTube video URL
   - Can include playlist parameters (will be ignored automatically)
   - Must be a publicly accessible video
   - Example: `https://www.youtube.com/watch?v=abc123`

5. **start** (Start Time)
   - Format: `MM:SS` or `HH:MM:SS`
   - Examples: `0:10`, `1:30`, `1:15:30`
   - Use whole seconds (no milliseconds)

6. **end** (End Time)
   - Same format as start time
   - Must be after start time
   - Should not exceed video duration

## Example Entries

```
# Mahoor examples - solo setar
setar - mahoor - avaz - https://www.youtube.com/watch?v=gj8MGr1fOMI - 0:10 - 1:49
setar - mahoor - daramad - https://www.youtube.com/watch?v=gj8MGr1fOMI - 2:00 - 3:30

# Mahoor examples - ensemble
setar,santoor - mahoor - chaharmezrab - https://www.youtube.com/watch?v=xyz789 - 0:15 - 2:45

# Shur examples - voice
voice - shur - avaz - https://www.youtube.com/watch?v=abc123 - 1:00 - 3:20

# Shur examples - ensemble
ney,tonbak - shur - pishdaramad - https://www.youtube.com/watch?v=def456 - 0:00 - 1:30

# Segah examples - tar
tar - segah - daramad - https://www.youtube.com/watch?v=ghi789 - 0:30 - 2:00
```

## Contribution Workflow

### 1. Fork or Clone the Repository

```bash
git clone https://github.com/yourusername/dastgah-detection.git
cd dastgah-detection
```

### 2. Add Your Entries

Edit `urls.txt`:

```bash
# Open in your editor
nano urls.txt

# Or use echo to append
echo "setar - mahoor - avaz - https://... - 0:10 - 1:49" >> urls.txt
```

### 3. Test Your Entries

```bash
# Activate virtual environment
source .venv/bin/activate

# Test with dry-run
python build_dataset.py urls.txt --dry-run

# Build dataset
python build_dataset.py urls.txt --yes
```

### 4. Commit Your Changes

```bash
git add urls.txt
git commit -m "Add [number] new entries for [dastgah]"
```

### 5. Submit (if using Git)

```bash
# Push to your fork
git push origin main

# Create pull request (if applicable)
```

## Common Mistakes to Avoid

❌ **Wrong Format**
```
# Missing fields
setar - mahoor - https://... - 0:10 - 1:49

# Wrong separator (using comma instead of dash)
setar, mahoor, avaz, https://..., 0:10, 1:49

# Spaces in instruments list
setar, santoor - mahoor - avaz - https://... - 0:10 - 1:49
```

✅ **Correct Format**
```
setar - mahoor - avaz - https://... - 0:10 - 1:49
setar,santoor - mahoor - avaz - https://... - 0:10 - 1:49
```

---

❌ **Inconsistent Names**
```
Setar - Mahoor - Avaz - https://... - 0:10 - 1:49
SETAR - MAHOOR - avaz - https://... - 2:00 - 3:30
```

✅ **Consistent Names**
```
setar - mahoor - avaz - https://... - 0:10 - 1:49
setar - mahoor - avaz - https://... - 2:00 - 3:30
```

---

❌ **Invalid Time Format**
```
setar - mahoor - avaz - https://... - 10 seconds - 1 minute
setar - mahoor - avaz - https://... - 0.10 - 1.49
```

✅ **Valid Time Format**
```
setar - mahoor - avaz - https://... - 0:10 - 1:49
setar - mahoor - avaz - https://... - 1:15:30 - 1:20:00
```

## Code of Conduct

- Be respectful of copyright and licensing
- Provide accurate classifications
- Verify entries before submitting
- Report issues or errors you find
- Help maintain dataset quality


**Thank you for contributing to Persian music research and preservation!** 🎵

Your contributions help advance machine learning research in Persian classical music and preserve this rich cultural heritage.
