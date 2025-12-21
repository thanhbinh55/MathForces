"""
AI Insight Generator for Student Performance Analysis
Uses Qwen 7B to generate actionable insights for teachers
"""

from django.contrib.auth import get_user_model
from core.huggingface_service import get_huggingface_service
import json
import logging

logger = logging.getLogger(__name__)
User = get_user_model()


class InsightGenerator:
    """Generate AI-powered insights for student performance"""
    
    def __init__(self):
        self.ai_service = get_huggingface_service()
    
    def generate_student_insights(self, student, submissions) -> dict:
        """
        Generate detailed insights for a specific student
        
        Args:
            student: User instance
            submissions: QuerySet of student's submissions
            
        Returns:
            Dict with AI-generated insights
        """
        if submissions.count() == 0:
            return {
                'knowledge_gaps': ['Chưa có dữ liệu'],
                'recommendations': ['Học sinh cần làm thêm bài tập'],
                'practice_suggestions': []
            }
        
        # Prepare data for AI
        avg_score = sum(s.score for s in submissions) / submissions.count()
        failed_problems = [
            s.problem.title for s in submissions if s.score < 80
        ]
        
        # Collect knowledge errors
        knowledge_errors = []
        for sub in submissions:
            if sub.grading_details and 'grading' in sub.grading_details:
                grading = sub.grading_details['grading']
                if 'knowledge_errors' in grading:
                    knowledge_errors.extend(grading['knowledge_errors'])
        
        # Build prompt
        prompt = self._build_insight_prompt(
            student.username,
            avg_score,
            submissions.count(),
            failed_problems[:5],  # Top 5 failed
            knowledge_errors[:10]  # Top 10 errors
        )
        
        try:
            # Call AI
            response = self.ai_service._call_inference_api(
                model_id=self.ai_service.step_model,
                prompt=prompt,
                max_tokens=500,
                temperature=0.4
            )
            
            # Parse JSON response
            insights = self.ai_service._parse_json_response(response)
            
            if insights:
                return insights
            else:
                return self._fallback_insights(avg_score, knowledge_errors)
                
        except Exception as e:
            logger.error(f"Insight generation error: {e}")
            return self._fallback_insights(avg_score, knowledge_errors)
    
    def _build_insight_prompt(self, username, avg_score, submission_count, 
                             failed_problems, knowledge_errors) -> str:
        """Build prompt for AI insight generation"""
        
        prompt = f"""Analyze student performance and provide insights.

STUDENT: {username}
SUBMISSIONS: {submission_count}
AVERAGE SCORE: {avg_score:.1f}/100
FAILED PROBLEMS: {', '.join(failed_problems) if failed_problems else 'None'}
COMMON ERRORS: {', '.join(set(knowledge_errors[:5])) if knowledge_errors else 'None'}

Generate JSON with:
1. knowledge_gaps: List of 3-5 specific concepts student is weak in (Vietnamese)
2. recommendations: List of 3 actionable steps for teacher (Vietnamese)
3. practice_suggestions: List of 2-3 specific topics to practice (Vietnamese)

Return ONLY valid JSON:
{{
  "knowledge_gaps": ["Kien thuc 1", "Kien thuc 2"],
  "recommendations": ["Goi y 1", "Goi y 2"],
  "practice_suggestions": ["Chu de 1", "Chu de 2"]
}}"""

        return prompt
    
    def _fallback_insights(self, avg_score, knowledge_errors) -> dict:
        """Fallback insights when AI fails"""
        
        gaps = list(set(knowledge_errors[:3])) if knowledge_errors else [
            'Can lam them bai tap de danh gia'
        ]
        
        if avg_score < 50:
            recs = [
                'Can on lai kien thuc co ban',
                'Lam bai tap tu de den kho',
                'Gap rieng de huong dan chi tiet'
            ]
        elif avg_score < 70:
            recs = [
                'Can luyen tap them phuong phap giai',
                'Chu y cac buoc bien doi',
                'Lam them bai tap tuong tu'
            ]
        else:
            recs = [
                'Khong dinh ky nang hien tai',
                'Them thach thuc voi bai kho hon',
                'Giai thich cho ban khac'
            ]
        
        return {
            'knowledge_gaps': gaps,
            'recommendations': recs,
            'practice_suggestions': ['Can danh gia sau hon']
        }


def get_insight_generator():
    """Get insight generator instance"""
    return InsightGenerator()
