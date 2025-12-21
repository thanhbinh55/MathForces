"""
Test script để kiểm tra kết nối VNPT Chatbot API

Chạy script này để test API credentials trước khi sử dụng trong production:
python test_chatbot_api.py
"""

import requests
import json

# API Configuration (lấy từ settings.py)
API_URL = 'https://assistant-stream.vnpt.vn/v1/conversation'
ACCESS_TOKEN = 'Bearer eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0cmFuc2FjdGlvbl9pZCI6IjM2ODY3ZjFhLWRkYzItNGE5OC05NDc5LWEyZjhlMjk2ZDg0YSIsInN1YiI6ImFiMjhiYjllLWQ1MTgtMTFmMC04Njc4LWQ3OGQyZGE1MDE1ZCIsImF1ZCI6WyJyZXN0c2VydmljZSJdLCJ1c2VyX25hbWUiOiJuaGFuMjIwMzIwMDZAZ21haWwuY29tIiwic2NvcGUiOlsicmVhZCJdLCJpc3MiOiJodHRwczovL2xvY2FsaG9zdCIsIm5hbWUiOiJuaGFuMjIwMzIwMDZAZ21haWwuY29tIiwidXVpZF9hY2NvdW50IjoiYWIyOGJiOWUtZDUxOC0xMWYwLTg2NzgtZDc4ZDJkYTUwMTVkIiwiYXV0aG9yaXRpZXMiOlsiVVNFUiIsIlRSQUNLXzEiXSwianRpIjoiZTgwYjBhZWEtZTFmNC00ODExLWIyMjYtMzEzNDZmOTZkNjYyIiwiY2xpZW50X2lkIjoiYWRtaW5hcHAifQ.JYLN6MFhVoibDsxPLnRzOTRFAwVwwDCW1JRuRSYt1YWm_VwU4SwKEvJRWrLRJbnyMy3dqrbIpNSfQpN_hC_Ou0dhCAxiBs7QHt1YeZgc5orlfAxhCWUPtp6uqyBF0ZI3xeLjuli1kVV32UGTFaZXGZkNs6nX7ZmgHjs4WeazJIO1ahKISFBbjVyX_Ebv2myi4BeKDA767Pt8BFcEPWDR49uKCmDjN3zN_RS7h-0oeTbwZWvpAa3P-Lnd2kG3pGGF-7Trlyhla8df418m_25cIO1JxLDE7vyHIZ_hToqsjRKMBnDIutRf0YKhrd-ciTrHKtsCV8qfRfi_kKu6i2qTCg'
TOKEN_ID = '45fb0976-30f3-3ce4-e063-63199f0a40b2'
TOKEN_KEY = 'MFwwDQYJKoZIhvcNAQEBBQADSwAwSAJBANCYal3jyhP/mtOi1wNK/icUZiz4hZpaF5h3ZJ1ArMcmgayJOm7hVvBvU4xpNs4lDldFNy9gATXgjbp5j1HXT5UCAwEAAQ=='
BOT_ID = 'YOUR_BOT_ID_HERE'  # ← CẦN ĐIỀN BOT_ID

def test_api_connection():
    """Test basic API connection"""
    
    print("=" * 60)
    print("VNPT Chatbot API Connection Test")
    print("=" * 60)
    
    # Check bot_id
    if BOT_ID == 'YOUR_BOT_ID_HERE':
        print("❌ LỖI: Chưa cấu hình BOT_ID!")
        print("   Vui lòng sửa dòng BOT_ID trong file này.")
        return
    
    # Prepare request
    headers = {
        'Authorization': ACCESS_TOKEN,
        'Token-id': TOKEN_ID,
        'Token-key': TOKEN_KEY,
        'Content-Type': 'application/json'
    }
    
    payload = {
        "bot_id": BOT_ID,
        "sender_id": "test_user_123",
        "text": "Xin chào, tôi là hệ thống MathForces. Bạn có thể giúp tôi chấm bài toán không?",
        "input_channel": "livechat",
        "session_id": "test_session_123",
        "metadata": {"button_variables": []}
    }
    
    print("\n📡 Đang gọi API...")
    print(f"URL: {API_URL}")
    print(f"Bot ID: {BOT_ID}")
    
    try:
        response = requests.post(
            API_URL,
            headers=headers,
            json=payload,
            timeout=15
        )
        
        print(f"\n📊 Status Code: {response.status_code}")
        
        if response.status_code == 200:
            print("✅ KẾT NỐI THÀNH CÔNG!")
            print("\n📝 Response:")
            try:
                data = response.json()
                print(json.dumps(data, indent=2, ensure_ascii=False))
            except:
                print(response.text)
        else:
            print(f"❌ LỖI: Status {response.status_code}")
            print(f"Response: {response.text}")
            
    except requests.exceptions.Timeout:
        print("❌ LỖI: Timeout - API không phản hồi trong 15 giây")
    except requests.exceptions.ConnectionError:
        print("❌ LỖI: Không thể kết nối đến API")
    except Exception as e:
        print(f"❌ LỖI: {str(e)}")
    
    print("\n" + "=" * 60)


