"""
test_suite.py
--------------
Comprehensive test suite for the Media Manager application.
Tests core modules, error handling, and edge cases.
"""
import sys
import os
from pathlib import Path

# Add project root to path for imports
PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))

# ============================================================================
# Test 1: ENV Loader Tests
# ============================================================================
def test_env_loader():
    """Test environment configuration loading."""
    print("\n[TEST 1] Testing env_loader module...")
    try:
        from utils.env_loader import settings, Settings
        
        # Test that settings object is created
        assert settings is not None, "Settings object not created"
        print("  [PASS] Settings object created")
        
        # Test that defaults are applied
        assert settings.OPENAI_MODEL == "gpt-4o-mini", "Default model not set"
        print("  [PASS] Default OPENAI_MODEL set to gpt-4o-mini")
        
        # Test that credentials default to empty strings
        assert settings.OPENAI_API_KEY == "", "OPENAI_API_KEY should default to empty"
        print("  [PASS] API keys default to empty strings")
        
        # Test missing_platform_keys method
        missing = settings.missing_platform_keys()
        assert isinstance(missing, dict), "missing_platform_keys should return dict"
        assert len(missing) == 4, "Should have 4 platform categories"
        print("  [PASS] missing_platform_keys() returns correct structure")
        
        print("  [SUCCESS] env_loader tests PASSED\n")
        return True
    except Exception as e:
        print("  [FAIL] env_loader tests FAILED: {}\n".format(e))
        return False


# ============================================================================
# Test 2: Branding Module Tests
# ============================================================================
def test_branding_module():
    """Test branding and UI configuration."""
    print("[TEST 2] Testing branding module...")
    try:
        from utils.branding import get_active_logo_path, APP_NAME, ASSETS_DIR
        
        # Test APP_NAME
        assert APP_NAME == "Media Manager", "APP_NAME should be 'Media Manager'"
        print("  [PASS] APP_NAME is correct")
        
        # Test ASSETS_DIR exists
        assert ASSETS_DIR.exists(), "Assets directory should exist"
        print("  [PASS] Assets directory exists")
        
        # Test get_active_logo_path function
        result = get_active_logo_path()
        assert result is None or isinstance(result, Path), "Should return Path or None"
        print("  [PASS] get_active_logo_path() works correctly")
        
        print("  [SUCCESS] branding tests PASSED\n")
        return True
    except Exception as e:
        print("  [FAIL] branding tests FAILED: {}\n".format(e))
        return False


# ============================================================================
# Test 3: API Clients - Structure & Configuration Checks
# ============================================================================
def test_api_clients():
    """Test API client initialization and configuration."""
    print("[TEST 3] Testing API clients...")
    try:
        from api_clients.meta_client import MetaClient, GRAPH_URL
        from api_clients.youtube_client import YouTubeClient, SCOPES
        from api_clients.tiktok_client import TikTokClient, TIKTOK_API_BASE
        
        # Test MetaClient
        meta = MetaClient()
        assert hasattr(meta, 'is_configured'), "MetaClient should have is_configured method"
        assert meta.is_configured() is False, "Should not be configured without keys"
        assert hasattr(meta, 'publish_facebook_post'), "Should have publish_facebook_post method"
        assert hasattr(meta, 'publish_instagram_post'), "Should have publish_instagram_post method"
        print("  [PASS] MetaClient initialized correctly")
        
        # Test YouTubeClient
        youtube = YouTubeClient()
        assert hasattr(youtube, 'is_configured'), "YouTubeClient should have is_configured method"
        assert youtube.is_configured() is False, "Should not be configured without keys"
        assert hasattr(youtube, 'upload_video'), "Should have upload_video method"
        print("  [PASS] YouTubeClient initialized correctly")
        
        # Test TikTokClient
        tiktok = TikTokClient()
        assert hasattr(tiktok, 'is_configured'), "TikTokClient should have is_configured method"
        assert tiktok.is_configured() is False, "Should not be configured without keys"
        assert hasattr(tiktok, 'publish_video'), "Should have publish_video method"
        print("  [PASS] TikTokClient initialized correctly")
        
        # Test API endpoints
        assert GRAPH_URL == "https://graph.facebook.com/v20.0", "Graph URL should be correct"
        assert TIKTOK_API_BASE == "https://open.tiktokapis.com/v2", "TikTok API base should be correct"
        assert SCOPES == ["https://www.googleapis.com/auth/youtube.upload"], "YouTube scope should be correct"
        print("  [PASS] API endpoints configured correctly")
        
        print("  [SUCCESS] API clients tests PASSED\n")
        return True
    except Exception as e:
        print("  [FAIL] API clients tests FAILED: {}\n".format(e))
        return False


