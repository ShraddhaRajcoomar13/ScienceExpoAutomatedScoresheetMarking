# Repository Discovery Map

> **Agent Instructions:** Read **Section 1 (Module Directory)** first to locate the relevant file by purpose. Consult **Section 2 (Symbol Index)** to identify class/function names and line ranges before inspecting **Section 3 (Logic & Call Graph)** or opening source files.

---

## 1. Module Directory (Purpose First)

| Module | Primary Purpose | Classes | Functions | Config/Vars |
| :--- | :--- | :---: | :---: | :---: |
| `debug_awards.py` | Configuration / script module (debug_awards). | 0 | 0 | 0 |
| `eskom_scoresheet_new/analytics.py` | Dashboard statistics: counts, distributions, and per-group averages over | 0 | 2 | 0 |
| `eskom_scoresheet_new/awards.py` | Award Recommendation Engine. | 0 | 16 | 4 |
| `eskom_scoresheet_new/clearexcel.py` | Configuration / script module (clearexcel). | 0 | 0 | 2 |
| `eskom_scoresheet_new/clearfiles.py` | Provides function(s): remove_readonly. | 0 | 1 | 2 |
| `eskom_scoresheet_new/config.py` | Application configuration. | 1 | 1 | 3 |
| `eskom_scoresheet_new/copyfiles.py` | Provides function(s): build_local_index, copy_new_files. | 0 | 2 | 3 |
| `eskom_scoresheet_new/excel_writer.py` | Builds JudgingResults.xlsx from a list of ProcessedRecord. | 0 | 15 | 7 |
| `eskom_scoresheet_new/judged.py` | Configuration / script module (judged). | 0 | 0 | 20 |
| `eskom_scoresheet_new/logger.py` | Centralised logging setup. | 0 | 2 | 1 |
| `eskom_scoresheet_new/main.py` | Entry point. Orchestrates the full pipeline: | 0 | 3 | 1 |
| `eskom_scoresheet_new/models.py` | Pydantic models shared across the pipeline. | 6 | 1 | 1 |
| `eskom_scoresheet_new/ocr.py` | Gemini OCR + structured extraction for one score sheet image. | 1 | 0 | 5 |
| `eskom_scoresheet_new/reports.py` | JSON backups (validated_records.json / failed_records.json) and the | 0 | 2 | 0 |
| `eskom_scoresheet_new/sharecheck.py` | Configuration / script module (sharecheck). | 0 | 0 | 4 |
| `eskom_scoresheet_new/tests/conftest.py` | Provides function(s): make_record, sample_record. | 0 | 2 | 0 |
| `eskom_scoresheet_new/tests/test_awards.py` | Provides function(s): test_best_overall_high_school_orders_by_score, test_best_overall_primary_only_includes_primary_grades, test_female_learner_award_uses_loaded_data_gender, test_female_learner_award_only_uses_solo_female_projects. | 0 | 11 | 0 |
| `eskom_scoresheet_new/tests/test_excel.py` | Provides function(s): test_build_workbook_creates_expected_sheets, test_folder_sheet_sorted_by_project_number, test_invalid_records_excluded_from_workbook, test_gold_sheet_only_contains_gold_medalists. | 0 | 9 | 0 |
| `eskom_scoresheet_new/tests/test_ocr.py` | Provides function(s): _install_fake_genai, sample_image, test_extract_parses_valid_response, test_extract_handles_malformed_json. | 0 | 7 | 1 |
| `eskom_scoresheet_new/tests/test_reports.py` | Provides function(s): test_write_json_backups_splits_valid_and_invalid, test_write_json_backups_appends_failed_records, test_write_json_backups_appends_validated_records, test_write_summary_report_contains_key_sections. | 0 | 5 | 0 |
| `eskom_scoresheet_new/tests/test_utils.py` | Provides function(s): test_list_images_includes_heic_files, test_discover_judging_folders_creates_missing_dirs. | 0 | 2 | 0 |
| `eskom_scoresheet_new/tests/test_validator.py` | Provides function(s): test_valid_record_passes, test_missing_learner_name_is_invalid, test_missing_judge_is_invalid, test_missing_convener_is_manual_review_not_invalid. | 0 | 13 | 0 |
| `eskom_scoresheet_new/tmp_debug_awards.py` | Configuration / script module (tmp_debug_awards). | 0 | 0 | 0 |
| `eskom_scoresheet_new/utd.py` | Configuration / script module (utd). | 0 | 0 | 6 |
| `eskom_scoresheet_new/utils.py` | Small shared helpers used by more than one module. | 0 | 4 | 1 |
| `eskom_scoresheet_new/validator.py` | Validation rules for a ProcessedRecord. | 0 | 7 | 2 |
| `repo_map.py` | Provides function(s): first_line_doc, infer_purpose_from_ast, extract_logic_summary, format_args. | 0 | 6 | 1 |

---

## 2. Symbol Index (Names, Signatures & Locations)

### `eskom_scoresheet_new/analytics.py`
*Dashboard statistics: counts, distributions, and per-group averages over*

- **FUNC** `_avg(values)` (L13-L14) — No description provided.
- **FUNC** `build_dashboard_stats(records, batch_meta)` (L17-L83) — No description provided.

### `eskom_scoresheet_new/awards.py`
*Award Recommendation Engine.*

