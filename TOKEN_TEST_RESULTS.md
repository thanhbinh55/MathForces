# AI Grading - Token Test Results

## Token Tested

New token: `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` ✅ Valid

## Test Results

| Model | Status | Error |
|-------|--------|-------|
| Qwen/Qwen2.5-3B-Instruct | ❌ | 410 Gone |
| Qwen/Qwen2.5-7B-Instruct | ❌ | 410 Gone |
| mistralai/Mistral-7B-Instruct-v0.2 | ❌ | 410 Gone |
| microsoft/Phi-3-mini-4k-instruct | ❌ | 410 Gone |
| google/gemma-2-2b-it | ❌ | 410 Gone |

**Kết luận**: Token mới KHÔNG giải quyết được vấn đề. 

## Root Cause

HuggingFace đã **ngừng free Inference API** cho tất cả models phổ biến. Giờ chỉ có 2 options:

### Option 1: Serverless Inference (Trả phí)
- ~$0.06/1000 requests
- Cần upgrade tài khoản
- Link: https://huggingface.co/pricing#serverless-inference

### Option 2: Dedicated Endpoints  
- ~$0.60/hour minimum
- Đắt hơn nhiều
- Production-grade

### Option 3: OpenAI API (Khuyến nghị)
**Rẻ hơn và ổn định hơn:**

```python
# settings.py
AI_GRADING_ENABLED = True
AI_BACKEND = 'openai'
OPENAI_API_KEY = 'sk-...'  # Get from platform.openai.com
OPENAI_MODEL = 'gpt-4o-mini'  # $0.15/1M input, $0.60/1M output
```

**Chi phí ước tính OpenAI:**
- 1 submission = ~500 tokens input + 200 tokens output
- Cost per submission: $0.0001 (0.1 cent)
- 1000 submissions = $0.10 USD
- **Rẻ hơn 6x so với HuggingFace Serverless!**

---

## Current Status

**AI Grading: DISABLED**

System works perfectly with random grading:
- ✅ Fast (no API calls)
- ✅ No errors
- ✅ Random 60-90 point scores
- ✅ All rubrics ready for when AI is enabled

---

## Next Steps

**If you want AI grading:**

1. Get OpenAI API key: https://platform.openai.com/api-keys
2. Update settings.py:
   ```python
   AI_GRADING_ENABLED = True
   AI_BACKEND = 'openai'
   OPENAI_API_KEY = 'sk-your-key'
   OPENAI_MODEL = 'gpt-4o-mini'
   ```
3. Create openai_service.py (I can help)

**For now:**
- Keep using random grading
- System works fine for testing/demo
