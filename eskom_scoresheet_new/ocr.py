"""
Gemini OCR + structured extraction for one score sheet image.

Two-step prompt (transcribe verbatim, then extract to the flat JSON
schema) matching the approach already prototyped in the base notebook.
Retries on transient API errors via tenacity; a low-confidence result is
retried once by the caller (main.py), per spec ("if confidence < 90%,
retry once; if still below threshold, flag for manual review").
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from PIL import Image
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

from logger import get_logger
from models import OCRResult, ScoreSheetExtraction

logger = get_logger(__name__)

MAX_IMAGE_DIMENSION = 2048

try:
    from pillow_heif import register_heif_opener
except ImportError:  # pragma: no cover - optional dependency on some environments
    register_heif_opener = None
else:
    register_heif_opener()

EXTRACTION_PROMPT = """You are an expert OCR and document information extraction system for handwritten
Eskom Expo score sheets.

Your highest priority is ACCURACY and SAFE FAILURE.

NEVER GUESS, RECONSTRUCT, CORRECT, OR COMPLETE handwriting that is not clearly
visible. An incorrect value is worse than a null value.

STEP 1 — IMAGE VALIDATION AND OCR

First inspect the image for:

- Rotation or sideways orientation
- Significant skew
- Cropping or missing page edges
- Blurred or unreadable handwriting
- Erasures or crossed-out values
- Stains or markings obscuring handwriting
- Ambiguous characters

If the document is rotated, mentally orient it correctly before reading it.

If a value is partially cropped, obscured, erased, crossed out, or genuinely
ambiguous, DO NOT infer what the writer intended. Treat the value as unreadable
and return null for that field.

Transcribe the visible content exactly.

OCR RULES:

- Preserve spelling, capitalization and punctuation.
- Preserve handwritten and typed text.
- Do not correct spelling.
- Do not interpret what a person "probably" wrote.
- Do not reconstruct erased characters.
- Do not use faint impressions left by erased writing as evidence of a value.
- Do not convert an ambiguous character into the most likely number.
- If a character could reasonably be more than one character, treat it as
  ambiguous.
- Do not infer missing characters from context.
- Do not infer a value from the expected score range.
- Do not infer a value from other fields.
- Do not infer a learner name from a project title or other text.
- Ignore logos, decorative graphics, borders and watermarks unless they contain
  meaningful filled-in information.

IMPORTANT:
A blank, erased, crossed-out, obscured, cropped or ambiguous field MUST be
treated as null during structured extraction.

STEP 2 — STRUCTURED EXTRACTION

Using ONLY information that is visibly and unambiguously present in the image,
extract values into the JSON schema below.

GENERAL EXTRACTION RULES:

- Return ONLY valid JSON.
- Do not return markdown.
- Do not return explanations.
- Do not return code fences.
- Do not add keys.
- Include every key in the schema.
- If a field is blank, missing, illegible, cropped, erased, crossed out,
  obscured, or ambiguous, return null.
- Do not hallucinate values.
- Do not guess.
- Do not correct OCR based on what you think the value should be.
- Do not extract labels, headings, scoring instructions or template text as
  values.
- Only extract information that has actually been filled in by a person.
- Preserve extracted text exactly as written.
- Do not normalize names.
- Do not normalize spelling.
- Do not change dates into another format.
- Do not invent punctuation.
- Use JSON numbers for numeric fields, not strings.

LEARNER NAMES:

- Extract every learner name that is visibly written.
- If multiple learner names are present, return them in their written order.
- Separate multiple learner names using a semicolon followed by a space:
  "Name 1; Name 2; Name 3"
- Do NOT use commas to separate learner names.
- Do NOT merge multiple learners into one name.
- Do NOT infer missing learner names.
- If no learner name can be read reliably, return null.

SCHOOL:

- There is NO school field in this score sheet.
- Do NOT attempt to extract a school value.
- Do NOT add a "school" key to the JSON.

NUMERIC SCORE RULES:

For every score field:

- Extract only a clearly visible numeric value.
- Do not guess between visually similar digits.
- If a digit could be either 1/7, 3/8, 5/6, 6/8, etc., return null.
- Do not use the expected score range to decide which digit the writer intended.
- Do not use surrounding scores to guess an ambiguous score.
- If any digit in a multi-digit number is ambiguous, return null for the
  entire numeric field.
- Do not interpret erased digit impressions as valid digits.
- Do not reconstruct a number from a partially cropped field.

SCORE RANGE VALIDATION:

If a clearly visible score is outside the valid range for that field, do NOT
change it to a value that appears more reasonable.

Return the visibly written value only if it can be read clearly. Otherwise return
null.

CROPPED DOCUMENTS:

If any required field is partially outside the image or the page is visibly
cropped:

- Do not infer the missing value.
- Return null for the affected field.
- Do not reconstruct missing text from surrounding information.

ERASURES AND CORRECTIONS:

