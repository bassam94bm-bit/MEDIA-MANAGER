"""
test_integration.py
-------------------
Integration test to verify all modules work together correctly.
"""
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))


def test_app_integration():
    """Test that app.py can import all dependencies correctly."""
    print("\n[INTEGRATION TEST] Testing app.py integration...")
    try:
        # Test that app.py imports without errors
        import app  # This will test all imports
        print("  [PASS] app.py imports successfully")
        
        # Test that key functions/variables exist
        from utils.branding import configure_page, render_header
        from utils.env_loader import settings
        from utils.input_validator import validate_and_sanitize_idea, validate_url
        from agents.crew import run_content_pipeline, PLATFORMS
        from api_clients.meta_client import MetaClient
        from api_clients.youtube_client import YouTubeClient
        from api_clients.tiktok_client import TikTokClient
        
        print("  [PASS] All required modules importable")
        
        # Test validation integration
        is_valid, idea = validate_and_sanitize_idea(
            "Launch our new summer collection with special 30% discount for early birds"
        )
        assert is_valid is True, "Should validate real-world idea"
        print("  [PASS] Input validation working")
        
        # Test API clients are configured
        meta = MetaClient()
        youtube = YouTubeClient()
        tiktok = TikTokClient()
        assert hasattr(meta, 'publish_facebook_post')
        assert hasattr(youtube, 'upload_video')
        assert hasattr(tiktok, 'publish_video')
        print("  [PASS] All API clients initialized")
        
        # Test error handling flow
        # (Without actual API keys, these should return proper errors)
        result = meta.publish_facebook_post("test", "http://example.com/image.jpg")
        assert result['success'] is False, "Should fail without config"
        assert 'error' in result, "Should have error message"
        print("  [PASS] Error handling chain working")
        
        # Test that crew imports work (LLM will fail but structure is correct)
        from agents.crew import build_agents
        try:
            # This might fail if no API key, but shouldn't crash
            agents = build_agents()
            print("  [SKIP] Crew agents initialized (LLM not configured)")
        except Exception as e:
            if "api_key" in str(e).lower():
                print("  [SKIP] Crew initialization skipped (no API key)")
            else:
                raise
        
        print("  [SUCCESS] All integration tests PASSED\n")
        return True
        
    except Exception as e:
        print("  [FAIL] Integration tests FAILED: {}\n".format(e))
        import traceback
        traceback.print_exc()
        return False


def test_file_modifications():
    """Verify all critical files were modified correctly."""
    print("[FILE INTEGRITY TEST] Checking file modifications...")
    try:
        # Check TikTok fix
        with open(PROJECT_ROOT / "api_clients" / "tiktok_client.py", "r") as f:
            content = f.read()
            assert "Bearer {self.access_token}" in content, "TikTok auth not fixed"
            assert 'f"******"' not in content, "TikTok still has hardcoded asterisks"
        print("  [PASS] TikTok auth header fixed")
        
        # Check input validator exists
        assert (PROJECT_ROOT / "utils" / "input_validator.py").exists(), "Validator module missing"
        print("  [PASS] Input validator module exists")
        
        # Check app.py imports validator
        with open(PROJECT_ROOT / "app.py", "r") as f:
            content = f.read()
            assert "input_validator" in content, "app.py not using validator"
            assert "validate_and_sanitize_idea" in content, "Input validation not integrated"
        print("  [PASS] app.py integrated with input validation")
        
        # Check docstrings in API clients
        with open(PROJECT_ROOT / "api_clients" / "tiktok_client.py", "r") as f:
            content = f.read()
            assert "Args:" in content, "TikTok docstring incomplete"
            assert "Returns:" in content, "TikTok docstring incomplete"
        print("  [PASS] API client docstrings improved")
        
        print("  [SUCCESS] All file modifications verified\n")
        return True
        
    except Exception as e:
        print("  [FAIL] File integrity check FAILED: {}\n".format(e))
        return False


def run_full_integration_suite():
    """Run complete integration test suite."""
    print("\n" + "=" * 70)
    print("MEDIA MANAGER - FULL INTEGRATION TEST SUITE")
    print("=" * 70)
    
    tests = [
        test_file_modifications,
        test_app_integration,
    ]
    
    results = []
    for test_func in tests:
        results.append(test_func())
    
    print("=" * 70)
    passed = sum(results)
    total = len(results)
    print("INTEGRATION RESULTS: {}/{} test groups PASSED".format(passed, total))
    print("=" * 70 + "\n")
    
    return all(results)


if __name__ == "__main__":
    success = run_full_integration_suite()
    sys.exit(0 if success else 1)