def test_grading_prompt():
    """Test với prompt chấm bài toán thực tế"""
    
    if BOT_ID == 'YOUR_BOT_ID_HERE':
        print("❌ Cần cấu hình BOT_ID trước!")
        return
    
    print("\n" + "=" * 60)
    print("Test Grading Prompt")
    print("=" * 60)
    
    grading_prompt = """Bạn là một giáo viên toán học chuyên nghiệp. Hãy chấm bài tập sau:

**CHỦ ĐỀ:** Đại số
**ĐỘ KHÓ:** Dễ

**ĐỀ BÀI:**
Giải phương trình: x² - 5x + 6 = 0

**LỜI GIẢI CỦA HỌC SINH:**
Ta có: x² - 5x + 6 = 0
Phân tích thành nhân tử: (x - 2)(x - 3) = 0
Vậy x = 2 hoặc x = 3

**YÊU CẦU CHẤM ĐIỂM:**
1. Đánh giá tính chính xác của lời giải (0-100 điểm)
2. Kiểm tra phương pháp và logic giải
3. Đánh giá cách trình bày

**ĐỊNH DẠNG PHẢN HỒI (BẮT BUỘC):**

ĐIỂM: [số từ 0-100]

NHẬN XÉT:
✅ Ưu điểm:
- [điểm tốt]

⚠️ Thiếu sót:
- [lỗi sai]

💡 Đề xuất:
- [cải thiện]
"""
    
    headers = {
        'Authorization': ACCESS_TOKEN,
        'Token-id': TOKEN_ID,
        'Token-key': TOKEN_KEY,
        'Content-Type': 'application/json'
    }
    
    payload = {
        "bot_id": BOT_ID,
        "sender_id": "mathforces_test",
        "text": grading_prompt,
        "input_channel": "livechat",
        "session_id": "grading_test_123",
        "metadata": {"button_variables": []}
    }
    
    print("\n📡 Đang gửi prompt chấm bài...")
    
    try:
        response = requests.post(
            API_URL,
            headers=headers,
            json=payload,
            timeout=30
        )
        
        if response.status_code == 200:
            print("✅ CHATBOT ĐÃ PHẢN HỒI!")
            print("\n📝 Kết quả chấm bài:")
            print("-" * 60)
            try:
                data = response.json()
                # Extract text from response
                if isinstance(data, list):
                    for item in data:
                        if 'sb' in item and 'card_data' in item['sb']:
                            for card in item['sb']['card_data']:
                                if card.get('type') == 'text':
                                    print(card.get('data', {}).get('text', ''))
                else:
                    print(json.dumps(data, indent=2, ensure_ascii=False))
            except:
                print(response.text)
            print("-" * 60)
        else:
            print(f"❌ Lỗi: {response.status_code}")
            print(response.text)
            
    except Exception as e:
        print(f"❌ Lỗi: {str(e)}")


if __name__ == "__main__":
    # Test 1: Basic connection
    test_api_connection()
    
    # Test 2: Grading prompt (nếu test 1 thành công)
    user_input = input("\nBạn có muốn test prompt chấm bài không? (y/n): ")
    if user_input.lower() == 'y':
        test_grading_prompt()
    
    print("\n✨ Test hoàn tất!")
    print("Nếu mọi thứ OK, bạn có thể chạy server Django và test trên web interface.")
