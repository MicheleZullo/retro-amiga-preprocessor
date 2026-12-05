#!/usr/bin/env python3
"""
Retro ROM Preprocessor - Production Pipeline
Engineered for multi-platform Amiga compilation pruning and playlist encapsulation.
"""

import os
import re
import json
import logging
import shutil
from pathlib import Path

# Set up structured, professional logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# Intelligent Language Mapping Matrix against "Dirty Data"
LANGUAGE_MAP = {
    "De": ["de", "germ", "german", "deutsch", "allemagne"],
    "En": ["en", "eng", "english", "englisch", "uk", "us", "usa"],
    "Fr": ["fr", "fra", "french", "francais"],
    "Es": ["es", "esp", "spanish", "spanisch", "spain"],
    "It": ["it", "ita", "italian", "italienisch", "italy"]
}

class RomPreprocessor:
    def __init__(self, config_path="config.json"):
        self.base_dir = Path(".").resolve()
        self.config = self._load_config(config_path)
        
        # Target input directory: Uses the current directory as standard root scan path!
        self.input_dir = self.base_dir / self.config.get("input_directory", ".")
        
        # Target output directory: Deployed ONE LEVEL ABOVE the input folder
        self.output_dir = self.input_dir.parent / self.config.get("output_directory", "Cleaned-Amiga-ROM-Library")
        
        self.data_folder_name = self.config.get("data_folder_name", ".disc")
        
        # Pipeline execution options
        self.dry_run = self.config.get("pipeline_options", {}).get("dry_run", True)
        self.exclude_demos = self.config.get("pipeline_options", {}).get("exclude_demos", True)
        self.tosec_index = {}

    def _load_config(self, path):
        """Loads the decoupled configuration layer or injects secure fallback defaults."""
        default_config = {
            "input_directory": ".",
            "output_directory": "Cleaned-Amiga-ROM-Library",
            "data_folder_name": ".disc",
            "sorting_rules": {
                "preferred_languages": ["De"],
                "platform_priority": ["CD32", "AGA", "CDTV", "OCS", "ECS"],
                "region_priority": ["PAL", "NTSC"]
            },
            "pipeline_options": {
                "dry_run": True,
                "generate_m3u": True,
                "exclude_demos": True
            }
        }
        try:
            if Path(path).exists():
                with open(path, "r", encoding="utf-8") as f:
                    return json.load(f)
            return default_config
        except Exception as e:
            logging.warning(f"Unable to parse config.json, loading safe defaults. Error: {e}")
            return default_config

    def parse_tosec_dat(self):
        """Scans the root directory for any TOSEC .dat file and builds a hybrid XML/TXT index."""
        dat_files = list(self.base_dir.glob("*.dat"))
        if not dat_files:
            logging.info("No TOSEC .dat file detected. Operating strictly via filename token heuristics.")
            return

        target_dat = dat_files[0]
        logging.info(f"TOSEC Database detected: '{target_dat.name}'. Parsing metadata catalog...")
        
        name_patterns = [
            re.compile(r'name\s+"([^"]+)"'),                
            re.compile(r'<description>([^<]+)</description>'), 
            re.compile(r'rom\s+name="([^"]+)"')              
        ]
        lang_pattern = re.compile(r'\((de|en|fr|es|it|m\d+|multi\d+)\)', re.IGNORECASE)
        
        try:
            with open(target_dat, "r", encoding="utf-8", errors="ignore") as f:
                for line in f:
                    full_tosec_name = None
                    for pattern in name_patterns:
                        match = pattern.search(line)
                        if match:
                            full_tosec_name = match.group(1)
                            break
                    
                    if full_tosec_name and (full_tosec_name.endswith(".adf") or "(" in full_tosec_name):
                        lang_match = lang_pattern.search(full_tosec_name)
                        
                        detected_lang = "En"
                        if lang_match:
                            tag = lang_match.group(1).lower()
                            if "de" in tag: detected_lang = "De"
                            elif "fr" in tag: detected_lang = "Fr"
                            elif "es" in tag: detected_lang = "Es"
                            elif "it" in tag: detected_lang = "It"
                        
                        clean_catalog_name = re.sub(r'\s*\(.*?\)\s*|\[.*?\]', ' ', full_tosec_name)
                        clean_catalog_name = re.sub(r'\s+', ' ', clean_catalog_name).strip()
                        
                        if clean_catalog_name.lower().endswith(".adf"):
                            clean_catalog_name = clean_catalog_name[:-4].strip()
                        
                        self.tosec_index[full_tosec_name.lower()] = (clean_catalog_name, detected_lang)
                        
            logging.info(f"TOSEC indexing successfully executed. Loaded {len(self.tosec_index)} entries.")
        except Exception as e:
            logging.error(f"Critical error parsing TOSEC database: {e}")
    def run_interactive_cli(self):
        """Launches a professional, localization-friendly Command Line Interface."""
        print("="*60)
        print("       RETRO ROM PREPROCESSOR - INTERACTIVE USER MATRIX")
        print("="*60)
        print("\nUSER CONFIGURATION & OPERATION GUIDE:")
        print("-"*58)
        print("1. Place this script inside your main project root folder.")
        print("2. The pipeline scans the current directory and all subfolders.")
        print("3. (OPTIONAL) Drop your official TOSEC .dat file directly next to")
        print("   this script to enable catalog-driven naming for .adf files.")
        print("4. The pipeline will automatically deploy the cleaned outputs to")
        print("   'Cleaned-Amiga-ROM-Library' ONE LEVEL ABOVE this folder")
        print("   to strictly prevent infinite recursive I/O loops.")
        print("-"*58 + "\n")
        
        # Fully accurate language selection guidance with fallback notice
        print("[1] Choose your language deployment mode:")
        print("    - Enter ONE language to keep ONLY that variant (e.g., 'de').")
        print("      Note: If your choice is missing, the engine preserves the English variant")
        print("            as a fallback to guarantee a 100% complete library.")
        print("    - Enter MULTIPLE languages to keep them as separate Steam entries (e.g., 'de en').")
        print("    - Type 'all' to preserve every available localization layer.")
        print("    - Available language codes: de, en, fr, es, it")        
        lang_input = input("    Your input [Default: de]: ").strip().lower()
        
        if not lang_input:
            user_languages = ["De"]
            keep_all = False
        elif lang_input == "all":
            user_languages = ["De", "En", "Fr", "Es", "It"]
            keep_all = True
        else:
            user_languages = [lang.capitalize() for lang in lang_input.split() if lang.capitalize() in LANGUAGE_MAP]
            if not user_languages: user_languages = ["De"]
            keep_all = len(user_languages) > 1

        self.config["sorting_rules"]["preferred_languages"] = user_languages
        self.config["pipeline_options"]["keep_all_languages"] = keep_all
        
        dr_input = input("\n[2] Execute in safe evaluation mode (Dry-Run)? (Y/N) [Default: Y]: ").strip().upper()
        self.dry_run = False if dr_input == "N" else True
        self.config["pipeline_options"]["dry_run"] = self.dry_run

        if keep_all or len(user_languages) > 1:
            print("\nSTEAM ROM MANAGER (SRM) INTEGRATION HINT:")
            print("-"*58)
            print("You have selected multiple language layers. To ensure perfect")
            print("artwork scraping AND clear visibility inside the Steam UI,")
            print("configure your SRM Parser with these explicit settings:")
            print("1. Executable Focus: Point your parser to scan '*.m3u' files.")
            print("2. Title Matcher: Use '${title}' for the scraping source.")
            print("3. Steam Display Name: Set this to '${parent}' inside SRM.")
            print("-"*58)

        print("\n" + "="*60)
        logging.info(f"Active Matrix: Priority Order {user_languages} | Keep All: {keep_all} | Dry-Run: {self.dry_run}")
        print("="*60 + "\n")

    def detect_language(self, file_path):
        """Isolates explicit localization metadata tokens within filenames."""
        name_lower = file_path.name.lower()
        
        if name_lower in self.tosec_index:
            return self.tosec_index[name_lower][1]

        for target_lang, aliases in LANGUAGE_MAP.items():
            for alias in aliases:
                pattern = r'[\b_\[\(\.-]' + re.escape(alias) + r'[\b_\]\)\.-]'
                if re.search(pattern, name_lower):
                    return target_lang
        return "En"

    def resolve_platform(self, file_path):
        """Deterministic Two-Tier verification mechanism isolating target platforms."""
        name_lower = file_path.name.lower()
        path_lower = str(file_path.parent).lower()
        platforms = self.config["sorting_rules"]["platform_priority"]
        
        for platform in platforms:
            if platform.lower() in path_lower:
                return platform.upper()
                
        for platform in platforms:
            if re.search(r'[\b_\[\(-]' + re.escape(platform.lower()) + r'[\b_\]\)-]', name_lower):
                return platform.upper()
                
        if "aga" in name_lower: return "AGA"
        if file_path.suffix.lower() == ".chd": return "CD32"
        return "OCS"

    def _check_disk_space(self, total_bytes_needed):
        """Validates if the target output drive has sufficient storage space available."""
        target_parent = self.output_dir.parent
        check_path = target_parent if target_parent.exists() else Path(".")
        
        try:
            total, used, free = shutil.disk_usage(check_path)
            if free < total_bytes_needed:
                needed_mb = total_bytes_needed / (1024 * 1024)
                free_mb = free / (1024 * 1024)
                logging.error("CRITICAL: Insufficient storage space on target drive!")
                logging.error(f"Required space: {needed_mb:.2f} MB | Available space: {free_mb:.2f} MB")
                return False
            return True
        except Exception as e:
            logging.warning(f"Storage capacity verification bypassed due to an I/O exception: {e}")
            return True
    def clean_game_title(self, file_path):
        """Deterministic Tokenization: Purges filesystem pollution into clean titles without stripping subtitles."""
        name_lower = file_path.name.lower()

        # ONLY use TOSEC name mapping if it is a floppy disk image (.adf) to protect CD32 filenames!
        if file_path.suffix.lower() == ".adf" and name_lower in self.tosec_index:
            name = self.tosec_index[name_lower][0]
        else:
            name = file_path.stem
        
        # Step 2: Bomb-proof bracket removal (Strips everything inside () and [] completely)
        name = re.sub(r'\(.*?\)|\[.*?\]', '', name)
        
        # Remove floppy and multidisk tags safely
        name = re.sub(r'_(Disk|Diskette|dsk|dk)\s*\d+[a-z]?', '', name, flags=re.IGNORECASE)
        name = re.sub(r'\(Disk\s*\d+\s*of\s*\d+\)', '', name, flags=re.IGNORECASE)

        # Remove typical Amiga metadata noise but PRESERVE hyphens and subtitle keywords
        tags_to_strip = [
            r'_v\d+(\.\d+)*[a-z]?', r'_AGA', r'_CD32', r'_CDTV', r'_OCS', r'_ECS',
            r'_(De|En|Fr|Es|It|Pl|Cz|Fi|Dk|Se)', r'_(PAL|NTSC)', r'_\d{4,4}',
            r'_(Files|Image|Compilation|Demo|Xmas|LatestDemo|PlayableDemo|Beta)',
            r'\b(special\s*edition|se|directors\s*cut|enhanced)\b'
        ]

        for tag in tags_to_strip:
            name = re.sub(tag, '', name, flags=re.IGNORECASE)

        # Split CamelCase carefully (e.g., 'TowerAssault' -> 'Tower Assault')
        name = re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', name)
        
        # Replace underscores with spaces but preserve hyphens for subtitle integrity
        name = name.replace('_', ' ')
        name = re.sub(r'\b(the)\b', '', name, flags=re.IGNORECASE)
        name = re.sub(r'\s+', ' ', name).strip()
        return name.title()

    def calculate_file_score(self, file_path):
        """Computes structural positions against preference matrices to identify the winner."""
        name_lower = file_path.name.lower()
        suffix = file_path.suffix.lower()

        lang_prio = self.config["sorting_rules"]["preferred_languages"]
        plat_prio = self.config["sorting_rules"]["platform_priority"]
        reg_prio = self.config["sorting_rules"]["region_priority"]

        detected_lang = self.detect_language(file_path)
        detected_plat = self.resolve_platform(file_path)

        # 1. HARDWARE QUALITY TIERS (THE ULTIMATE DECIDER)
        if detected_plat == "CD32" and suffix == ".chd":
            hardware_rank = 0   
        elif detected_plat == "CDTV" and suffix == ".chd":
            hardware_rank = 1   
        elif detected_plat == "AGA" and suffix == ".lha":
            hardware_rank = 2   
        elif detected_plat == "OCS" and suffix == ".lha":
            hardware_rank = 3   
        elif suffix == ".adf":
            hardware_rank = 4   
        else:
            hardware_rank = 99

        # 2. LANGUAGE TIERS (ONLY RELEVANT WITHIN THE SAME HARDWARE TIER)
        try:
            lang_score = lang_prio.index(detected_lang)
        except ValueError:
            lang_score = len(lang_prio) if detected_lang == "En" else 99

        # 3. REGION MATCHING order
        region_score = 99
        for idx, reg in enumerate(reg_prio):
            if reg.lower() in name_lower:
                region_score = idx
                break

        # 4. REVISION INDEX
        v_match = re.search(r'_v(\d+)\.(\d+)', name_lower)
        version_score = float(f"{v_match.group(1)}.{v_match.group(2)}") if v_match else 1.0

        return (hardware_rank, lang_score, region_score, -version_score)

    def run_pipeline(self):
        """Executes the pipeline operation sequence."""
        if not self.input_dir.exists():
            logging.error(f"Input source folder '{self.input_dir.name}' not found. Pipeline halted.")
            return

        self.parse_tosec_dat()
        self.run_interactive_cli()

        valid_extensions = ["*.lha", "*.LHA", "*.chd", "*.CHD", "*.adf", "*.ADF"]
        raw_staged_files = []
        for ext in valid_extensions:
            raw_staged_files.extend([
                f for f in self.input_dir.rglob(ext) 
                if "Cleaned-Amiga-ROM-Library" not in str(f.parent)
            ])

        logging.info(f"Staging complete. Indexed {len(raw_staged_files)} raw archive blocks in memory.")

        game_groups = {}
        for file_path in raw_staged_files:
            if self.exclude_demos and any(x in file_path.name.lower() for x in ["demo", "rolling", "playable"]):
                continue

            clean_title = self.clean_game_title(file_path)
            lang = self.detect_language(file_path)

            if not self.config["pipeline_options"]["keep_all_languages"]:
                group_key = clean_title
            else:
                full_lang_labels = {"De": "German", "En": "English", "Fr": "French", "Es": "Spanish", "It": "Italian"}
                label = full_lang_labels.get(lang, "Universal")
                group_key = f"{clean_title} ({label})"

            if group_key not in game_groups:
                game_groups[group_key] = []
            game_groups[group_key].append(file_path)

        # PRE-FLIGHT STORAGE ANALYSIS LAYER
        total_bytes_needed = 0
        deployment_plan = []

        for unique_title, files in game_groups.items():
            files.sort(key=self.calculate_file_score)
            best_file = files[0]
            suffix = best_file.suffix.lower()

            if suffix == ".adf":
                base_name = re.sub(r'_(Disk|Diskette|dsk|dk)\s*\d+[a-z]?', '', best_file.stem, flags=re.IGNORECASE)
                files_to_copy = [f for f in files if base_name in f.stem and f.suffix.lower() == ".adf"]
                for f in files_to_copy:
                    total_bytes_needed += f.stat().st_size
                deployment_plan.append((unique_title, "floppy", files_to_copy, suffix))
            else:
                total_bytes_needed += best_file.stat().st_size
                deployment_plan.append((unique_title, "standalone", best_file, suffix))

        logging.info(f"Storage analysis: Total deployment payload size is {total_bytes_needed / (1024 * 1024):.2f} MB.")
        if not self._check_disk_space(total_bytes_needed):
            if not self.dry_run:
                logging.error("Pipeline execution aborted due to critical storage constraints.")
                return
            else:
                logging.warning("[DRY-RUN] Storage limit exceeded, but execution proceeds for evaluation purposes.")

        logging.info(f"Processing {len(game_groups)} unique targets for deployment...")

        # EXECUTION LOOP USING PRE-CALCULATED PLAN
        for item in deployment_plan:
            unique_title = item[0]
            mode = item[1]
            
            if mode == "floppy":
                files_to_copy = item[2]
                suffix = item[3]
                
                if self.dry_run:
                    logging.info(f"[DRY-RUN] Floppy Target: '{unique_title}' -> Creating .m3u for {[f.name for f in files_to_copy]}")
                    continue

                game_folder = self.output_dir / unique_title
                game_folder.mkdir(parents=True, exist_ok=True)
                disc_folder = game_folder / self.data_folder_name
                disc_folder.mkdir(exist_ok=True)

                for current_file in files_to_copy:
                    try:
                        shutil.copy2(current_file, disc_folder / current_file.name)
                    except Exception as e:
                        logging.error(f"File copy exception for {current_file.name}: {e}")

                if self.config["pipeline_options"].get("generate_m3u", True):
                    pure_playlist_name = re.sub(r'\s*\(German\)|\s*\(English\)|\s*\(French\)|\s*\(Spanish\)|\s*\(Italian\)|\s*\(Universal\)', '', unique_title)
                    m3u_path = game_folder / f"{pure_playlist_name}.m3u"
                    with open(m3u_path, "w", encoding="utf-8") as m3u:
                        for current_file in files_to_copy:
                            m3u.write(f"./{self.data_folder_name}/{current_file.name}\n")
            else:
                best_file = item[2]
                suffix = item[3]
                pure_filename = re.sub(r'\s*\(German\)|\s*\(English\)|\s*\(French\)|\s*\(Spanish\)|\s*\(Italian\)|\s*\(Universal\)', '', unique_title)
                clean_target_name = f"{pure_filename}{suffix}"

                if self.dry_run:
                    logging.info(f"[DRY-RUN] Standalone Target: '{unique_title}' -> Deploying cleaned binary: {clean_target_name}")
                    continue

                game_folder = self.output_dir / unique_title
                game_folder.mkdir(parents=True, exist_ok=True)
                
                try:
                    shutil.copy2(best_file, game_folder / clean_target_name)
                except Exception as e:
                    logging.error(f"File copy exception for {clean_target_name}: {e}")

        if not self.dry_run:
            logging.info(f"ETL pipeline complete. Library deployed to: {self.output_dir}")

if __name__ == "__main__":
    preprocessor = RomPreprocessor()
    preprocessor.run_pipeline()
