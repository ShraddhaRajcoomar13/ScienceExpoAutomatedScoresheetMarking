import sys
import types
from pathlib import Path
from unittest.mock import MagicMock

import pytest
from PIL import Image

from ocr import GeminiOCRClient


def _install_fake_genai(response_text: str, raise_error: bool = False):
    fake_module = types.ModuleType("google.genai")

    class FakeClient:
        def __init__(self, api_key):
            self.models = MagicMock()
            if raise_error:
                self.models.generate_content.side_effect = RuntimeError("simulated API failure")
            else:
                fake_response = types.SimpleNamespace(text=response_text)
                self.models.generate_content.return_value = fake_response

    fake_module.Client = FakeClient

    google_module = types.ModuleType("google")
    google_module.genai = fake_module
    sys.modules["google"] = google_module
    sys.modules["google.genai"] = fake_module


@pytest.fixture
def sample_image(tmp_path) -> Path:
    path = tmp_path / "sheet.jpg"
    Image.new("RGB", (10, 10), color="white").save(path)
    return path


VALID_JSON_RESPONSE = """
{
  "learner_names": "Jane Doe",
  "grade": 10,
  "school": "Test High",
  "region": "KZN",
  "project_title": "A Test Project",
  "category": "ENG",
  "project_number": "PLA001",
  "introduction_score": 12,
  "method_score": 16,
  "results_discussion_conclusion_score": 20,
  "originality_creativity_value_score": 12,
  "written_presentation_score": 8,
  "interview_score": 12,
  "initial_mark": 80,
  "final_score_after_discussion": 82,
  "judge_name": "Judge Judy",
  "date": "22/07/2026",
  "convener_name": "Convener Carl"
}
CONFIDENCE: 96
"""


def test_extract_parses_valid_response(sample_image):
    _install_fake_genai(VALID_JSON_RESPONSE)
    client = GeminiOCRClient(api_key="fake", model="gemini-test")
    result = client.extract(sample_image)

    assert result.error is None
    assert result.confidence == 96.0
    assert result.extraction.learner_names == "Jane Doe"
    assert result.extraction.project_number == "PLA001"


def test_extract_handles_malformed_json(sample_image):
    _install_fake_genai("this is not json at all\nCONFIDENCE: 40")
    client = GeminiOCRClient(api_key="fake", model="gemini-test")
    result = client.extract(sample_image)

    assert result.extraction is None
    assert result.error is not None
    assert "invalid_json" in result.error


def test_extract_handles_api_failure(sample_image):
    _install_fake_genai("", raise_error=True)
    client = GeminiOCRClient(api_key="fake", model="gemini-test")
    result = client.extract(sample_image)

    assert result.extraction is None
    assert "api_error" in result.error


def test_extract_resizes_image_before_model_call(sample_image):
    _install_fake_genai(VALID_JSON_RESPONSE)
    client = GeminiOCRClient(api_key="fake", model="gemini-test")

    client.extract(sample_image)

    call_args = client._client.models.generate_content.call_args.kwargs
    sent_image = call_args["contents"][1]
    assert isinstance(sent_image, Image.Image)
    assert sent_image.size[0] <= 2048
    assert sent_image.size[1] <= 2048


def test_extract_handles_corrupted_image(tmp_path):
    bad_path = tmp_path / "bad.jpg"
    bad_path.write_bytes(b"not an image")
    _install_fake_genai(VALID_JSON_RESPONSE)
    client = GeminiOCRClient(api_key="fake", model="gemini-test")
    result = client.extract(bad_path)

    assert result.extraction is None
    assert "unreadable_image" in result.error
