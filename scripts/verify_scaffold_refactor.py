import sys
import os
from pathlib import Path

# Add backend to path
sys.path.append(str(Path(__file__).parent.parent / "backend"))

from code_agent.scaffold import ScaffoldManager

def test_scaffold_detection():
    manager = ScaffoldManager(default_test_command="pytest -q")
    
    # Test Travel
    print("Testing Travel detection...")
    res = manager.detect_and_build_plan("创建一个旅游网站")
    assert res is not None
    assert "Detected travel scaffold" in res[0]
    assert any("travel-site/backend/app.py" in op["file_path"] for op in res[1])
    print("OK Travel")

    # Test Food
    print("Testing Food detection...")
    res = manager.detect_and_build_plan("帮我搭建一个美食外卖站点")
    assert res is not None
    assert "Detected food scaffold" in res[0]
    print("OK Food")

    # Test Blog
    print("Testing Blog detection...")
    res = manager.detect_and_build_plan("Create a personal blog website")
    assert res is not None
    assert "Detected blog scaffold" in res[0]
    print("OK Blog")

    # Test Negative
    print("Testing Negative detection...")
    res = manager.detect_and_build_plan("Fix a bug in existing code")
    assert res is None
    print("OK Negative")

if __name__ == "__main__":
    import traceback
    try:
        test_scaffold_detection()
        print("\nAll scaffold tests passed!")
    except Exception as e:
        print("\nTest failed:")
        traceback.print_exc()
        sys.exit(1)
