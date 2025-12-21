"""
VNPT Chatbot Service for Automated Grading

This module provides integration with VNPT's chatbot API to automatically
grade student math submissions using AI-powered evaluation.
"""

import os
import json
import requests
import re
from django.conf import settings


class ChatbotGradingService:
    """Service class for interacting with VNPT Chatbot API for grading"""
    
    def __init__(self):
        self.api_url = settings.CHATBOT_API_URL
        self.access_token = settings.CHATBOT_ACCESS_TOKEN
        self.bot_id = settings.CHATBOT_BOT_ID
        self.token_id = settings.CHATBOT_TOKEN_ID
        self.token_key = settings.CHATBOT_TOKEN_KEY
    
    def _get_headers(self):
        """Generate headers for API request"""
        return {
            'Authorization': f'Bearer {self.access_token}',
            'Token-id': self.token_id,
            'Token-key': self.token_key,
            'Content-Type': 'application/json'
        }
    
    def _generate_grading_prompt(self, problem, student_answer):
        """
        Generate a structured prompt for chatbot grading
        
        Args:
            problem: Problem object with statement, topic, difficulty
            student_answer: Student's submitted answer (markdown)
            
        Returns:
            str: Formatted prompt for chatbot API
        """
        prompt = f"""Bạn là một giáo viên toán học chuyên nghiệp. Hãy chấm bài tập sau:

**CHỦ ĐỀ:** {problem.topic}
**ĐỘ KHÓ:** {problem.get_difficulty_display()}

**ĐỀ BÀI:**
{problem.statement}
"""
        
        if problem.solution:
            prompt += f"""
**ĐÁP ÁN THAM KHẢO:**
{problem.solution}
"""
        
        prompt += f"""
**LỜI GIẢI CỦA HỌC SINH:**
{student_answer}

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
        
        return prompt
    
    def _parse_grading_response(self, response_text):
        """
        Parse chatbot response to extract score and feedback
        
        Args:
            response_text: Full text response from chatbot
            
        Returns:
            dict: {'score': int, 'feedback': str}
        """
        # Extract score using regex
        score_match = re.search(r'ĐIỂM:\s*(\d+)', response_text)
        score = int(score_match.group(1)) if score_match else 50
        
        # Extract feedback (everything after "NHẬN XÉT:")
        feedback_match = re.search(r'NHẬN XÉT:(.*)', response_text, re.DOTALL)
        feedback = feedback_match.group(1).strip() if feedback_match else response_text
        
        # Clamp score between 0-100
        score = min(max(score, 0), 100)
        
        return {
            'score': score,
            'feedback': feedback if feedback else response_text
        }
    
    def _call_chatbot_api(self, prompt):
        """
        Call VNPT chatbot API with the given prompt
        
        Args:
            prompt: The grading prompt text
            
        Returns:
            str: Response text from chatbot
        """
        # Check if bot_id is configured
        if not self.bot_id or self.bot_id == '':
            print("⚠️ Warning: CHATBOT_BOT_ID not configured. Skipping chatbot grading.")
            raise Exception("Bot ID not configured")
        
        payload = {
            "bot_id": self.bot_id,
            "sender_id": f"mathforces_{os.urandom(4).hex()}",
            "text": prompt,
            "input_channel": "livechat",
            "session_id": f"session_{os.urandom(4).hex()}",
            "metadata": {"button_variables": []}
        }
        
        try:
            response = requests.post(
                self.api_url,
                headers=self._get_headers(),
                json=payload,
                timeout=30
            )
            response.raise_for_status()
            
            # Parse response
            data = response.json()
            
            # Extract text from card_data
            response_text = ""
            if isinstance(data, list):
                for item in data:
                    if 'sb' in item and 'card_data' in item['sb']:
                        for card in item['sb']['card_data']:
                            if card.get('type') == 'text':
                                response_text += card.get('data', {}).get('text', '') + "\n"
            
            return response_text.strip() if response_text else str(data)
            
        except requests.exceptions.RequestException as e:
            print(f"Chatbot API Error: {e}")
            # Return fallback response
            return "ĐIỂM: 50\n\nNHẬN XÉT:\n⚠️ Hệ thống chấm tự động gặp lỗi. Giáo viên sẽ chấm lại sau."
    
    def grade_submission(self, problem, student_answer):
        """
        Grade a student's submission using chatbot AI
        
        Args:
            problem: Problem object
            student_answer: Student's answer text (markdown)
            
        Returns:
            dict: {'score': int, 'feedback': str}
        """
        # Generate prompt
        prompt = self._generate_grading_prompt(problem, student_answer)
        
        # Call API
        response_text = self._call_chatbot_api(prompt)
        
        # Parse response
        result = self._parse_grading_response(response_text)
        
        return result


# Singleton instance
_chatbot_service = None

def get_chatbot_service():
    """Get singleton instance of ChatbotGradingService"""
    global _chatbot_service
    if _chatbot_service is None:
        _chatbot_service = ChatbotGradingService()
    return _chatbot_service
