"""
Test using InferenceClient instead of REST API
"""

import os
import sys

sys.path.append('f:/mathForces')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mathforces.settings')

import django
django.setup()

from huggingface_hub import InferenceClient
from django.conf import settings

def test_inference_client():
    print("=" * 70)
    print("Testing HuggingFace InferenceClient (not REST API)")
    print("=" * 70)
    
    try:
        print("\n[INFO] Creating InferenceClient...")
        client = InferenceClient(token=settings.HUGGINGFACE_API_KEY)
        
        test_prompt = "What is 2+2? Answer briefly."
        
        print(f"\n[INFO] Testing with model: {settings.HUGGINGFACE_STEP_EXTRACTION_MODEL}")
        print(f"[INFO] Prompt: {test_prompt}")
        
        print("\n[INFO] Calling chat_completion (conversational task)...")
        result = client.chat_completion(
            messages=[{"role": "user", "content": test_prompt}],
            model=settings.HUGGINGFACE_STEP_EXTRACTION_MODEL,
            max_tokens=50
        )
        
        response_text = result.choices[0].message.content
        print(f"\n[SUCCESS] Response: {response_text}")
        print("\n" + "=" * 70)
        print("[SUCCESS] InferenceClient works!")
        print("=" * 70)
        return True
        
    except Exception as e:
        print(f"\n[ERROR] Failed: {e}")
        print("\n" + "=" * 70)
        print("[FAILED] InferenceClient also doesn't work")
        print("=" * 70)
        return False

if __name__ == "__main__":
    success = test_inference_client()
    sys.exit(0 if success else 1)
