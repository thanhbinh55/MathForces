"""
Quick test script to debug AI grading issues
Run this directly to test the grading pipeline
"""

import os
import sys
import django

# Setup Django
sys.path.append('f:/mathForces')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mathforces.settings')
django.setup()

from core.models import Problem
from core.huggingface_service import get_huggingface_service

def test_grading():
    print("=" * 70)
    print("AI GRADING DEBUG TEST")
    print("=" * 70)
    
    # Get a problem with rubric
    problems_with_rubric = Problem.objects.filter(rubric__isnull=False)
    
    if not problems_with_rubric.exists():
        print("\n[ERROR] No problems with rubrics found!")
        print("Run: python manage.py generate_rubrics")
        return
    
    problem = problems_with_rubric.first()
    
    print(f"\n[INFO] Testing with Problem ID: {problem.id}")
    print(f"       Difficulty: {problem.difficulty}")
    print(f"       Topic: [topic]")  # Avoid Vietnamese encoding
    print(f"       Has rubric: Yes ({len(problem.rubric.get('steps', []))} steps)")
    
    # Sample solution (ASCII only in variable name)
    sample_solution = """
Giai:

Buoc 1: Phan tich de bai
Ta co phuong trinh x^2 - 5x + 6 = 0

Buoc 2: Phan tich thanh nhan tu
x^2 - 5x + 6 = (x - 2)(x - 3) = 0

Buoc 3: Tim nghiem
x - 2 = 0 => x = 2
x - 3 = 0 => x = 3

Buoc 4: Ket luan
Phuong trinh co 2 nghiem: x = 2 va x = 3
"""
    
    print(f"\n[INFO] Sample solution prepared")
    
    try:
        print("\n[STEP 1] Initializing HuggingFace service...")
        hf_service = get_huggingface_service()
        print("  [OK] Service initialized")
        
        print("\n[STEP 2] Extracting solution steps...")
        steps_json = hf_service.extract_solution_steps(sample_solution)
        print(f"  [OK] Extracted {len(steps_json.get('steps', []))} steps")
        
        import json
        print("\n  Steps JSON:")
        print("  " + json.dumps(steps_json, indent=4, ensure_ascii=False)[:200] + "...")
        
        print("\n[STEP 3] Grading with rubric...")
        grading_result = hf_service.grade_with_rubric(
            steps_json=steps_json,
            rubric_json=problem.rubric,
            problem_statement=problem.statement
        )
        
        print(f"  [OK] Grading completed!")
        print(f"\n  Score: {grading_result.get('total_score', 0)}/{grading_result.get('max_score', 100)}")
        print(f"  Feedback: {grading_result.get('overall_feedback', 'No feedback')[:100]}...")
        
        print("\n" + "=" * 70)
        print("[SUCCESS] AI Grading test completed!")
        print("=" * 70)
        
        return True
        
    except Exception as e:
        print(f"\n[ERROR] Test failed!")
        print(f"  Error: {e}")
        
        import traceback
        print("\n  Full traceback:")
        print(traceback.format_exc())
        
        print("\n" + "=" * 70)
        print("[FAILED] Please check the error above")
        print("=" * 70)
        
        return False


if __name__ == "__main__":
    success = test_grading()
    sys.exit(0 if success else 1)
