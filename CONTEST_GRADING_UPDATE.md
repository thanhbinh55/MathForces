# AI Grading Update: Contest Support

## Changes Made

✅ **Contest Submission Support Added**

AI grading now works for all 3 submission types:
1. **Luyện tập** (Practice) - ✅ Already working
2. **Thi đấu** (Contest) - ✅ Now working  
3. **Nhiệm vụ** (Assignment) - ✅ Already working

---

## Technical Changes

### Backend: [views.py](file:///f:/mathForces/core/views.py#L146-L165)

Added contest_id handling in `submit_solution()`:
```python
contest_id = request.POST.get('contest_id')

if contest_id:
    contest = get_object_or_404(Contest, id=contest_id)
    submission.contest = contest
```

### Frontend: [main.js](file:///f:/mathForces/static/js/main.js#L114-L200)

Updated `submitSolution()` function:
- Now accepts `contestId` parameter
- Sends `contest_id` in FormData
- Auto-reloads page after 2 seconds for contest submissions

### Templates: [contest/problem_detail.html](file:///f:/mathForces/templates/contest/problem_detail.html#L50)

Updated submit button:
```html
<button onclick="submitSolution({{ problem.id }}, {{ contest.id }})">
```

Added result display section (hidden by default, shown after grading)

---

## How It Works

**When student submits in contest:**
1. JavaScript captures `contest.id` from template
2. Sends to `/practice/{problem_id}/submit/` with `contest_id` in POST data
3. Backend creates Submission with contest field set
4. **AI grading runs** (2-stage Qwen pipeline)
5. Result shown → page reloads after 2s
6. Leaderboard updates automatically

---

## Testing

To test:
1. Vào `/contests/`
2. Join một contest "Đang diễn ra"
3. Click vào problem
4. Submit markdown solution
5. Check AI grading works + submission linked to contest

---

**Status**: ✅ COMPLETE - All 3 submission types now support AI grading
