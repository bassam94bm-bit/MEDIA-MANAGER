"""
test_input_validation.py
------------------------
Test suite for input validation module.
"""
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))


def test_input_validator():
    """Test input validation functions."""
    print("\n[TEST INPUT VALIDATOR] Testing input validation module...")
    try:
        from utils.input_validator import (
            validate_and_sanitize_idea,
            validate_url,
            validate_platform_selection,
            sanitize_caption,
        )
        
        # Test 1: Valid idea
        is_valid, result = validate_and_sanitize_idea("This is a great content idea for social media")
        assert is_valid is True, "Should accept valid idea"
        assert isinstance(result, str), "Should return string"
        print("  [PASS] Valid idea accepted")
        
        # Test 2: Idea too short
        is_valid, error = validate_and_sanitize_idea("Too short")
        assert is_valid is False, "Should reject short idea"
        assert "10 characters" in error, "Should indicate minimum length"
        print("  [PASS] Short idea rejected with reason")
        
        # Test 3: Idea too long
        is_valid, error = validate_and_sanitize_idea("x" * 5001)
        assert is_valid is False, "Should reject long idea"
        assert "maximum" in error.lower(), "Should indicate max length"
        print("  [PASS] Long idea rejected with reason")
        
        # Test 4: Valid URL
        is_valid, url = validate_url("https://example.com/image.jpg")
        assert is_valid is True, "Should accept valid HTTPS URL"
        print("  [PASS] Valid HTTPS URL accepted")
        
        # Test 5: Valid HTTP URL
        is_valid, url = validate_url("http://example.com/video.mp4")
        assert is_valid is True, "Should accept valid HTTP URL"
        print("  [PASS] Valid HTTP URL accepted")
        
        # Test 6: Invalid URL scheme
        is_valid, error = validate_url("ftp://example.com/file")
        assert is_valid is False, "Should reject FTP URL"
        assert "http" in error.lower(), "Should indicate HTTP(S) required"
        print("  [PASS] FTP URL rejected")
        
        # Test 7: Empty URL
        is_valid, error = validate_url("")
        assert is_valid is False, "Should reject empty URL"
        print("  [PASS] Empty URL rejected")
        
        # Test 8: Valid platforms
        is_valid, msg = validate_platform_selection(["facebook", "instagram"])
        assert is_valid is True, "Should accept valid platforms"
        print("  [PASS] Valid platforms accepted")
        
        # Test 9: Invalid platform
        is_valid, error = validate_platform_selection(["fakebook"])
        assert is_valid is False, "Should reject invalid platform"
        assert "invalid" in error.lower(), "Should indicate invalid platform"
        print("  [PASS] Invalid platform rejected")
        
        # Test 10: No platforms
        is_valid, error = validate_platform_selection([])
        assert is_valid is False, "Should reject empty platform list"
        print("  [PASS] Empty platform list rejected")
        
        # Test 11: Valid caption
        is_valid, caption = sanitize_caption("Check out our new product!")
        assert is_valid is True, "Should accept valid caption"
        print("  [PASS] Valid caption accepted")
        
        # Test 12: Null byte removal
        is_valid, sanitized = validate_and_sanitize_idea("Good idea with null\x00byte in it")
        assert "\x00" not in sanitized, "Should remove null bytes"
        print("  [PASS] Null bytes removed from idea")
        
        print("  [SUCCESS] Input validator tests PASSED\n")
        return True
        
    except Exception as e:
        print("  [FAIL] Input validator tests FAILED: {}\n".format(e))
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_input_validator()
    sys.exit(0 if success else 1)