- **VAR** `LOOKUP_COLUMNS` (L25): `['School', 'Quintile', 'RaceL1', 'RaceL2', 'Gender`
- **VAR** `PRIMARY_GRADES` (L34): `set(range(4, 8))`
- **VAR** `HIGH_SCHOOL_GRADES` (L35): `set(range(8, 13))`
- **VAR** `TOP_N` (L37): `5`
- **FUNC** `_rank_entries(records, reasoning_fn, top_n)` (L40-L56) — No description provided.
- **FUNC** `_best_overall(records, grade_filter)` (L59-L67) — No description provided.
- **FUNC** `_is_female_gender(value)` (L70-L76) — No description provided.
- **FUNC** `_is_missing_value(value)` (L79-L86) — No description provided.
- **FUNC** `_is_solo_female_project(row)` (L89-L110) — No description provided.
- **FUNC** `_parse_quintile(value)` (L113-L134) — No description provided.
- **FUNC** `_load_master_lookup()` (L137-L181) — No description provided.
- **FUNC** `_female_learner_award(records)` (L184-L239) — No description provided.
- **FUNC** `_top_quintile_best_performers(records, grade_filter)` (L242-L318) — No description provided.
- **FUNC** `_best_energy_engineering(records)` (L321-L330) — No description provided.
- **FUNC** `_most_innovative(records)` (L333-L339) — No description provided.
- **FUNC** `_best_scientific_method(records)` (L342-L348) — No description provided.
- **FUNC** `_best_interview(records)` (L351-L357) — No description provided.
- **FUNC** `_best_written_presentation(records)` (L360-L366) — No description provided.
- **FUNC** `build_award_recommendations(records)` (L369-L381) — No description provided.
- **FUNC** `detect_special_recognition_flags(record)` (L384-L410) — 'Suggested Intelligence' pattern flags for one record — used by

### `eskom_scoresheet_new/clearexcel.py`
*Configuration / script module (clearexcel).*

- **VAR** `file_path` (L4): `'C:\\Users\\Shraddha\\Downloads\\eskom_scoresheet_`
- **VAR** `wb` (L7): `openpyxl.load_workbook(file_path)`

### `eskom_scoresheet_new/clearfiles.py`
*Provides function(s): remove_readonly.*

- **VAR** `input_directory` (L6): `'C:\\Users\\Shraddha\\Downloads\\eskom_scoresheet_`
- **VAR** `subfolders_to_delete` (L9): `['processed', 'errors', 'logs']`
- **FUNC** `remove_readonly(func, path, excinfo)` (L11-L14) — Clear the readonly bit and reattempt the removal

### `eskom_scoresheet_new/config.py`
*Application configuration.*

- **VAR** `VALID_CATEGORIES` (L16): `{'ENG', 'SOC', 'PLA', 'PHY', 'MAT', 'EVS', 'ENP', `
- **VAR** `VALID_GRADES` (L21): `set(range(4, 13))`
- **VAR** `DEFAULT_JUDGING_FOLDERS` (L27): `[f'B-{i}' for i in VALID_CATEGORIES]`
- **CLASS** `Settings(BaseSettings)` (L30-L85) — Central, validated application configuration.
  - Attributes: `model_config, gemini_api_key, gemini_model, input_folder, output_folder, max_workers, ocr_confidence_threshold, log_level, api_max_retries, judging_folders`
  - Method `_validate_log_level(cls, v)` (L54-L59) — No description provided.
  - Method `workbook_path(self)` (L62-L63) — No description provided.
  - Method `validated_json_path(self)` (L66-L67) — No description provided.
  - Method `failed_json_path(self)` (L70-L71) — No description provided.
  - Method `summary_report_path(self)` (L74-L75) — No description provided.
  - Method `logs_folder(self)` (L78-L79) — No description provided.
  - Method `ensure_folders(self)` (L81-L85) — Create output-side folders. Per-judging-folder processed/errors/logs
- **FUNC** `get_settings()` (L88-L90) — Factory so tests can construct Settings without relying on a real .env.

### `eskom_scoresheet_new/copyfiles.py`
*Provides function(s): build_local_index, copy_new_files.*

- **VAR** `GOOGLE_INPUT` (L4): `Path('G:/My Drive/Expo/input')`
- **VAR** `LOCAL_INPUT` (L7): `Path('C:/Users/Shraddha/Downloads/eskom_scoresheet`
- **VAR** `STATUS_FOLDERS` (L11): `{'processed', 'errors', 'logs'}`
- **FUNC** `build_local_index()` (L14-L58) — Creates a set of files already accounted for locally.
- **FUNC** `copy_new_files()` (L61-L118) — No description provided.

### `eskom_scoresheet_new/excel_writer.py`
*Builds JudgingResults.xlsx from a list of ProcessedRecord.*

- **VAR** `logger` (L27): `get_logger(__name__)`
- **VAR** `HEADER_FILL` (L29): `PatternFill(start_color='1F4E78', end_color='1F4E7`
- **VAR** `HEADER_FONT` (L30): `Font(color='FFFFFF', bold=True)`
- **VAR** `SHEET_COLUMNS` (L32): `[('project_number', 'Project Number'), ('learner_n`
- **VAR** `MEDAL_WINNER_COLUMNS` (L58): `[('rank', 'Rank'), ('project_number', 'Project Num`
- **VAR** `OVERALL_RANKING_COLUMNS` (L72): `[('overall_rank', 'Overall Rank'), ('project_numbe`
- **VAR** `AWARD_COLUMNS` (L91): `[('rank', 'Rank'), ('project_number', 'Project Num`
- **FUNC** `_write_header(ws, columns)` (L104-L110) — No description provided.
- **FUNC** `_autosize(ws, columns)` (L113-L120) — No description provided.
- **FUNC** `_write_rows(ws, rows, columns)` (L123-L124) — No description provided.
- **FUNC** `_clear_sheet(ws)` (L127-L129) — No description provided.
- **FUNC** `_write_rows_to_sheet(ws, rows, columns, *, start_row, existing_project_numbers)` (L132-L153) — No description provided.
- **FUNC** `_project_sort_key(record)` (L156-L158) — No description provided.
- **FUNC** `_ensure_sheet(wb, title)` (L161-L164) — No description provided.
- **FUNC** `_write_folder_sheet(wb, folder_name, records)` (L167-L191) — No description provided.
- **FUNC** `_write_medal_sheet(wb, title, medal, records)` (L194-L206) — No description provided.
- **FUNC** `_write_overall_rankings(wb, records)` (L209-L278) — No description provided.
- **FUNC** `_write_award_recommendations(wb, records)` (L281-L306) — No description provided.
- **FUNC** `_write_dashboard(wb, records, batch_meta)` (L309-L343) — No description provided.
- **FUNC** `_add_charts(ws, anchors)` (L346-L370) — Attach a bar/pie chart per breakdown section, placed to the right
- **FUNC** `_write_loadeddata_sheet(wb, records, output_path)` (L373-L471) — Ensure a `LoadedData` sheet exists in the workbook.
- **FUNC** `build_workbook(records_by_folder, output_path, batch_meta)` (L474-L539) — Build a fresh workbook while preserving the externally connected LoadedData sheet.

