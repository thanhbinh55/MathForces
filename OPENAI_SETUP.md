# OpenAI Integration - Setup Guide

## Status

✅ **OpenAI service created** (`openai_service.py`)
✅ **Views updated** to support backend selection
⏳ **Needs**: OpenAI API key + install package

---

## Step 1: Install Package

```bash
pip install openai
```

## Step 2: Get OpenAI API Key

1. Go to: https://platform.openai.com/api-keys
2. Click "Create new secret key"
3. Copy key (starts with `sk-...`)

## Step 3: Configure

Update `settings.py` (line 135-158):

```python
# Enable AI Grading  
AI_GRADING_ENABLED = True

# Switch to OpenAI
AI_BACKEND = 'openai'

# Add your key
OPENAI_API_KEY = 'sk-proj-...'  # Your key here
OPENAI_MODEL = 'gpt-4o-mini'  # Recommended
```

## Step 4: Test

```bash
python manage.py runserver
```

Then submit a markdown solution!

---

## Cost Estimate

**Model**: `gpt-4o-mini`
- Input: $0.15 / 1M tokens
- Output: $0.60 / 1M tokens

**Per Submission**:
- ~500 tokens input + 200 output
- Cost: ~$0.0002 (0.02 cents)
- **1000 submissions = $0.20**

Much cheaper than HuggingFace!

---

## How It Works

### 2-Stage Pipeline (Same as HuggingFace):

**Stage 1**: Extract Steps
- Qwen → OpenAI GPT-4o-mini
- Parses markdown into JSON steps

**Stage 2**: Grade with Rubric
- Uses cascade penalty (wrong step → deduct all after)
- Vietnamese feedback
- Detailed scoring

### Backend Selection

```python
if AI_BACKEND == 'openai':
    # Use OpenAI
else:
    # Use HuggingFace (deprecated)
```

---

## Files Modified

1. ✅ `core/openai_service.py` - OpenAI implementation
2. ✅ `views.py` - Backend selection logic
3. ✅ `settings.py` - OpenAI config added
4. ⏳ Need to install: `pip install openai`
5. ⏳ Need API key

---

## Next: Get API Key

https://platform.openai.com/api-keys

After getting key:
1. Update `OPENAI_API_KEY` in settings.py
2. Set `AI_GRADING_ENABLED = True`
3. Test!
