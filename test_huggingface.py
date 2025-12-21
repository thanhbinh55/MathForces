"""
Test script for HuggingFace AI Grading System
Run this to verify API connection and grading functionality

Usage: python test_huggingface.py
"""

import os
import sys
import django

# Setup Django environment
sys.path.append('f:/mathForces')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mathforces.settings')
django.setup()

from core.huggingface_service import get_huggingface_service

def test_api_connection():
    """Test basic API connectivity"""
    print("=" * 70)
    print("TESTING HUGGINGFACE API CONNECTION")
    print("=" * 70)
    
    try:
        service = get_huggingface_service()
        print(f"\n[OK] Service initialized")
        print(f"   Model for Step Extraction: {service.step_model}")
        print(f"   Model for Grading: {service.grading_model}")
        print(f"   API Key: {service.api_key[:10]}...{service.api_key[-10:]}")
        return True
    except Exception as e:
        print(f"\n[ERROR] Service initialization failed: {e}")
        return False


def test_step_extraction():
    """Test Stage 1: Step extraction"""
    print("\n" + "=" * 70)
    print("TESTING STAGE 1: STEP EXTRACTION")
    print("=" * 70)
    
    markdown_solution = """
Giải phương trình: $x^2 - 5x + 6 = 0$

**Bước 1: Phân tích phương trình**
Ta có: $a = 1$, $b = -5$, $c = 6$

**Bước 2: Phân tích thành nhân tử**
$x^2 - 5x + 6 = (x - 2)(x - 3) = 0$

**Bước 3: Tìm nghiệm**
- $x - 2 = 0 \\Rightarrow x = 2$
- $x - 3 = 0 \\Rightarrow x = 3$

**Bước 4: Kết luận**
Vậy phương trình có 2 nghiệm: $x = 2$ và $x = 3$
"""
    
    try:
        service = get_huggingface_service()
        print("\n[OK] Calling Qwen-3B for step extraction...")
        print("Input: Sample math solution (Vietnamese text with LaTeX)")
        
        steps_json = service.extract_solution_steps(markdown_solution)
        
        print("\n[OK] Step extraction successful!")
        print(f"\nExtracted {len(steps_json.get('steps', []))} steps")
        
        return steps_json
    except Exception as e:
        print(f"\n[ERROR] Step extraction failed: {e}")
        import traceback
        traceback.print_exc()
        return None


def test_grading():
    """Test Stage 2: Grading with rubric"""
    print("\n" + "=" * 70)
    print("TESTING STAGE 2: GRADING WITH RUBRIC")
    print("=" * 70)
    
    # Sample rubric
    rubric = {
        "total_points": 100,
        "steps": [
            {
                "step_id": 1,
                "description": "Xác định hệ số a, b, c",
                "points": 10,
                "criteria": ["Liệt kê đúng các hệ số"]
            },
            {
                "step_id": 2,
                "description": "Phân tích thành nhân tử",
                "points": 40,
                "criteria": ["Phân tích đúng", "Áp dụng đúng phương pháp"]
            },
            {
                "step_id": 3,
                "description": "Giải và tìm nghiệm",
                "points": 40,
                "criteria": ["Tìm đúng nghiệm", "Trình bày rõ ràng"]
            },
            {
                "step_id": 4,
                "description": "Kết luận",
                "points": 10,
                "criteria": ["Trả lời đúng yêu cầu"]
            }
        ]
    }
    
    problem_statement = "Giải phương trình: $x^2 - 5x + 6 = 0$"
    
    # First extract steps
    steps_json = test_step_extraction()
    
    if not steps_json:
        print("\n[ERROR] Cannot test grading without extracted steps")
        return None
    
    try:
        service = get_huggingface_service()
        print("\n[OK] Calling Qwen-7B for grading...")
        print("Using sample rubric with 4 steps (100 points total)")
        
        grading_result = service.grade_with_rubric(
            steps_json=steps_json,
            rubric_json=rubric,
            problem_statement=problem_statement
        )
        
        print("\n[OK] Grading successful!")
        print(f"\nScore: {grading_result.get('total_score', 0)}/{grading_result.get('max_score', 100)}")
        print(f"Feedback: {grading_result.get('overall_feedback', 'No feedback')[:100]}...")
        
        return grading_result
    except Exception as e:
        print(f"\n[ERROR] Grading failed: {e}")
        import traceback
        traceback.print_exc()
        return None


def main():
    print("\nHUGGINGFACE AI GRADING SYSTEM - FULL TEST")
    print()
    
    # Test 1: API Connection
    if not test_api_connection():
        print("\n[WARNING] API connection failed. Check your HUGGINGFACE_API_KEY in settings.py")
        return
    
    # Test 2: Step Extraction
    steps = test_step_extraction()
    if not steps:
        print("\n[WARNING] Step extraction failed. Check model availability and API quota.")
        return
    
    # Test 3: Grading
    grading = test_grading()
    if not grading:
        print("\n[WARNING] Grading failed. Check model availability and prompts.")
        return
    
    print("\n" + "=" * 70)
    print("ALL TESTS PASSED!")
    print("=" * 70)
    print("\n[NEXT STEPS]")
    print("1. Add rubric JSON to your problems via Django admin")
    print("2. Test submission via web interface")
    print("3. Check detailed grading feedback in submission.grading_details")
    print("\n[TIP] Tip: View sample rubric format in implementation_plan.md")


if __name__ == "__main__":
    main()
