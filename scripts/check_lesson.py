#!/usr/bin/env python3
"""Lesson validation script."""
import sys
import importlib.util
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


def check_lesson(lesson_num: int) -> bool:
    """Check if lesson is completed correctly."""
    try:
        # Import the test module for this lesson
        test_module_name = f"tests.test_lesson_{lesson_num:02d}"
        spec = importlib.util.find_spec(test_module_name)
        
        if spec is None:
            print(f"Error: Test module {test_module_name} not found")
            return False
        
        # Run the tests
        import pytest
        exit_code = pytest.main([
            f"tests/test_lesson_{lesson_num:02d}.py",
            "-v"
        ])
        
        return exit_code == 0
    except Exception as e:
        print(f"Error checking lesson {lesson_num}: {e}")
        return False


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: check_lesson.py <lesson_number>")
        sys.exit(1)
    
    lesson_num = int(sys.argv[1])
    success = check_lesson(lesson_num)
    sys.exit(0 if success else 1)