### `eskom_scoresheet_new/judged.py`
*Configuration / script module (judged).*

- **VAR** `SOURCE_EXCEL` (L10): `'C:/Users/Shraddha/Downloads/eskom_scoresheet_newp`
- **VAR** `SERVICE_ACCOUNT_FILE` (L12): `'C:/Users/Shraddha/Downloads/eskom_scoresheet_newp`
- **VAR** `SPREADSHEET_ID` (L15): `'1jDMjJVvgD9DP9a3sOeTOyeClqzashfO9NvpJLG-Uyic'`
- **VAR** `WORKSHEET_NAME` (L17): `'Sheet1'`
- **VAR** `CATEGORY_SHEETS` (L19): `['B-AGR', 'B-ANI', 'B-BIO', 'B-COM', 'B-CHB', 'B-E`
- **VAR** `PROJECT_COLUMN` (L35): `'Project Number'`
- **VAR** `SCOPES` (L41): `['https://www.googleapis.com/auth/spreadsheets']`
- **VAR** `credentials` (L45): `Credentials.from_service_account_file(SERVICE_ACCO`
- **VAR** `client` (L50): `gspread.authorize(credentials)`
- **VAR** `spreadsheet` (L52): `client.open_by_key(SPREADSHEET_ID)`
- **VAR** `worksheet` (L54): `spreadsheet.worksheet(WORKSHEET_NAME)`
- **VAR** `project_numbers` (L62): `[]`
- **VAR** `existing` (L95): `worksheet.col_values(1)[1:]`
- **VAR** `existing` (L97): `[x.strip() for x in existing if x.strip()]`
- **VAR** `excel_counter` (L107): `Counter(project_numbers)`
- **VAR** `google_counter` (L108): `Counter(existing)`
- **VAR** `rows` (L143): `[[p] for p in project_numbers]`
- **VAR** `verify` (L154): `worksheet.col_values(1)[1:]`
- **VAR** `verify` (L156): `[x.strip() for x in verify if x.strip()]`
- **VAR** `verify_counter` (L162): `Counter(verify)`

### `eskom_scoresheet_new/logger.py`
*Centralised logging setup.*

- **VAR** `_CONFIGURED` (L16): `True`
- **FUNC** `configure_logging(logs_folder, level)` (L19-L48) — No description provided.
- **FUNC** `get_logger(name)` (L51-L52) — No description provided.

### `eskom_scoresheet_new/main.py`
*Entry point. Orchestrates the full pipeline:*

- **VAR** `logger` (L34): `get_logger(__name__)`
- **FUNC** `resolve_target_sheet_folder(record, fallback_folder)` (L37-L48) — No description provided.
- **FUNC** `process_image(client, image_path, folder_name, confidence_threshold)` (L51-L90) — No description provided.
- **FUNC** `run()` (L93-L224) — No description provided.

### `eskom_scoresheet_new/models.py`
*Pydantic models shared across the pipeline.*

- **VAR** `_PROJECT_NUMBER_RE` (L178): `re.compile('^([A-Za-z]*)0*([0-9]+)$')`
- **CLASS** `Medal(str, Enum)` (L21-L26) — No description provided.
  - Attributes: `GOLD, SILVER, BRONZE, HIGHLY_COMMENDED, NO_MEDAL`
- **CLASS** `ValidationStatus(str, Enum)` (L29-L32) — No description provided.
  - Attributes: `VALID, INVALID, MANUAL_REVIEW`
- **CLASS** `ScoreSheetExtraction(BaseModel)` (L35-L71) — Raw OCR extraction. All fields optional/nullable because OCR can miss
  - Attributes: `learner_names, grade, school, region, project_title, category, project_number, introduction_score, method_score, results_discussion_conclusion_score, originality_creativity_value_score, written_presentation_score, interview_score, initial_mark, final_score_after_discussion, judge_name, date, convener_name`
  - Method `_blank_to_none(cls, v)` (L68-L71) — No description provided.
- **CLASS** `OCRResult(BaseModel)` (L74-L81) — What ocr.py hands back to the pipeline for one image.
  - Attributes: `extraction, confidence, raw_response_text, attempts, error`
- **CLASS** `ValidationResult(BaseModel)` (L84-L92) — No description provided.
  - Attributes: `status, messages`
  - Method `is_usable(self)` (L89-L92) — Manual-review records still get written to the workbook (flagged),
- **CLASS** `ProcessedRecord(BaseModel)` (L95-L175) — Full row for one score sheet: extraction + pipeline metadata.
  - Attributes: `project_number, learner_names, grade, school, region, category, project_title, introduction_score, method_score, results_discussion_conclusion_score, originality_creativity_value_score, written_presentation_score, interview_score, initial_mark, final_score, judge_name, convener_name, medal, ocr_confidence, validation_status, validation_message, processed_timestamp, image_filename, source_folder`
  - Method `from_extraction(cls, extraction, *, confidence, image_path, source_folder)` (L128-L159) — No description provided.
  - Method `assign_medal(self)` (L161-L175) — No description provided.
- **FUNC** `_normalise_project_number(raw, category)` (L193-L209) — Normalise e.g. 'pla1' / 'PLA 001' / '12' into a sortable canonical

### `eskom_scoresheet_new/ocr.py`
*Gemini OCR + structured extraction for one score sheet image.*

- **VAR** `logger` (L28): `get_logger(__name__)`
- **VAR** `MAX_IMAGE_DIMENSION` (L30): `2048`
- **VAR** `EXTRACTION_PROMPT` (L39): `'You are an expert OCR and document information ex`
- **VAR** `_JSON_BLOCK_RE` (L230): `re.compile('\\{.*\\}', re.DOTALL)`
- **VAR** `_CONFIDENCE_RE` (L231): `re.compile('CONFIDENCE:\\s*([0-9]+(?:\\.[0-9]+)?)'`
- **CLASS** `GeminiOCRClient` (L234-L318) — Thin wrapper around google-genai so main.py never touches the SDK
  - Method `__init__(self, api_key, model, max_retries)` (L238-L243) — No description provided.
  - Method `_prepare_image(image)` (L246-L253) — No description provided.
  - Method `_call_model(self, image)` (L261-L265) — No description provided.
  - Method `extract(self, image_path)` (L267-L286) — Run OCR + extraction on a single image. Never raises — API and
  - Method `_parse_response(self, text, image_path)` (L288-L318) — No description provided.

