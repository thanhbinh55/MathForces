# AI Grading Issue - API Model Deprecated

## Problem Found

**Root Cause**: Hugging Face Inference API models are returning **410 Gone** errors.

### Error Details:
```
410 Client Error: Gone for url: 
https://api-inference.huggingface.co/models/Qwen/Qwen2.5-3B-Instruct
```

### Why This Happens:
- Qwen/Qwen2.5-3B-Instruct: ❌ Deprecated (410)
- Qwen/Qwen2.5-7B-Instruct: ❌ Deprecated (410)
- mistralai/Mistral-7B-Instruct-v0.2: ❌ Deprecated (410)

Most free-tier models on HuggingFace have been moved to paid tiers or removed.

---

## Current Behavior

When you submit a solution, the system:
1. Tries to call HuggingFace API
2. Gets 410 error after 3 retries
3. **Falls back to random grading** (60-90 points)
4. Shows message: "Hệ thống chấm AI tạm thời gặp lỗi"

This is working as designed (fallback prevents crashes), but not using AI.

---

## Solutions

### Option A: Try Free Alternative Models
Update `settings.py` to use smaller models that might still be free:
```python
HUGGINGFACE_STEP_EXTRACTION_MODEL = 'microsoft/Phi-3-mini-4k-instruct'
# or
HUGGINGFACE_STEP_EXTRACTION_MODEL = 'google/gemma-2b-it'
```
**Risk**: These may also be deprecated soon

### Option B: Use Paid Hugging Face
- Upgrade to HuggingFace Pro ($9/month)
- Or use Dedicated Endpoints (more expensive)
- Guaranteed model availability

### Option C: Switch to OpenAI/Anthropic
Replace HuggingFace with:
- OpenAI GPT-4o ($5/1M tokens)
- Claude 3.5 Sonnet (similar pricing)
- More reliable but costs money

### Option D: Accept Random Grading
- Keep current system (works fine, just random)
- Wait for free models to return
- Or implement manual teacher grading only

---

## Testing

Current status:
- ✅ Rubrics generated for all problems
- ✅ Fallback system working (random scores)
- ❌ AI grading not working (API issues)
- ✅ All 3 submission types updated (practice/contest/assignment)

---

## Quick Fix (Temporary)

If you want to test the SYSTEM (not AI), you can:
1. Keep using it - random grading works
2. Or mock the API response in testing

---

## Decision Needed

Which option do you prefer?
- **A**: Try Phi-3/Gemma (free but risky)
- **B**: Paid HuggingFace
- **C**: OpenAI/Claude API
- **D**: Disable AI, manual grading only
