import os
import pytest
from backend.utils.extractor import extract_text

def test_extract_text_txt(tmp_path):
    # Setup test txt file using pytest's temporary directory
    test_file = tmp_path / "test.txt"
    test_file.write_text("Hello, world! This is a test document.", encoding="utf-8")
    
    # Extract text block
    text = extract_text(str(test_file))
    
    assert text == "Hello, world! This is a test document."

def test_extract_text_unsupported():
    with pytest.raises(ValueError, match="Unsupported file format"):
        extract_text("mock_invalid_file.xyz")