### `eskom_scoresheet_new/reports.py`
*JSON backups (validated_records.json / failed_records.json) and the*

- **FUNC** `write_json_backups(all_records, validated_path, failed_path)` (L15-L49) — No description provided.
- **FUNC** `write_summary_report(all_records, batch_meta, output_path, *, input_folder, category_folders)` (L52-L150) — No description provided.

### `eskom_scoresheet_new/sharecheck.py`
*Configuration / script module (sharecheck).*

- **VAR** `source_excel` (L5): `'C:/Users/Shraddha/Downloads/eskom_scoresheet_newp`
- **VAR** `target_excel` (L6): `'G:/My Drive/Expo/ResMasterDraft.xlsx'`
- **VAR** `target_dir` (L9): `os.path.dirname(target_excel)`
- **VAR** `df_rankings` (L14): `pd.read_excel(source_excel, sheet_name='Overall Ra`

### `eskom_scoresheet_new/tests/conftest.py`
*Provides function(s): make_record, sample_record.*

- **FUNC** `make_record(**overrides)` (L11-L38) — No description provided.
- **FUNC** `sample_record()` (L42-L43) — No description provided.

### `eskom_scoresheet_new/tests/test_awards.py`
*Provides function(s): test_best_overall_high_school_orders_by_score, test_best_overall_primary_only_includes_primary_grades, test_female_learner_award_uses_loaded_data_gender, test_female_learner_award_only_uses_solo_female_projects.*

- **FUNC** `test_best_overall_high_school_orders_by_score()` (L8-L17) — No description provided.
- **FUNC** `test_best_overall_primary_only_includes_primary_grades()` (L20-L28) — No description provided.
- **FUNC** `test_female_learner_award_uses_loaded_data_gender(tmp_path, monkeypatch)` (L31-L83) — No description provided.
- **FUNC** `test_female_learner_award_only_uses_solo_female_projects(tmp_path, monkeypatch)` (L86-L137) — No description provided.
- **FUNC** `test_female_learner_award_uses_master_workbook_lookup(tmp_path, monkeypatch)` (L140-L165) — No description provided.
- **FUNC** `test_female_learner_award_flags_manual_designation_when_gender_missing(tmp_path, monkeypatch)` (L168-L174) — No description provided.
- **FUNC** `test_most_innovative_ranks_by_originality_score()` (L177-L183) — No description provided.
- **FUNC** `test_top_5_limit_enforced()` (L186-L192) — No description provided.
- **FUNC** `test_top_quintile_award_includes_quintile_1_to_4(tmp_path, monkeypatch)` (L195-L240) — No description provided.
- **FUNC** `test_special_recognition_flags_strong_interview_weak_writing()` (L243-L246) — No description provided.
- **FUNC** `test_special_recognition_flags_missing_signatures()` (L249-L253) — No description provided.

### `eskom_scoresheet_new/tests/test_excel.py`
*Provides function(s): test_build_workbook_creates_expected_sheets, test_folder_sheet_sorted_by_project_number, test_invalid_records_excluded_from_workbook, test_gold_sheet_only_contains_gold_medalists.*

- **FUNC** `test_build_workbook_creates_expected_sheets(tmp_path)` (L13-L32) — No description provided.
- **FUNC** `test_folder_sheet_sorted_by_project_number(tmp_path)` (L35-L48) — No description provided.
- **FUNC** `test_invalid_records_excluded_from_workbook(tmp_path)` (L51-L64) — No description provided.
- **FUNC** `test_gold_sheet_only_contains_gold_medalists(tmp_path)` (L67-L77) — No description provided.
- **FUNC** `test_rerun_appends_new_folder_rows_instead_of_replacing_previous_data(tmp_path)` (L80-L91) — No description provided.
- **FUNC** `test_overall_rankings_includes_lookup_metadata(tmp_path)` (L94-L118) — No description provided.
- **FUNC** `test_overall_rankings_rows_are_grouped_by_category(tmp_path)` (L121-L135) — No description provided.
- **FUNC** `test_build_workbook_keeps_two_judge_sheets_for_same_project(tmp_path)` (L138-L154) — No description provided.
- **FUNC** `test_resolve_target_sheet_folder_uses_project_category_prefix()` (L157-L159) — No description provided.

### `eskom_scoresheet_new/tests/test_ocr.py`
*Provides function(s): _install_fake_genai, sample_image, test_extract_parses_valid_response, test_extract_handles_malformed_json.*

- **VAR** `VALID_JSON_RESPONSE` (L39): `'\n{\n  "learner_names": "Jane Doe",\n  "grade": 1`
- **FUNC** `_install_fake_genai(response_text, raise_error)` (L12-L29) — No description provided.
- **FUNC** `sample_image(tmp_path)` (L33-L36) — No description provided.
- **FUNC** `test_extract_parses_valid_response(sample_image)` (L64-L72) — No description provided.
- **FUNC** `test_extract_handles_malformed_json(sample_image)` (L75-L82) — No description provided.
- **FUNC** `test_extract_handles_api_failure(sample_image)` (L85-L91) — No description provided.
- **FUNC** `test_extract_resizes_image_before_model_call(sample_image)` (L94-L104) — No description provided.
- **FUNC** `test_extract_handles_corrupted_image(tmp_path)` (L107-L115) — No description provided.

### `eskom_scoresheet_new/tests/test_reports.py`
*Provides function(s): test_write_json_backups_splits_valid_and_invalid, test_write_json_backups_appends_failed_records, test_write_json_backups_appends_validated_records, test_write_summary_report_contains_key_sections.*