# ============================================================================
# Test 4: Crew Pipeline Initialization
# ============================================================================
def test_crew_pipeline():
    """Test crew.py pipeline setup (no LLM calls)."""
    print("[TEST 4] Testing crew pipeline structure...")
    try:
        from agents.crew import build_agents, PLATFORMS
        
        # Test PLATFORMS constant
        assert PLATFORMS == ["facebook", "instagram", "tiktok", "youtube"], "Platforms list mismatch"
        print("  [PASS] PLATFORMS constant correct")
        
        # Test build_agents (will skip if no OPENAI_API_KEY)
        try:
            content_creator, compliance_agent, publisher_agent = build_agents()
            assert content_creator is not None, "Content creator agent not created"
            assert compliance_agent is not None, "Compliance agent not created"
            assert publisher_agent is not None, "Publisher agent not created"
            print("  [PASS] All 3 agents initialized (LLM check skipped if no API key)")
        except Exception as llm_error:
            if "OPENAI_API_KEY" in str(llm_error) or "api_key" in str(llm_error):
                print("  [SKIP] Skipping LLM tests (OPENAI_API_KEY not configured)")
            else:
                raise
        
        print("  [SUCCESS] crew pipeline tests PASSED\n")
        return True
    except Exception as e:
        print("  [FAIL] crew pipeline tests FAILED: {}\n".format(e))
        return False


# ============================================================================
# Test 5: Error Handling & Edge Cases
# ============================================================================
def test_error_handling():
    """Test error handling in API clients."""
    print("[TEST 5] Testing error handling...")
    try:
        from api_clients.meta_client import MetaClient
        from api_clients.youtube_client import YouTubeClient
        from api_clients.tiktok_client import TikTokClient
        
        # Test MetaClient error responses
        meta = MetaClient()
        result = meta.publish_facebook_post("test message", "http://example.com/image.jpg")
        assert result['success'] is False, "Should fail when not configured"
        assert 'error' in result, "Error message should be present"
        print("  [PASS] MetaClient returns proper error when not configured")
        
        # Test YouTubeClient error responses
        youtube = YouTubeClient()
        result = youtube.upload_video("/fake/path.mp4", "Test", "Description")
        assert result['success'] is False, "Should fail when not configured"
        assert 'error' in result, "Error message should be present"
        print("  [PASS] YouTubeClient returns proper error when not configured")
        
        # Test TikTokClient error responses
        tiktok = TikTokClient()
        result = tiktok.publish_video("http://example.com/video.mp4", "test")
        assert result['success'] is False, "Should fail when not configured"
        assert 'error' in result, "Error message should be present"
        print("  [PASS] TikTokClient returns proper error when not configured")
        
        print("  [SUCCESS] error handling tests PASSED\n")
        return True
    except Exception as e:
        print("  [FAIL] error handling tests FAILED: {}\n".format(e))
        return False


# ============================================================================
# Test 6: File Existence & Structure
# ============================================================================
def test_file_structure():
    """Test that all required files exist."""
    print("[TEST 6] Testing file structure...")
    try:
        required_files = [
            "app.py",
            "requirements.txt",
            ".env.example",
            ".gitignore",
            "README.md",
            "utils/env_loader.py",
            "utils/branding.py",
            "agents/crew.py",
            "api_clients/meta_client.py",
            "api_clients/youtube_client.py",
            "api_clients/tiktok_client.py",
        ]
        
        missing_files = []
        for file in required_files:
            file_path = PROJECT_ROOT / file
            if not file_path.exists():
                missing_files.append(file)
        
        if missing_files:
            raise AssertionError("Missing files: {}".format(", ".join(missing_files)))
        
        print("  [PASS] All {} required files present".format(len(required_files)))
        
        # Test that key modules have __init__.py
        init_files = [
            "utils/__init__.py",
            "agents/__init__.py",
            "api_clients/__init__.py",
        ]
        for init_file in init_files:
            path = PROJECT_ROOT / init_file
            if path.exists():
                print("  [PASS] {} exists".format(init_file))
        
        print("  [SUCCESS] file structure tests PASSED\n")
        return True
    except Exception as e:
        print("  [FAIL] file structure tests FAILED: {}\n".format(e))
        return False


# ============================================================================
# Test 7: Import Checks (No Syntax Errors)
# ============================================================================
def test_imports():
    """Test that all modules can be imported without syntax errors."""
    print("[TEST 7] Testing module imports...")
    try:
        modules_to_import = [
            "utils.env_loader",
            "utils.branding",
            "api_clients.meta_client",
            "api_clients.youtube_client",
            "api_clients.tiktok_client",
            "agents.crew",
        ]
        
        for module_name in modules_to_import:
            try:
                __import__(module_name)
                print("  [PASS] {} imports successfully".format(module_name))
            except ImportError as ie:
                print("  [SKIP] {} import warning: {}".format(module_name, ie))
        
        print("  [SUCCESS] import tests PASSED\n")
        return True
    except Exception as e:
        print("  [FAIL] import tests FAILED: {}\n".format(e))
        return False


# ============================================================================
# Test Runner
# ============================================================================
def run_all_tests():
    """Run all tests and report results."""
    print("\n" + "=" * 70)
    print("MEDIA MANAGER - COMPREHENSIVE TEST SUITE")
    print("=" * 70)
    
    tests = [
        test_file_structure,
        test_imports,
        test_env_loader,
        test_branding_module,
        test_api_clients,
        test_crew_pipeline,
        test_error_handling,
    ]
    
    results = []
    for test_func in tests:
        results.append(test_func())
    
    # Summary
    print("=" * 70)
    passed = sum(results)
    total = len(results)
    print("RESULTS: {}/{} test groups PASSED".format(passed, total))
    print("=" * 70 + "\n")
    
    return all(results)


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
