"""
Analytics Service for Teacher Dashboard
Aggregates student performance data and generates AI insights
"""

from django.db.models import Avg, Count, Q
from django.contrib.auth import get_user_model
from core.models import Submission, Class, Problem
from typing import Dict, List, Any
import json

User = get_user_model()


class AnalyticsService:
    """Service for generating teacher analytics and insights"""
    
    @staticmethod
    def get_class_stats(class_obj) -> Dict[str, Any]:
        """
        Get aggregate statistics for a class
        
        Args:
            class_obj: StudentClass instance
            
        Returns:
            Dict with class statistics
        """
        students = class_obj.students.all()
        student_ids = [s.id for s in students]
        
        # Get all submissions from students in this class
        submissions = Submission.objects.filter(user_id__in=student_ids)
        
        # Calculate stats
        total_students = students.count()
        total_submissions = submissions.count()
        avg_score = submissions.aggregate(Avg('score'))['score__avg'] or 0
        
        # Success rate (score >= 80)
        passing_submissions = submissions.filter(score__gte=80).count()
        success_rate = (passing_submissions / total_submissions * 100) if total_submissions > 0 else 0
        
        # Topic performance
        topic_stats = {}
        for submission in submissions:
            topic = submission.problem.topic
            if topic not in topic_stats:
                topic_stats[topic] = {'total': 0, 'sum': 0}
            topic_stats[topic]['total'] += 1
            topic_stats[topic]['sum'] += submission.score
        
        topic_performance = {
            topic: data['sum'] / data['total'] 
            for topic, data in topic_stats.items()
        }
        
        return {
            'total_students': total_students,
            'total_submissions': total_submissions,
            'avg_score': round(avg_score, 2),
            'success_rate': round(success_rate, 2),
            'topic_performance': topic_performance
        }
    
    @staticmethod
    def detect_struggling_students(class_obj, threshold=60) -> List[Dict[str, Any]]:
        """
        Identify students with consistently low scores
        
        Args:
            class_obj: StudentClass instance
            threshold: Score threshold to flag students
            
        Returns:
            List of struggling students with details
        """
        students = class_obj.students.all()
        struggling = []
        
        for student in students:
            submissions = Submission.objects.filter(user=student)
            if submissions.count() >= 3:  # Need at least 3 submissions
                avg_score = submissions.aggregate(Avg('score'))['score__avg'] or 0
                if avg_score < threshold:
                    struggling.append({
                        'student_id': student.id,
                        'username': student.username,
                        'avg_score': round(avg_score, 2),
                        'submission_count': submissions.count(),
                        'failed_count': submissions.filter(score__lt=80).count()
                    })
        
        # Sort by average score (lowest first)
        struggling.sort(key=lambda x: x['avg_score'])
        return struggling
    
    @staticmethod
    def get_score_distribution(class_obj) -> Dict[str, int]:
        """
        Get score distribution for class submissions
        
        Returns:
            Dict with score ranges and counts
        """
        students = class_obj.students.all()
        student_ids = [s.id for s in students]
        submissions = Submission.objects.filter(user_id__in=student_ids)
        
        distribution = {
            '0-20': 0,
            '21-40': 0,
            '41-60': 0,
            '61-80': 0,
            '81-100': 0
        }
        
        for sub in submissions:
            score = sub.score
            if score <= 20:
                distribution['0-20'] += 1
            elif score <= 40:
                distribution['21-40'] += 1
            elif score <= 60:
                distribution['41-60'] += 1
            elif score <= 80:
                distribution['61-80'] += 1
            else:
                distribution['81-100'] += 1
        
        return distribution
    
    @staticmethod
    def get_common_errors(class_obj) -> List[Dict[str, Any]]:
        """
        Analyze common knowledge errors across class
        
        Returns:
            List of common knowledge errors with frequency
        """
        students = class_obj.students.all()
        student_ids = [s.id for s in students]
        submissions = Submission.objects.filter(
            user_id__in=student_ids,
            grading_details__isnull=False
        )
        
        # Aggregate knowledge errors
        error_counts = {}
        for sub in submissions:
            if sub.grading_details and 'grading' in sub.grading_details:
                grading = sub.grading_details['grading']
                if 'knowledge_errors' in grading:
                    for error in grading['knowledge_errors']:
                        error_counts[error] = error_counts.get(error, 0) + 1
        
        # Sort by frequency
        common_errors = [
            {'error': error, 'count': count}
            for error, count in error_counts.items()
        ]
        common_errors.sort(key=lambda x: x['count'], reverse=True)
        
        return common_errors[:10]  # Top 10


def get_analytics_service():
    """Get analytics service instance"""
    return AnalyticsService()