- **FUNC** `test_write_json_backups_splits_valid_and_invalid(tmp_path)` (L9-L24) — No description provided.
- **FUNC** `test_write_json_backups_appends_failed_records(tmp_path)` (L27-L42) — No description provided.
- **FUNC** `test_write_json_backups_appends_validated_records(tmp_path)` (L45-L59) — No description provided.
- **FUNC** `test_write_summary_report_contains_key_sections(tmp_path)` (L62-L79) — No description provided.
- **FUNC** `test_write_summary_report_includes_error_folder_snapshot(tmp_path)` (L82-L106) — No description provided.

### `eskom_scoresheet_new/tests/test_utils.py`
*Provides function(s): test_list_images_includes_heic_files, test_discover_judging_folders_creates_missing_dirs.*

- **FUNC** `test_list_images_includes_heic_files(tmp_path)` (L6-L13) — No description provided.
- **FUNC** `test_discover_judging_folders_creates_missing_dirs(tmp_path)` (L16-L21) — No description provided.

### `eskom_scoresheet_new/tests/test_validator.py`
*Provides function(s): test_valid_record_passes, test_missing_learner_name_is_invalid, test_missing_judge_is_invalid, test_missing_convener_is_manual_review_not_invalid.*

- **FUNC** `test_valid_record_passes()` (L7-L11) — No description provided.
- **FUNC** `test_missing_learner_name_is_invalid()` (L14-L18) — No description provided.
- **FUNC** `test_missing_judge_is_invalid()` (L21-L24) — No description provided.
- **FUNC** `test_missing_convener_is_manual_review_not_invalid()` (L27-L30) — No description provided.
- **FUNC** `test_invalid_grade()` (L33-L37) — No description provided.
- **FUNC** `test_impossible_score_out_of_range()` (L40-L43) — No description provided.
- **FUNC** `test_final_score_out_of_range()` (L46-L49) — No description provided.
- **FUNC** `test_low_confidence_forces_manual_review()` (L52-L55) — No description provided.
- **FUNC** `test_initial_final_mismatch_flagged_manual_review()` (L58-L62) — No description provided.
- **FUNC** `test_unrecognised_category_is_manual_review()` (L65-L68) — No description provided.
- **FUNC** `test_find_duplicates_groups_by_project_and_judge()` (L71-L78) — No description provided.
- **FUNC** `test_resolve_duplicate_keeps_higher_confidence()` (L81-L86) — No description provided.
- **FUNC** `test_check_judge_score_consistency_marks_manual_review()` (L89-L98) — No description provided.

### `eskom_scoresheet_new/utd.py`
*Configuration / script module (utd).*

- **VAR** `file_path` (L3): `'output/JudgingResults.xlsx'`
- **VAR** `file_path2` (L4): `'output/Master.xlsx'`
- **VAR** `overall` (L6): `pd.read_excel(file_path, sheet_name='Overall Ranki`
- **VAR** `loaded` (L7): `pd.read_excel(file_path2, sheet_name='LoadedData')`
- **VAR** `score_lookup` (L10): `{}`
- **VAR** `final_scores` (L15): `[]`

### `eskom_scoresheet_new/utils.py`
*Small shared helpers used by more than one module.*

- **VAR** `IMAGE_EXTENSIONS` (L8): `{'.jpg', '.jpeg', '.png', '.tif', '.tiff', '.bmp',`
- **FUNC** `discover_judging_folders(root, expected, create_missing)` (L25-L42) — Return judging folders under `root`, creating missing ones when requested.
- **FUNC** `ensure_subfolders(folder)` (L45-L55) — Create processed/errors/logs subfolders under a judging folder and
- **FUNC** `list_images(folder)` (L58-L67) — Images directly inside `folder`, skipping processed/errors/logs
- **FUNC** `move_file(src, dest_folder)` (L70-L80) — Move a file into dest_folder, disambiguating name collisions so a

### `eskom_scoresheet_new/validator.py`
*Validation rules for a ProcessedRecord.*

- **VAR** `_DATE_FORMATS` (L19): `('%d/%m/%Y', '%Y-%m-%d', '%d-%m-%Y', '%d/%m/%y')`
- **VAR** `_SCORE_MAXIMUMS` (L21): `{'introduction_score': 12, 'method_score': 16, 're`
- **FUNC** `_parse_date(raw)` (L31-L37) — No description provided.
- **FUNC** `validate_record(record, raw_date)` (L40-L110) — Validate a single record. `raw_date` is the original OCR date string
- **FUNC** `_duplicate_key(record)` (L113-L116) — No description provided.
- **FUNC** `find_duplicates(records)` (L119-L130) — Group records by project number and judge name.
- **FUNC** `_completeness_score(record)` (L133-L135) — No description provided.
- **FUNC** `resolve_duplicate(candidates)` (L138-L146) — Pick the best record among duplicates by OCR confidence, then
- **FUNC** `check_judge_score_consistency(records)` (L149-L187) — Ensure that when multiple judge sheets exist for the same project

### `repo_map.py`
*Provides function(s): first_line_doc, infer_purpose_from_ast, extract_logic_summary, format_args.*

- **VAR** `SKIP_DIRS` (L4): `{'.git', '.venv', 'venv', '__pycache__', 'node_mod`
- **FUNC** `first_line_doc(node)` (L7-L11) — No description provided.
- **FUNC** `infer_purpose_from_ast(tree, path)` (L14-L28) — Fallback purpose inference if a module lacks a top-level docstring.
- **FUNC** `extract_logic_summary(stmts)` (L31-L76) — Extract structured logic signals and calls for Level 3 inspection.
- **FUNC** `format_args(args)` (L79-L91) — No description provided.
- **FUNC** `extract_var_names(targets)` (L94-L101) — No description provided.
- **FUNC** `build_repo_map(root, output_file)` (L104-L271) — No description provided.

---

## 3. Logic & Execution Breakdown (Inspect After Selecting Target)

### `eskom_scoresheet_new/analytics.py`
- `_avg` (L13-L14): **Flow:** branching | **Calls:** `round, sum`
- `build_dashboard_stats` (L17-L83): **Flow:** iteration, branching | **Calls:** `Counter, defaultdict, append, get, _avg, max`

