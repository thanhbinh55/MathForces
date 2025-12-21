import os, sys, django
sys.path.append('f:/mathForces')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mathforces.settings')
django.setup()

from core.models import Submission
import json

s = Submission.objects.order_by('-submitted_at').first()

print("=== Latest Submission ===")
print(f"Score: {s.score}")
print(f"Content: {repr(s.content[:100])}")
print(f"Feedback: {s.feedback[:150]}")

print("\n=== Grading Details ===")
if s.grading_details:
    print(json.dumps(s.grading_details, indent=2, ensure_ascii=False))
else:
    print("None")
