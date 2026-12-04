# retro-rom-preprocessor

WORK IN PROGRESS

A data pipeline designed to preprocess, clean, and optimize legacy Amiga ROM collections for seamless Steam ROM Manager integration.

This production-ready ETL (Extract, Transform, Load) data pipeline is designed to clean, curate, and optimize massive, multi-platform emulation archives (such as large-scale Amiga WHDLoad collections). 

The tool programmatically distills chaotic, multi-gigabyte source data into a duplicate-free library structured specifically for frontend managers like the Steam ROM Manager using playlist encapsulation (`.m3u`).

## The Challenge & Solution

### The Problem
Monolithic retro game archives exhibit high data redundancy. A single game title often features multiple filesystem permutations consisting of conflicting hardware platforms (`_CD32`, `_AGA`, `_CDTV`), region splits (`_PAL`, `_NTSC`), and localizations (`_De`, `_Fr`, `_Es`). 

Importing these raw files directly into a frontend causes two critical issues:
1. **Library Inflation:** User interfaces get flooded with near-identical clones and duplicates of the same game.
2. **Metadata Scraper Failure:** Cryptic database versioning tags (e.g., `_v1.3_0998`) break automated string matching, leading to missing artwork and broken titles.

### The Solution
This preprocessor acts as an automated curation pipeline. It parses complex filenames, evaluates hardware and language metadata patterns via a hierarchical rule engine, and restructures the filesystem into a decoupled layout:

* Automatically retains only the technologically superior version and the user's preferred language variant per game, purging all unwanted clones.
* Moves the selected file into a dedicated subdirectory (`.disc`) and exposes a single, human-readable `.m3u` playlist named after the clean game title. 
* Enables downstream tools like the Steam ROM Manager to achieve a high artwork scraping match rate while keeping the user interface clean.

## Architectural Features
* **Decoupled Configuration Layer:** Zero hardcoded constants. All filtering heuristics, language preferences, and platform priorities are managed via a dynamic, configurable matrix.
* **Idempotent I/O and Defensive Programming:** Features a comprehensive `dry_run` mode allowing users to safely preview all planned filesystem operations and file selection trees before execution.
* **Deterministic Tokenization:** Utilizes regular expression parsing to safely strip versioning metadata pollution while maintaining strict uniqueness constraint rules for the output files.

## Platform Detection and Fallback Architecture
To ensure the pipeline remains resilient against unorganized or flat source directories, the platform detection engine operates on a deterministic two-tier verification strategy:

1. **Path-Context Resolution (Tier 1):** The engine dynamically inspects the parent directory tree. If an explicit system identifier (such as `Amiga_CD32` or `CDTV`) is present in the path string, the file automatically inherits this hardware context.
2. **Token-Pattern Matching (Tier 2):** If files are consolidated into a single flat directory, the pipeline falls back to a case-insensitive regular expression scanner. It isolates specific hardware identifiers within the filename (e.g., `_CD32`, `[CDTV]`) to derive the target platform.
3. **Collision Strategy:** In cases where identical file extensions and structural names are detected without distinguishing hardware tokens, a deterministic collision handler logs a warning and preserves the first occurrence to prevent data corruption.

## Configuration (`config.json`)

The pipeline is completely generic and managed via an external configuration layer. To configure the preprocessor, copy the provided `config.json.example` to `config.json` and adjust the local directory paths and priorities:

```json
{
  "input_directory": "path/to/your/raw/amiga/archive",
  "output_directory": "path/to/cleaned/steam/library",
  "data_folder_name": ".disc",
  "sorting_rules": {
    "preferred_language": "De",
    "fallback_languages": ["En"],
    "platform_priority": ["CD32", "AGA", "CDTV", "OCS", "ECS"],
    "region_priority": ["PAL", "NTSC"]
  },
  "pipeline_options": {
    "dry_run": true,
    "generate_m3u": true,
    "sanitize_names": true,
    "exclude_demos": true,
    "enable_sha256_deduplication": true
  }
}
```