### `eskom_scoresheet_new/awards.py`
- `_rank_entries` (L40-L56): **Flow:** iteration | **Calls:** `append, reasoning_fn`
- `_best_overall` (L59-L67): **Flow:** branching | **Calls:** `sort, _rank_entries`
- `_is_female_gender` (L70-L76): **Flow:** branching | **Calls:** `lower, strip`
- `_is_missing_value` (L79-L86): **Flow:** branching | **Calls:** `isna, strip`
- `_is_solo_female_project` (L89-L110): **Flow:** branching | **Calls:** `get, _is_female_gender, hasattr, _is_missing_value`
- `_parse_quintile` (L113-L134): **Flow:** branching, error-handling | **Calls:** `upper, startswith, isdigit, isna, strip`
- `_load_master_lookup` (L137-L181): **Flow:** iteration, branching, error-handling | **Calls:** `iterrows, cwd, exists, read_excel, get, upper`
- `_female_learner_award` (L184-L239): **Flow:** branching, iteration | **Calls:** `_load_master_lookup, sort, _rank_entries, upper, get, append`
- `_top_quintile_best_performers` (L242-L318): **Flow:** branching, iteration | **Calls:** `_load_master_lookup, sort, upper, get, _parse_quintile, append`
- `_best_energy_engineering` (L321-L330): **Flow:** sequential | **Calls:** `sort, _rank_entries, upper, strip`
- `_most_innovative` (L333-L339): **Flow:** sequential | **Calls:** `sort, _rank_entries`
- `_best_scientific_method` (L342-L348): **Flow:** sequential | **Calls:** `sort, _rank_entries`
- `_best_interview` (L351-L357): **Flow:** sequential | **Calls:** `sort, _rank_entries`
- `_best_written_presentation` (L360-L366): **Flow:** sequential | **Calls:** `sort, _rank_entries`
- `build_award_recommendations` (L369-L381): **Flow:** sequential | **Calls:** `_best_overall, _top_quintile_best_performers, _female_learner_award, _best_energy_engineering, _most_innovative, _best_scientific_method`
- `detect_special_recognition_flags` (L384-L410): **Flow:** branching | **Calls:** `append`

### `eskom_scoresheet_new/clearfiles.py`
- `remove_readonly` (L11-L14): **Flow:** sequential | **Calls:** `chmod, func`

### `eskom_scoresheet_new/config.py`
- `Settings._validate_log_level` (L54-L59): **Flow:** branching | **Calls:** `upper, ValueError` | Raises: `ValueError`
- `Settings.workbook_path` (L62-L63): **Flow:** sequential | **Calls:** `none`
- `Settings.validated_json_path` (L66-L67): **Flow:** sequential | **Calls:** `none`
- `Settings.failed_json_path` (L70-L71): **Flow:** sequential | **Calls:** `none`
- `Settings.summary_report_path` (L74-L75): **Flow:** sequential | **Calls:** `none`
- `Settings.logs_folder` (L78-L79): **Flow:** sequential | **Calls:** `none`
- `Settings.ensure_folders` (L81-L85): **Flow:** sequential | **Calls:** `mkdir`
- `get_settings` (L88-L90): **Flow:** sequential | **Calls:** `Settings`

### `eskom_scoresheet_new/copyfiles.py`
- `build_local_index` (L14-L58): **Flow:** iteration, branching | **Calls:** `iterdir, is_dir, is_file, rglob, add, exists`
- `copy_new_files` (L61-L118): **Flow:** iteration, branching | **Calls:** `build_local_index, rglob, relative_to, mkdir, copy2, add`

### `eskom_scoresheet_new/excel_writer.py`
- `_write_header` (L104-L110): **Flow:** iteration | **Calls:** `cell, Alignment`
- `_autosize` (L113-L120): **Flow:** iteration, branching | **Calls:** `get_column_letter, min, max`
- `_write_rows` (L123-L124): **Flow:** sequential | **Calls:** `_write_rows_to_sheet`
- `_clear_sheet` (L127-L129): **Flow:** branching | **Calls:** `delete_rows`
- `_write_rows_to_sheet` (L132-L153): **Flow:** iteration, branching | **Calls:** `get, upper, add, hasattr, cell, strip`
- `_project_sort_key` (L156-L158): **Flow:** sequential | **Calls:** `none`
- `_ensure_sheet` (L161-L164): **Flow:** branching | **Calls:** `create_sheet`
- `_write_folder_sheet` (L167-L191): **Flow:** branching | **Calls:** `_ensure_sheet, sorted, _write_rows_to_sheet, _autosize, _write_header, upper`
- `_write_medal_sheet` (L194-L206): **Flow:** iteration | **Calls:** `_ensure_sheet, _clear_sheet, _write_header, sort, _write_rows_to_sheet, _autosize`
- `_write_overall_rankings` (L209-L278): **Flow:** iteration, branching, error-handling | **Calls:** `_ensure_sheet, _clear_sheet, _write_header, sort, _write_rows_to_sheet, _autosize`
- `_write_award_recommendations` (L281-L306): **Flow:** iteration, branching | **Calls:** `_ensure_sheet, _clear_sheet, build_award_recommendations, items, cell, Font`
- `_write_dashboard` (L309-L343): **Flow:** iteration | **Calls:** `_ensure_sheet, _clear_sheet, build_dashboard_stats, Font, items, _add_charts`
- `_add_charts` (L346-L370): **Flow:** iteration, branching | **Calls:** `items, Reference, add_data, set_categories, add_chart, PieChart`
- `_write_loadeddata_sheet` (L373-L471): **Flow:** iteration, branching, error-handling | **Calls:** `iterrows, upper, max, get, _clear_sheet, create_sheet`
- `build_workbook` (L474-L539): **Flow:** branching, iteration, error-handling | **Calls:** `mkdir, Workbook, remove, exists, items, _write_medal_sheet`

### `eskom_scoresheet_new/logger.py`
- `configure_logging` (L19-L48): **Flow:** branching | **Calls:** `mkdir, getLogger, setLevel, Formatter, RotatingFileHandler, setFormatter`
- `get_logger` (L51-L52): **Flow:** sequential | **Calls:** `getLogger`

