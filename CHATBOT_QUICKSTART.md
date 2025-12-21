# 🚀 Quick Start - VNPT Chatbot Grading

## ⚡ TL;DR - Bắt Đầu Nhanh

### Bước 1: Cấu Hình API (BẮT BUỘC)

Mở `f:/mathForces/mathforces/settings.py`, tìm dòng ~130, thay thế:

```python
CHATBOT_ACCESS_TOKEN = os.getenv('CHATBOT_ACCESS_TOKEN', 'ĐIỀN-TOKEN-THỰC-VÀO-ĐÂY')
CHATBOT_BOT_ID = os.getenv('CHATBOT_BOT_ID', 'ĐIỀN-BOT-ID-VÀO-ĐÂY')
CHATBOT_TOKEN_ID = os.getenv('CHATBOT_TOKEN_ID', 'ĐIỀN-TOKEN-ID-VÀO-ĐÂY')
CHATBOT_TOKEN_KEY = os.getenv('CHATBOT_TOKEN_KEY', 'ĐIỀN-TOKEN-KEY-VÀO-ĐÂY')
```

### Bước 2: Chạy Server

```bash
cd f:/mathForces
python manage.py runserver
```

### Bước 3: Test Ngay

1. Mở `http://localhost:8000`
2. Đăng nhập student
3. Vào bất kỳ bài tập nào
4. Tab **Markdown**, nhập:

```markdown
Giải: $x^2 - 5x + 6 = 0$

Đáp án: $x = 2$ hoặc $x = 3$
```

5. Click **Nộp bài** → Chatbot sẽ chấm!

---

## 📋 Đã Làm Được Gì?

✅ **Chấm bài tự động bằng AI**: Markdown submissions → VNPT chatbot grades
✅ **Render công thức toán**: LaTeX formulas với KaTeX  
✅ **Thông báo upload ảnh**: "Đang phát triển" message
✅ **Xử lý lỗi**: Fallback to random grading nếu API fail

---

## 📖 Chi Tiết Hơn?

| Tài Liệu | Nội Dung |
|----------|----------|
| **walkthrough.md** | Tổng quan toàn bộ implementation |
| **api_configuration_guide.md** | Hướng dẫn config và test |
| **grading_prompt_guide.md** | Cách viết prompt chấm bài |
| **implementation_plan.md** | Kế hoạch kỹ thuật chi tiết |

---

## 🎯 Ví Dụ Prompt Tốt

```
Bạn là giáo viên toán. Chấm bài:

ĐỀ: [đề bài]
BÀI LÀM: [lời giải học sinh]

Trả lời:
ĐIỂM: [0-100]
NHẬN XÉT: [ưu điểm, thiếu sót, đề xuất]
```

---

## 🆘 Gặp Lỗi?

**Chatbot không chấm?**
→ Check credentials trong settings.py

**Công thức không hiện?**
→ Dùng `$...$` cho inline, `$$...$$` cho display

**API timeout?**
→ Hệ thống tự fallback về random grading

---

## 📞 Files Quan Trọng

```
core/chatbot_service.py      ← Chatbot integration logic
core/views.py                 ← Grading functions (line 146, 808)
mathforces/settings.py        ← API config (line ~130)
static/js/main.js             ← KaTeX rendering
templates/practice/problem_detail.html ← UI updates
```

---

## ✨ Tính Năng Nâng Cao (Tương Lai)

- [ ] Streaming responses (real-time feedback)
- [ ] Image upload với OCR
- [ ] Teacher manual override
- [ ] Analytics dashboard

---

**Created**: 2025-12-20  
**Status**: ✅ Ready for Use (after API config)  
**Dependencies**: requests (✅ installed), KaTeX (CDN), VNPT API credentials
