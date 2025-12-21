"""
HuggingFace AI Grading Service for MathForces

2-Stage Grading Pipeline:
1. Step Extraction: Qwen-7B extracts solution steps from markdown
2. Logic Checking & Grading: Qwen-7B checks logic and assigns scores
"""

import json
import requests
import logging
from typing import Dict, Any, Optional
from django.conf import settings
from huggingface_hub import InferenceClient

logger = logging.getLogger(__name__)


class HuggingFaceGradingService:
    """Service for AI-powered grading using Hugging Face Inference API"""
    
    def __init__(self):
        self.api_key = settings.HUGGINGFACE_API_KEY
        self.step_model = settings.HUGGINGFACE_STEP_EXTRACTION_MODEL
        self.grading_model = settings.HUGGINGFACE_GRADING_MODEL
        self.timeout = settings.HUGGINGFACE_TIMEOUT
        
        # Use InferenceClient instead of REST API (fixes 410 errors for Qwen)
        self.client = InferenceClient(token=self.api_key)
    
    
    def _call_inference_api(
        self, 
        model_id: str, 
        prompt: str, 
        max_tokens: int = 2000,
        temperature: float = 0.3
    ) -> str:
        """
        Call Hugging Face Inference API using chat_completion
        (Qwen models require conversational task, not text-generation)
        
        Args:
            model_id: Model identifier (e.g., 'Qwen/Qwen2.5-7B-Instruct')
            prompt: Input prompt
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature (lower = more deterministic)
            
        Returns:
            str: Generated text response
        """
        try:
            logger.info(f"Calling HF API (chat_completion): {model_id}")
            
            # Use chat_completion for Qwen models (conversational task)
            response = self.client.chat_completion(
                messages=[
                    {"role": "user", "content": prompt}
                ],
                model=model_id,
                max_tokens=max_tokens,
                temperature=temperature
            )
            
            # Extract response text
            return response.choices[0].message.content
                    
        except Exception as e:
            logger.error(f"API call error: {e}")
            raise
    
    def _build_step_extraction_prompt(self, markdown_content: str) -> str:
        """
        Build prompt for Stage 1: Step extraction
        
        Args:
            markdown_content: Student's solution in markdown format
            
        Returns:
            str: Formatted prompt for Qwen-3B
        """
        prompt = f"""Phân tích lời giải toán học sau thành các bước chi tiết. Giữ nguyên định dạng markdown và công thức LaTeX.

BÀI GIẢI:
{markdown_content}

YÊU CẦU:
- Tách thành các bước logic rõ ràng
- Giữ nguyên định dạng markdown và công thức LaTeX (ví dụ: $x^2$, $$\\frac{{a}}{{b}}$$)
- Mỗi bước phải có: số thứ tự, mô tả ngắn gọn, nội dung chi tiết
- Trích xuất các công thức quan trọng

QUAN TRỌNG: Trả lời CHÍNH XÁC theo định dạng JSON sau, không thêm text nào khác:

{{
  "steps": [
    {{
      "step_number": 1,
      "description": "Tóm tắt bước này",
      "content": "Nội dung chi tiết (markdown + LaTeX)",
      "formulas": ["công thức 1", "công thức 2"]
    }}
  ]
}}

Chỉ trả về JSON, không giải thích gì thêm."""

        return prompt
    
    def _build_grading_prompt(
        self, 
        steps_json: Dict[str, Any], 
        rubric_json: Dict[str, Any], 
        problem_statement: str
    ) -> str:
        """
        Build prompt for Stage 2: Logic checking and grading
        
        Args:
            steps_json: Extracted steps from Stage 1
            rubric_json: Grading rubric
            problem_statement: Original problem statement
            
        Returns:
            str: Formatted prompt for Qwen-7B
        """
        prompt = f"""You are a STRICT math teacher grading a student's solution. BE VERY CRITICAL.

PROBLEM:
{problem_statement}

RUBRIC (Total: {rubric_json.get('total_points', 100)} points):
{json.dumps(rubric_json, ensure_ascii=False, indent=2)}

STUDENT'S SOLUTION:
{json.dumps(steps_json, ensure_ascii=False, indent=2)}

GRADING RULES - FOLLOW STRICTLY:
1. If student's answer is NONSENSE (e.g., "nn", "abc", random text) → Give 0 points total
2. If student's answer is BLANK or TOO SHORT (< 10 chars) → Give 0 points total
3. If student's final answer is WRONG → Maximum 30% of total points
4. If ANY step has INCORRECT LOGIC → Deduct ALL points from that step AND all steps after it (cascade)
5. Only give FULL points if solution is COMPLETELY CORRECT with proper justification
6. Be STRICT with mathematical notation and reasoning

CRITICAL: MOST STUDENTS DESERVE 0-30 POINTS. Only exceptional work gets 80+.

Return JSON in this EXACT format:
{{
  "total_score": <number 0-100>,
  "max_score": {rubric_json.get('total_points', 100)},
  "step_scores": [
    {{
      "step_number": 1,
      "earned_points": <points>,
      "max_points": <from rubric>,
      "is_correct": true/false,
      "feedback": "Vietnamese feedback - be specific about errors",
      "errors": ["List specific mistakes"]
    }}
  ],
  "overall_feedback": "Overall assessment in Vietnamese - be critical",
  "knowledge_errors": ["Fundamental concepts student misunderstood"]
}}

REMEMBER: Be HARSH. If work looks random/nonsense → total_score = 0

Return ONLY valid JSON, no other text."""

        return prompt
    
    def _parse_json_response(self, response_text: str) -> Optional[Dict[str, Any]]:
        """
        Parse JSON from API response
        
        Args:
            response_text: Raw response text
            
        Returns:
            dict or None: Parsed JSON object
        """
        try:
            # Try direct JSON parsing
            return json.loads(response_text)
        except json.JSONDecodeError:
            # Try to extract JSON from markdown code block
            import re
            
            # Look for JSON in ```json ... ``` or ``` ... ```
            json_match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', response_text, re.DOTALL)
            if json_match:
                try:
                    return json.loads(json_match.group(1))
                except json.JSONDecodeError:
                    pass
            
            # Look for plain JSON object
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                try:
                    return json.loads(json_match.group(0))
                except json.JSONDecodeError:
                    pass
            
            logger.error(f"Failed to parse JSON from response: {response_text[:200]}")
            return None
    
    def extract_solution_steps(self, markdown_content: str) -> Dict[str, Any]:
        """
        Stage 1: Extract solution steps from markdown using Qwen-3B
        
        Args:
            markdown_content: Student's solution in markdown
            
        Returns:
            dict: JSON with extracted steps
        """
        logger.info("Stage 1: Extracting solution steps")
        
        prompt = self._build_step_extraction_prompt(markdown_content)
        
        try:
            response = self._call_inference_api(
                model_id=self.step_model,
                prompt=prompt,
                max_tokens=1500,
                temperature=0.2
            )
            
            parsed = self._parse_json_response(response)
            
            if parsed and 'steps' in parsed:
                logger.info(f"Successfully extracted {len(parsed['steps'])} steps")
                return parsed
            else:
                # Fallback: create simple single-step structure
                logger.warning("Failed to parse steps, using fallback")
                return {
                    "steps": [{
                        "step_number": 1,
                        "description": "Lời giải",
                        "content": markdown_content,
                        "formulas": []
                    }]
                }
        except Exception as e:
            logger.error(f"Step extraction error: {e}")
            # Fallback
            return {
                "steps": [{
                    "step_number": 1,
                    "description": "Lời giải",
                    "content": markdown_content,
                    "formulas": []
                }]
            }
    
    def grade_with_rubric(
        self, 
        steps_json: Dict[str, Any], 
        rubric_json: Dict[str, Any], 
        problem_statement: str
    ) -> Dict[str, Any]:
        """
        Stage 2: Grade solution using Qwen-7B with rubric
        
        Args:
            steps_json: Extracted steps from Stage 1
            rubric_json: Grading rubric
            problem_statement: Original problem statement
            
        Returns:
            dict: Grading results with scores and feedback
        """
        logger.info("Stage 2: Grading with rubric")
        
        prompt = self._build_grading_prompt(steps_json, rubric_json, problem_statement)
        
        try:
            response = self._call_inference_api(
                model_id=self.grading_model,
                prompt=prompt,
                max_tokens=2000,
                temperature=0.3
            )
            
            parsed = self._parse_json_response(response)
            
            if parsed and 'total_score' in parsed:
                logger.info(f"Grading successful: {parsed['total_score']}/{parsed.get('max_score', 100)}")
                return parsed
            else:
                # Fallback grading
                logger.warning("Failed to parse grading, using fallback")
                return self._fallback_grading(rubric_json)
        except Exception as e:
            logger.error(f"Grading error: {e}")
            return self._fallback_grading(rubric_json)
    
    def _fallback_grading(self, rubric_json: Dict[str, Any]) -> Dict[str, Any]:
        """
        Fallback grading when API fails
        
        Args:
            rubric_json: Grading rubric
            
        Returns:
            dict: Default grading result
        """
        total_points = rubric_json.get('total_points', 100)
        
        return {
            "total_score": int(total_points * 0.7),  # 70% as fallback
            "max_score": total_points,
            "step_scores": [],
            "overall_feedback": "Hệ thống chấm AI tạm thời gặp lỗi. Giáo viên sẽ chấm lại sau.",
            "knowledge_errors": []
        }


# Singleton instance
_hf_service = None

def get_huggingface_service() -> HuggingFaceGradingService:
    """Get singleton instance of HuggingFaceGradingService"""
    global _hf_service
    if _hf_service is None:
        _hf_service = HuggingFaceGradingService()
    return _hf_service
