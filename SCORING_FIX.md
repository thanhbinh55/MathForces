# Quick Fix Summary

## Problem: AI Too Generous
User nhập "nnn" (nonsense) → AI cho 85/100

## Root Cause
Grading prompt không đủ strict → Qwen model cho điểm quá cao

## Fix Applied
Updated `_build_grading_prompt()` to be MUCH stricter:

**New Rules:**
1. Nonsense/random text → 0 points
2. Blank/too short → 0 points  
3. Wrong final answer → Max 30% points
4. Incorrect step → Cascade deduct
5. Only perfect work gets 80+

**Explicit instruction:**
"Be HARSH. Most students deserve 0-30 points. Only exceptional work gets 80+."

## Test
Resubmit "nnn" → should get 0-10 points now

## Files Modified
- `core/huggingface_service.py` - Stronger grading prompt