### `eskom_scoresheet_new/main.py`
- `resolve_target_sheet_folder` (L37-L48): **Flow:** branching | **Calls:** `upper, strip`
- `process_image` (L51-L90): **Flow:** branching | **Calls:** `monotonic, extract, from_extraction, info, assign_medal, validate_record`
- `run` (L93-L224): **Flow:** branching, iteration, error-handling, context/I-O | **Calls:** `ensure_folders, configure_logging, monotonic, isoformat, discover_judging_folders, GeminiOCRClient`

### `eskom_scoresheet_new/models.py`
- `ScoreSheetExtraction._blank_to_none` (L68-L71): **Flow:** branching | **Calls:** `strip`
- `ValidationResult.is_usable` (L89-L92): **Flow:** sequential | **Calls:** `none`
- `ProcessedRecord.from_extraction` (L128-L159): **Flow:** branching | **Calls:** `cls, ScoreSheetExtraction, _normalise_project_number`
- `ProcessedRecord.assign_medal` (L161-L175): **Flow:** branching | **Calls:** `none`
- `_normalise_project_number` (L193-L209): **Flow:** branching | **Calls:** `replace, match, groups, upper, strip`

### `eskom_scoresheet_new/ocr.py`
- `GeminiOCRClient.__init__` (L238-L243): **Flow:** sequential | **Calls:** `Client`
- `GeminiOCRClient._prepare_image` (L246-L253): **Flow:** branching | **Calls:** `resize, max, copy, convert`
- `GeminiOCRClient._call_model` (L261-L265): **Flow:** sequential | **Calls:** `generate_content`
- `GeminiOCRClient.extract` (L267-L286): **Flow:** error-handling | **Calls:** `_parse_response, open, load, _prepare_image, _call_model, error`
- `GeminiOCRClient._parse_response` (L288-L318): **Flow:** branching, error-handling | **Calls:** `search, OCRResult, warning, loads, ScoreSheetExtraction, group`

### `eskom_scoresheet_new/reports.py`
- `write_json_backups` (L15-L49): **Flow:** branching, error-handling | **Calls:** `mkdir, exists, write_text, model_dump, dumps, read_text`
- `write_summary_report` (L52-L150): **Flow:** iteration, branching | **Calls:** `sum, get, items, sorted, mkdir, write_text`

### `eskom_scoresheet_new/tests/conftest.py`
- `make_record` (L11-L38): **Flow:** sequential | **Calls:** `update, ProcessedRecord, assign_medal`
- `sample_record` (L42-L43): **Flow:** sequential | **Calls:** `make_record`

### `eskom_scoresheet_new/tests/test_awards.py`
- `test_best_overall_high_school_orders_by_score` (L8-L17): **Flow:** sequential | **Calls:** `build_award_recommendations, all, make_record`
- `test_best_overall_primary_only_includes_primary_grades` (L20-L28): **Flow:** sequential | **Calls:** `build_award_recommendations, make_record`
- `test_female_learner_award_uses_loaded_data_gender` (L31-L83): **Flow:** sequential | **Calls:** `chdir, mkdir, to_excel, build_award_recommendations, make_record, lower`
- `test_female_learner_award_only_uses_solo_female_projects` (L86-L137): **Flow:** sequential | **Calls:** `chdir, mkdir, to_excel, build_award_recommendations, make_record, lower`
- `test_female_learner_award_uses_master_workbook_lookup` (L140-L165): **Flow:** sequential | **Calls:** `chdir, mkdir, to_excel, build_award_recommendations, make_record, lower`
- `test_female_learner_award_flags_manual_designation_when_gender_missing` (L168-L174): **Flow:** sequential | **Calls:** `chdir, build_award_recommendations, make_record, lower`
- `test_most_innovative_ranks_by_originality_score` (L177-L183): **Flow:** sequential | **Calls:** `build_award_recommendations, make_record`
- `test_top_5_limit_enforced` (L186-L192): **Flow:** sequential | **Calls:** `build_award_recommendations, make_record`
- `test_top_quintile_award_includes_quintile_1_to_4` (L195-L240): **Flow:** sequential | **Calls:** `chdir, mkdir, to_excel, build_award_recommendations, all, make_record`
- `test_special_recognition_flags_strong_interview_weak_writing` (L243-L246): **Flow:** sequential | **Calls:** `make_record, detect_special_recognition_flags`
- `test_special_recognition_flags_missing_signatures` (L249-L253): **Flow:** sequential | **Calls:** `make_record, detect_special_recognition_flags`

### `eskom_scoresheet_new/tests/test_excel.py`
- `test_build_workbook_creates_expected_sheets` (L13-L32): **Flow:** sequential | **Calls:** `build_workbook, exists, load_workbook, issubset, make_record`
- `test_folder_sheet_sorted_by_project_number` (L35-L48): **Flow:** sequential | **Calls:** `build_workbook, load_workbook, sorted, make_record, cell`
- `test_invalid_records_excluded_from_workbook` (L51-L64): **Flow:** sequential | **Calls:** `make_record, build_workbook, load_workbook, cell`
- `test_gold_sheet_only_contains_gold_medalists` (L67-L77): **Flow:** sequential | **Calls:** `make_record, build_workbook, load_workbook, cell`
- `test_rerun_appends_new_folder_rows_instead_of_replacing_previous_data` (L80-L91): **Flow:** sequential | **Calls:** `build_workbook, load_workbook, make_record, cell`
- `test_overall_rankings_includes_lookup_metadata` (L94-L118): **Flow:** sequential | **Calls:** `mkdir, to_excel, build_workbook, load_workbook, DataFrame, cell`
- `test_overall_rankings_rows_are_grouped_by_category` (L121-L135): **Flow:** sequential | **Calls:** `build_workbook, load_workbook, sorted, make_record, cell`
- `test_build_workbook_keeps_two_judge_sheets_for_same_project` (L138-L154): **Flow:** sequential | **Calls:** `build_workbook, load_workbook, count, make_record, cell`
- `test_resolve_target_sheet_folder_uses_project_category_prefix` (L157-L159): **Flow:** sequential | **Calls:** `make_record, resolve_target_sheet_folder`