If handwriting has been erased:

- Ignore the erased impression.
- Do not treat residual pencil/pen impressions as the intended value.
- If the remaining visible writing is not unambiguous, return null.

If a value is crossed out:

- Treat the crossed-out value as invalid.
- Do not extract it unless an un-crossed replacement is clearly written.
- If the replacement is ambiguous, return null.

ROTATION:

Orientation must not change the extracted value.

Read the document after mentally correcting its orientation. Do not interpret
characters based on their rotated appearance.

CONFIDENCE:

After the JSON object, output exactly one additional line:

CONFIDENCE: <number>

where <number> is an integer from 0 to 100.

Confidence must represent confidence that ALL extracted fields are correct.

Use lower confidence when:

- handwriting is difficult to read
- one or more characters are ambiguous
- the image is blurred
- the page is rotated
- the page is cropped
- erasures are present
- stains obscure information

If any important field is ambiguous, do not compensate by guessing. Return null
for that field and reduce the confidence score.

SCHEMA:

{
  "learner_names": null,
  "grade": null,
  "region": null,
  "project_title": null,
  "category": null,
  "project_number": null,
  "introduction_score": null,
  "method_score": null,
  "results_discussion_conclusion_score": null,
  "originality_creativity_value_score": null,
  "written_presentation_score": null,
  "interview_score": null,
  "initial_mark": null,
  "final_score_after_discussion": null,
  "judge_name": null,
  "date": null,
  "convener_name": null
}"""
_JSON_BLOCK_RE = re.compile(r"\{.*\}", re.DOTALL)
_CONFIDENCE_RE = re.compile(r"CONFIDENCE:\s*([0-9]+(?:\.[0-9]+)?)", re.IGNORECASE)


class GeminiOCRClient:
    """Thin wrapper around google-genai so main.py never touches the SDK
    directly. Swappable in tests via a fake client with the same interface."""

    def __init__(self, api_key: str, model: str, max_retries: int = 3):
        from google import genai  # imported lazily so tests can mock the module

        self._client = genai.Client(api_key=api_key)
        self._model = model
        self._max_retries = max_retries

    @staticmethod
    def _prepare_image(image: Image.Image) -> Image.Image:
        width, height = image.size
        if max(width, height) <= MAX_IMAGE_DIMENSION:
            return image.copy()

        scale = MAX_IMAGE_DIMENSION / max(width, height)
        resized = image.resize((int(width * scale), int(height * scale)))
        return resized.convert("RGB") if resized.mode != "RGB" else resized

    @retry(
        retry=retry_if_exception_type(Exception),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=20),
        reraise=True,
    )
    def _call_model(self, image: Image.Image):
        return self._client.models.generate_content(
            model=self._model,
            contents=[EXTRACTION_PROMPT, image],
        )

    def extract(self, image_path: Path) -> OCRResult:
        """Run OCR + extraction on a single image. Never raises — API and
        parsing failures are captured in OCRResult.error so the caller can
        route the image to Errors and keep the batch moving."""
        try:
            image = Image.open(image_path)
            image.load()
        except Exception as exc:
            logger.error("Corrupted or unreadable image %s: %s", image_path, exc)
            return OCRResult(extraction=None, confidence=0.0, raw_response_text="", error=f"unreadable_image: {exc}")

        try:
            prepared_image = self._prepare_image(image)
            response = self._call_model(prepared_image)
            text = getattr(response, "text", "") or ""
        except Exception as exc:
            logger.error("Gemini API call failed for %s: %s", image_path, exc)
            return OCRResult(extraction=None, confidence=0.0, raw_response_text="", error=f"api_error: {exc}")

        return self._parse_response(text, image_path)

    def _parse_response(self, text: str, image_path: Path) -> OCRResult:
        confidence_match = _CONFIDENCE_RE.search(text)
        confidence = float(confidence_match.group(1)) if confidence_match else 0.0

        json_match = _JSON_BLOCK_RE.search(text)
        if not json_match:
            logger.warning("No JSON object found in Gemini response for %s", image_path)
            return OCRResult(
                extraction=None, confidence=confidence, raw_response_text=text,
                error="invalid_json: no JSON object in response",
            )

        try:
            payload = json.loads(json_match.group(0))
        except json.JSONDecodeError as exc:
            logger.warning("Invalid JSON from Gemini for %s: %s", image_path, exc)
            return OCRResult(
                extraction=None, confidence=confidence, raw_response_text=text,
                error=f"invalid_json: {exc}",
            )

        try:
            extraction = ScoreSheetExtraction(**payload)
        except Exception as exc:
            logger.warning("Extraction did not match schema for %s: %s", image_path, exc)
            return OCRResult(
                extraction=None, confidence=confidence, raw_response_text=text,
                error=f"schema_mismatch: {exc}",
            )

        return OCRResult(extraction=extraction, confidence=confidence, raw_response_text=text)
