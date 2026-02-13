# Contributing to Persian Dastgah Dataset

Thank you for your interest in contributing to the Persian Dastgah Detection dataset! This guide will help you add new audio samples to the dataset.

## How to Contribute

The easiest way to contribute is by adding entries to the [`urls.txt`](urls.txt) file. Each entry represents a specific audio clip from a YouTube video that will be downloaded, trimmed, and added to the dataset.

## Entry Format

Each line in `urls.txt` follows this format:

```
mono|poly - dastgah - type - url - start - end
```

### Fields Explained

1. **mono|poly** (Monophonic/Polyphonic)
   - Use `monophonic` for solo performances (single instrument or voice)
   - Use `polyphonic` for ensemble or multi-instrument performances
   - Can abbreviate as `mono` or `poly`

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
# Mahoor examples
monophonic - mahoor - avaz - https://www.youtube.com/watch?v=gj8MGr1fOMI - 0:10 - 1:49
monophonic - mahoor - daramad - https://www.youtube.com/watch?v=gj8MGr1fOMI - 2:00 - 3:30
polyphonic - mahoor - chaharmezrab - https://www.youtube.com/watch?v=xyz789 - 0:15 - 2:45

# Shur examples
monophonic - shur - avaz - https://www.youtube.com/watch?v=abc123 - 1:00 - 3:20
polyphonic - shur - pishdaramad - https://www.youtube.com/watch?v=def456 - 0:00 - 1:30

# Segah examples
monophonic - segah - daramad - https://www.youtube.com/watch?v=ghi789 - 0:30 - 2:00
```

## Best Practices

### 1. Choose Quality Audio

- ✅ High-quality recordings
- ✅ Minimal background noise
- ✅ Clear, well-recorded performances
- ✅ Authentic traditional performances
- ❌ Avoid poor quality recordings
- ❌ Avoid recordings with excessive talking or interruptions

### 2. Accurate Time Ranges

- Start timing where the actual musical content begins
- End before any talking, applause, or silence
- Keep clips focused on a single modal section
- Typical clip length: 30 seconds to 3 minutes
- For avaz: capture complete phrases or sections

### 3. Proper Classification

**Dastgah/Avaz:**
- Double-check the modal system (consult the video description or title)
- Use standard names: mahoor, shur, segah, chahargah, homayoun, nava, rast-panjgah
- For avaz-e (sub-modes): use the full name (e.g., `abu-ata`, `bayat-e-tork`)

**Type:**
- Accurately identify the performance type
- When unsure, check the video description
- For mixed pieces, choose the predominant type

**Monophonic/Polyphonic:**
- Monophonic: Solo tar, setar, ney, voice, etc.
- Polyphonic: Any ensemble, accompaniment, or multi-instrument

### 4. File Organization

- Add comments to organize sections:
  ```
  # Mahoor - Monophonic
  monophonic - mahoor - avaz - https://... - 0:10 - 1:49
  monophonic - mahoor - daramad - https://... - 2:00 - 3:30

  # Mahoor - Polyphonic
  polyphonic - mahoor - pishdaramad - https://... - 0:15 - 2:45
  ```

- Group by dastgah or instrument
- Use blank lines to separate sections
- Add descriptive comments for special cases

### 5. Verify Before Submitting

Before adding entries, test them:

```bash
# Create a test file
cat > test.txt << 'EOF'
monophonic - mahoor - avaz - https://www.youtube.com/watch?v=... - 0:10 - 1:49
EOF

# Test with dry-run
python build_dataset.py test.txt --dry-run

# Test actual download
python build_dataset.py test.txt --yes

# Verify output
ls -lh dataset/monophonic/mahoor/avaz/
```

## Finding Persian Dastgah Videos

### Recommended YouTube Channels

- **Mahoor Institute** - High-quality traditional recordings
- **Radio Farhang** - Archive of Persian classical music
- **Nava** - Traditional music performances
- **University music departments** - Academic recordings

### Search Terms

- "ردیف موسیقی ایرانی" (Radif-e Musiqi-e Irani)
- "دستگاه [name]" (Dastgah [name])
- "آواز [dastgah]" (Avaz [dastgah])
- "[instrument] [dastgah]" (e.g., "tar mahoor", "setar shur")
- "استاد [name]" (Ostad [master's name])

### Trusted Sources

Look for performances by recognized masters:
- Mohammad Reza Shajarian (voice)
- Hossein Alizadeh (tar, setar)
- Kayhan Kalhor (kamancheh)
- Hassan Kasai (setar)
- Parviz Meshkatian (santur)
- And many others...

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
echo "monophonic - mahoor - avaz - https://... - 0:10 - 1:49" >> urls.txt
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

## Quality Guidelines

To maintain dataset quality, please ensure:

1. **Authenticity**: Only traditional Persian classical music
2. **Accuracy**: Correct dastgah and type classification
3. **Quality**: Clear, well-recorded audio
4. **Completeness**: All fields filled correctly
5. **No Duplicates**: Check existing entries first
6. **Licensing**: Only use videos that allow educational/research use

## Common Mistakes to Avoid

❌ **Wrong Format**
```
# Missing fields
monophonic - mahoor - https://... - 0:10 - 1:49

# Wrong separator (using comma instead of dash)
monophonic, mahoor, avaz, https://..., 0:10, 1:49
```

✅ **Correct Format**
```
monophonic - mahoor - avaz - https://... - 0:10 - 1:49
```

---

❌ **Inconsistent Names**
```
monophonic - Mahoor - Avaz - https://... - 0:10 - 1:49
monophonic - MAHOOR - avaz - https://... - 2:00 - 3:30
```

✅ **Consistent Names**
```
monophonic - mahoor - avaz - https://... - 0:10 - 1:49
monophonic - mahoor - avaz - https://... - 2:00 - 3:30
```

---

❌ **Invalid Time Format**
```
monophonic - mahoor - avaz - https://... - 10 seconds - 1 minute
monophonic - mahoor - avaz - https://... - 0.10 - 1.49
```

✅ **Valid Time Format**
```
monophonic - mahoor - avaz - https://... - 0:10 - 1:49
monophonic - mahoor - avaz - https://... - 1:15:30 - 1:20:00
```

## Dataset Statistics

Help us balance the dataset! Current priorities:

- [ ] More polyphonic examples
- [ ] Underrepresented dastgahs (nava, rast-panjgah)
- [ ] Different types (reng, zarbi, tasnif)
- [ ] Variety of instruments

## Questions?

If you have questions about:
- **Format**: Review the examples above
- **Classification**: Consult Persian music theory resources
- **Technical issues**: Check the [README.md](README.md)
- **Other**: Create an issue or ask the maintainer

## Code of Conduct

- Be respectful of copyright and licensing
- Provide accurate classifications
- Verify entries before submitting
- Report issues or errors you find
- Help maintain dataset quality


**Thank you for contributing to Persian music research and preservation!** 🎵

Your contributions help advance machine learning research in Persian classical music and preserve this rich cultural heritage.