### `eskom_scoresheet_new/tests/test_ocr.py`
- `_install_fake_genai` (L12-L29): **Flow:** branching | **Calls:** `ModuleType, MagicMock, RuntimeError, SimpleNamespace`
- `sample_image` (L33-L36): **Flow:** sequential | **Calls:** `save, new`
- `test_extract_parses_valid_response` (L64-L72): **Flow:** sequential | **Calls:** `_install_fake_genai, GeminiOCRClient, extract`
- `test_extract_handles_malformed_json` (L75-L82): **Flow:** sequential | **Calls:** `_install_fake_genai, GeminiOCRClient, extract`
- `test_extract_handles_api_failure` (L85-L91): **Flow:** sequential | **Calls:** `_install_fake_genai, GeminiOCRClient, extract`
- `test_extract_resizes_image_before_model_call` (L94-L104): **Flow:** sequential | **Calls:** `_install_fake_genai, GeminiOCRClient, extract`
- `test_extract_handles_corrupted_image` (L107-L115): **Flow:** sequential | **Calls:** `write_bytes, _install_fake_genai, GeminiOCRClient, extract`

### `eskom_scoresheet_new/tests/test_reports.py`
- `test_write_json_backups_splits_valid_and_invalid` (L9-L24): **Flow:** sequential | **Calls:** `make_record, write_json_backups, loads, read_text`
- `test_write_json_backups_appends_failed_records` (L27-L42): **Flow:** sequential | **Calls:** `make_record, write_json_backups, loads, read_text`
- `test_write_json_backups_appends_validated_records` (L45-L59): **Flow:** sequential | **Calls:** `make_record, write_json_backups, loads, read_text`
- `test_write_summary_report_contains_key_sections` (L62-L79): **Flow:** sequential | **Calls:** `write_summary_report, read_text, make_record`
- `test_write_summary_report_includes_error_folder_snapshot` (L82-L106): **Flow:** sequential | **Calls:** `mkdir, write_text, write_summary_report, read_text, make_record`

### `eskom_scoresheet_new/tests/test_utils.py`
- `test_list_images_includes_heic_files` (L6-L13): **Flow:** sequential | **Calls:** `write_bytes, write_text, list_images`
- `test_discover_judging_folders_creates_missing_dirs` (L16-L21): **Flow:** sequential | **Calls:** `discover_judging_folders, is_dir`

### `eskom_scoresheet_new/tests/test_validator.py`
- `test_valid_record_passes` (L7-L11): **Flow:** sequential | **Calls:** `make_record, validate_record`
- `test_missing_learner_name_is_invalid` (L14-L18): **Flow:** sequential | **Calls:** `make_record, validate_record, any, lower`
- `test_missing_judge_is_invalid` (L21-L24): **Flow:** sequential | **Calls:** `make_record, validate_record`
- `test_missing_convener_is_manual_review_not_invalid` (L27-L30): **Flow:** sequential | **Calls:** `make_record, validate_record`
- `test_invalid_grade` (L33-L37): **Flow:** sequential | **Calls:** `make_record, validate_record, any, lower`
- `test_impossible_score_out_of_range` (L40-L43): **Flow:** sequential | **Calls:** `make_record, validate_record`
- `test_final_score_out_of_range` (L46-L49): **Flow:** sequential | **Calls:** `make_record, validate_record`
- `test_low_confidence_forces_manual_review` (L52-L55): **Flow:** sequential | **Calls:** `make_record, validate_record`
- `test_initial_final_mismatch_flagged_manual_review` (L58-L62): **Flow:** sequential | **Calls:** `make_record, validate_record, any`
- `test_unrecognised_category_is_manual_review` (L65-L68): **Flow:** sequential | **Calls:** `make_record, validate_record`
- `test_find_duplicates_groups_by_project_and_judge` (L71-L78): **Flow:** sequential | **Calls:** `make_record, find_duplicates`
- `test_resolve_duplicate_keeps_higher_confidence` (L81-L86): **Flow:** sequential | **Calls:** `make_record, resolve_duplicate`
- `test_check_judge_score_consistency_marks_manual_review` (L89-L98): **Flow:** sequential | **Calls:** `make_record, check_judge_score_consistency`

### `eskom_scoresheet_new/utils.py`
- `discover_judging_folders` (L25-L42): **Flow:** iteration, branching | **Calls:** `exists, is_dir, mkdir, append`
- `ensure_subfolders` (L45-L55): **Flow:** iteration | **Calls:** `values, mkdir`
- `list_images` (L58-L67): **Flow:** sequential | **Calls:** `sorted, iterdir, is_file, lower`
- `move_file` (L70-L80): **Flow:** iteration | **Calls:** `mkdir, exists, move`

### `eskom_scoresheet_new/validator.py`
- `_parse_date` (L31-L37): **Flow:** iteration, error-handling | **Calls:** `strptime`
- `validate_record` (L40-L110): **Flow:** branching, iteration | **Calls:** `items, sum, all, ValidationResult, append, getattr`
- `_duplicate_key` (L113-L116): **Flow:** sequential | **Calls:** `upper, strip`
- `find_duplicates` (L119-L130): **Flow:** iteration, branching | **Calls:** `append, items, setdefault, _duplicate_key`
- `_completeness_score` (L133-L135): **Flow:** sequential | **Calls:** `model_dump, sum, values`
- `resolve_duplicate` (L138-L146): **Flow:** sequential | **Calls:** `sorted, _completeness_score`
- `check_judge_score_consistency` (L149-L187): **Flow:** iteration, branching | **Calls:** `items, upper, append, join, strip, setdefault`

### `repo_map.py`
- `first_line_doc` (L7-L11): **Flow:** branching | **Calls:** `get_docstring, strip, splitlines`
- `infer_purpose_from_ast` (L14-L28): **Flow:** branching | **Calls:** `get_docstring, strip, join, splitlines`
- `extract_logic_summary` (L31-L76): **Flow:** iteration, branching | **Calls:** `walk, Module, fromkeys, append`
- `format_args` (L79-L91): **Flow:** branching | **Calls:** `extend, join, append`
- `extract_var_names` (L94-L101): **Flow:** iteration, branching | **Calls:** `append, extend, extract_var_names`
- `build_repo_map` (L104-L271): **Flow:** iteration, branching, error-handling | **Calls:** `resolve, sorted, extend, write_text, rglob, any`
