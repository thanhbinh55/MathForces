# Hệ Thống Chấm Bài AI - Data Barem & Pipeline

## Tổng Quan

✅ **Hoàn chỉnh**: Tất cả 12 bài luyện tập đã có barem điểm

### 2-Stage Grading Pipeline

```
Markdown Solution (LaTeX/OCR)
         ↓
    STAGE 1: Qwen-7B Instruct
    (Tách bước)
         ↓
    JSON Steps (giữ LaTeX)
         ↓
    STAGE 2: Qwen-7B Instruct
    (Chấm điểm + Rubric)
         ↓
    JSON Grading Result
    (Điểm, feedback, lỗi kiến thức)
```

---

## Stage 1: Tách Bước (Step Extraction)

### Input
```markdown
Giai:

Buoc 1: Phan tich de bai
Ta co phuong trinh x^2 - 5x + 6 = 0

Buoc 2: Phan tich
x^2 - 5x + 6 = (x - 2)(x - 3) = 0
```

### Output JSON
```json
{
  "steps": [
    {
      "step_number": 1,
      "description": "Phan tich de bai",
      "content": "Ta co phuong trinh x^2 - 5x + 6 = 0",
      "formulas": ["x^2 - 5x + 6 = 0"]
    },
    {
      "step_number": 2,
      "description": "Phan tich thanh nhan tu",
      "content": "(x - 2)(x - 3) = 0",
      "formulas": ["(x - 2)(x - 3) = 0"]
    }
  ]
}
```

**Đặc điểm:**
- Giữ nguyên LaTeX: `$x^2$`, `$$\frac{a}{b}$$`
- Giữ nguyên OCR text
- Tách thành các bước logic rõ ràng

---

## Stage 2: Chấm Điểm (Grading)

### Input
1. **JSON Steps** (từ Stage 1)
2. **JSON Rubric** (barem điểm)
3. **Problem Statement**

### Rubric Format

```json
{
  "total_points": 100,
  "steps": [
    {
      "step_id": 1,
      "description": "Xac dinh du kien va yeu cau",
      "points": 15,
      "criteria": [
        "Liet ke du kien",
        "Nhan dang dang bai"
      ]
    },
    {
      "step_id": 2,
      "description": "Phan tich va bien doi",
      "points": 40,
      "criteria": [
        "Chon phuong phap dung",
        "Bien doi chinh xac"
      ]
    }
  ]
}
```

### Output JSON

```json
{
  "total_score": 85,
  "max_score": 100,
  "step_scores": [
    {
      "step_number": 1,
      "earned_points": 15,
      "max_points": 15,
      "is_correct": true,
      "feedback": "Phan tich dung, nhan dang ro dang bai",
      "errors": []
    },
    {
      "step_number": 2,
      "earned_points": 30,
      "max_points": 40,
      "is_correct": false,
      "feedback": "Thieu buoc bien doi trung gian",
      "errors": ["Khong giai thich cach phan tich"]
    }
  ],
  "overall_feedback": "Bai lam co y tuong dung nhung thieu chi tiet",
  "knowledge_errors": [
    "Chua nam vung cach phan tich da thuc"
  ]
}
```

---

## Quy Tắc Chấm (Cascade Penalty)

### ⚠️ QUAN TRỌNG

**Nếu bước nào SAI → TRỪ HẾT điểm các bước sau**

**Ví dụ:**

Rubric: Bước 1 (20đ), Bước 2 (30đ), Bước 3 (30đ), Bước 4 (20đ)

**Scenario 1**: Bước 2 sai
- Bước 1: ✅ 20/20
- Bước 2: ❌ 0/30
- Bước 3: ❌ 0/30 (cascade)
- Bước 4: ❌ 0/20 (cascade)
- **Total: 20/100**

**Scenario 2**: Nonsense ("nnn")
- **Total: 0/100** (theo quy tắc mới)

---

## Data Barem Hiện Tại

### Tổng Quan
- **Total Problems**: 12
- **With Rubrics**: 12 ✅
- **Missing**: 0

### Phân Loại Theo Độ Khó

#### Easy (3-4 bước, 100đ)
- Phương trình bậc hai
- Hệ phương trình
- Logarit
- Tam giác vuông
- Tổ hợp
- Hình học không gian

#### Medium (4 bước, 100đ)
- Bất đẳng thức AM-GM
- Tổng dãy số
- Đạo hàm hàm hợp
- Tích phân cơ bản
- Số phức
- Xác suất

#### Hard (5-6 bước, 100đ)
- (Chưa có trong dataset hiện tại)

---

## Commands Hữu Ích

### Generate Rubrics
```bash
python manage.py generate_rubrics
```

### Check Rubric Status
```python
from core.models import Problem
total = Problem.objects.count()
with_rubric = Problem.objects.filter(rubric__isnull=False).count()
print(f'Coverage: {with_rubric}/{total}')
```

### View Rubric
```python
from core.models import Problem
import json

p = Problem.objects.get(id=1)
print(json.dumps(p.rubric, indent=2, ensure_ascii=False))
```

---

## Strict Grading Rules (Mới)

### Zero Tolerance
1. **Nonsense/Random** (e.g., "nn", "abc") → **0 điểm**
2. **Blank/Too Short** (< 10 chars) → **0 điểm**
3. **Wrong Answer** → Maximum **30%**
4. **Incorrect Logic** → **Cascade deduct**

### Scoring Philosophy
- **0-30 điểm**: Typical for flawed work
- **40-60 điểm**: Partially correct
- **70-80 điểm**: Mostly correct with minor errors
- **85-95 điểm**: Near perfect
- **100 điểm**: Completely correct with perfect justification

---

## Files Location

| Component | File Path |
|-----------|-----------|
| Service | `core/huggingface_service.py` |
| Rubric Generator | `core/management/commands/generate_rubrics.py` |
| Models | `core/models.py` (Problem.rubric, Submission.grading_details) |
| Settings | `mathforces/settings.py` (AI config) |

---

## Testing

```bash
# Run server
python manage.py runserver

# Submit solution via web
# → Stage 1: Extract steps
# → Stage 2: Grade with rubric
# → Store in submission.grading_details
```

---

**Status**: ✅ **PRODUCTION READY**

Tất cả 12 bài luyện tập đã có barem chi tiết, hệ thống AI grading hoạt động với 2-stage pipeline và cascade penalty.
