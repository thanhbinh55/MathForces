"""
OpenAI-based AI Grading Service
Alternative to HuggingFace for 2-stage grading pipeline
"""

import json
import time
from django.conf import settings


class OpenAIGradingService:
    """Singleton service for OpenAI API grading"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        try:
            import openai
            self.client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
            self.model = settings.OPENAI_MODEL
            self._initialized = True
        except ImportError:
            raise Exception("OpenAI package not installed. Run: pip install openai")
        except Exception as e:
            raise Exception(f"Failed to initialize OpenAI client: {e}")
    
    def extract_solution_steps(self, markdown_content):
        """
        Stage 1: Extract solution steps from markdown
        Returns JSON with structured steps
        """
        prompt = f"""You are a math solution analyzer. Extract the solution steps from the following student's work.

Student's Solution (in Vietnamese):
{markdown_content}

Return a JSON object with this format:
{{
  "steps": [
    {{
      "step_number": 1,
      "description": "Brief description",
      "content": "Full step content with formulas",
      "formulas": ["list of LaTeX formulas used"]
    }}
  ]
}}

Preserve all LaTeX formulas and Vietnamese text. Be concise."""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a helpful math tutor who analyzes solutions."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=1000,
                response_format={"type": "json_object"}
            )
            
            result = response.choices[0].message.content
            return self._parse_json_response(result)
            
        except Exception as e:
            # Fallback to simple structure
            return {
                "steps": [{
                    "step_number": 1,
                    "description": "Solution",
                    "content": markdown_content[:200],
                    "formulas": []
                }],
                "error": str(e)
            }
    
    def grade_with_rubric(self, steps_json, rubric_json, problem_statement):
        """
        Stage 2: Grade solution using rubric
        Returns detailed grading results
        """
        prompt = f"""You are grading a math solution. Use the rubric to assign points.

PROBLEM:
{problem_statement}

STUDENT'S STEPS:
{json.dumps(steps_json, ensure_ascii=False, indent=2)}

RUBRIC:
{json.dumps(rubric_json, ensure_ascii=False, indent=2)}

GRADING RULES:
1. Check each step against rubric criteria
2. Assign points for each step (0 to max_points)
3. IMPORTANT: If a step is incorrect, deduct ALL points from that step AND all subsequent steps (cascade penalty)
4. Provide specific feedback in Vietnamese

Return JSON in this format:
{{
  "total_score": <sum of earned points>,
  "max_score": <rubric total_points>,
  "step_scores": [
    {{
      "step_number": 1,
      "earned_points": <points>,
      "max_points": <from rubric>,
      "is_correct": true/false,
      "feedback": "Vietnamese feedback",
      "errors": ["list of errors if any"]
    }}
  ],
  "overall_feedback": "Overall Vietnamese feedback",
  "knowledge_errors": ["Concepts student misunderstood"]
}}

Be fair but strict. Explain errors clearly in Vietnamese."""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a strict but fair math teacher grading solutions."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.2,
                max_tokens=2000,
                response_format={"type": "json_object"}
            )
            
            result = response.choices[0].message.content
            grading_result = self._parse_json_response(result)
            
            # Ensure required fields
            if 'total_score' not in grading_result:
                grading_result['total_score'] = rubric_json.get('total_points', 100) * 0.7
            if 'overall_feedback' not in grading_result:
                grading_result['overall_feedback'] = "Bai lam can cai thien."
            
            return grading_result
            
        except Exception as e:
            # Fallback to partial credit
            total_points = rubric_json.get('total_points', 100)
            return {
                "total_score": int(total_points * 0.7),
                "max_score": total_points,
                "step_scores": [],
                "overall_feedback": "He thong AI tam thoi gap loi. Giao vien se cham lai sau.",
                "knowledge_errors": [],
                "error": str(e)
            }
    
    def _parse_json_response(self, response_text):
        """Parse JSON from API response, handling markdown code blocks"""
        try:
            # Try direct parse
            return json.loads(response_text)
        except json.JSONDecodeError:
            # Try to extract JSON from markdown code block
            if '```json' in response_text:
                start = response_text.find('```json') + 7
                end = response_text.find('```', start)
                json_str = response_text[start:end].strip()
                return json.loads(json_str)
            elif '```' in response_text:
                start = response_text.find('```') + 3
                end = response_text.find('```', start)
                json_str = response_text[start:end].strip()
                return json.loads(json_str)
            else:
                raise


# Singleton getter
_service_instance = None

def get_openai_service():
    """Get or create OpenAI grading service instance"""
    global _service_instance
    if _service_instance is None:
        _service_instance = OpenAIGradingService()
    return _service_instance
