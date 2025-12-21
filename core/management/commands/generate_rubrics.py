from django.core.management.base import BaseCommand
from core.models import Problem
import json


class Command(BaseCommand):
    help = 'Generate rubric (barem diem) for all problems'
    
    def handle(self, *args, **kwargs):
        self.stdout.write('Generating rubrics for all problems...')
        
        # Get all problems without rubrics
        problems = Problem.objects.filter(rubric__isnull=True)
        
        if not problems.exists():
            self.stdout.write(self.style.SUCCESS('All problems already have rubrics!'))
            return
        
        updated_count = 0
        total_count = problems.count()
        
        for problem in problems:
            rubric = self.generate_rubric_for_problem(problem)
            problem.rubric = rubric
            problem.save()
            updated_count += 1
            # Use ASCII-only output to avoid Windows encoding issues
            self.stdout.write(f'  [{updated_count}/{total_count}] Generated for Problem ID {problem.id}')
        
        self.stdout.write(self.style.SUCCESS(f'Successfully generated rubrics for {updated_count} problems!'))
    
    def generate_rubric_for_problem(self, problem):
        """
        Generate appropriate rubric based on problem difficulty and topic
        """
        # Base rubric structure
        if problem.difficulty == 'easy':
            return self.generate_easy_rubric(problem)
        elif problem.difficulty == 'medium':
            return self.generate_medium_rubric(problem)
        else:  # hard
            return self.generate_hard_rubric(problem)
    
    def generate_easy_rubric(self, problem):
        """Generate rubric for easy problems (3-4 steps)"""
        topic = problem.topic.lower()
        
        if 'dai so' in topic or 'phuong trinh' in topic:
            return {
                "total_points": 100,
                "steps": [
                    {
                        "step_id": 1,
                        "description": "Xac dinh du kien va yeu cau bai toan",
                        "points": 15,
                        "criteria": ["Liet ke day du cac he so/du kien", "Nhan dang dang bai toan"]
                    },
                    {
                        "step_id": 2,
                        "description": "Phan tich va bien doi",
                        "points": 40,
                        "criteria": ["Chon phuong phap phu hop", "Bien doi dung"]
                    },
                    {
                        "step_id": 3,
                        "description": "Tim nghiem/ket qua",
                        "points": 35,
                        "criteria": ["Tinh toan chinh xac", "Tim day du cac nghiem"]
                    },
                    {
                        "step_id": 4,
                        "description": "Ket luan",
                        "points": 10,
                        "criteria": ["Tra loi dung yeu cau", "Trinh bay ro rang"]
                    }
                ]
            }
        
        elif 'hinh hoc' in topic:
            return {
                "total_points": 100,
                "steps": [
                    {
                        "step_id": 1,
                        "description": "Ve hinh va xac dinh du lieu",
                        "points": 20,
                        "criteria": ["Ve hinh chinh xac", "Ghi day du du kien"]
                    },
                    {
                        "step_id": 2,
                        "description": "Ap dung dinh ly/cong thuc",
                        "points": 45,
                        "criteria": ["Chon dinh ly dung", "Ap dung chinh xac"]
                    },
                    {
                        "step_id": 3,
                        "description": "Tinh toan va ket luan",
                        "points": 35,
                        "criteria": ["Tinh toan dung", "Ghi don vi"]
                    }
                ]
            }
        
        else:  # Generic easy problem
            return {
                "total_points": 100,
                "steps": [
                    {
                        "step_id": 1,
                        "description": "Phan tich de bai",
                        "points": 20,
                        "criteria": ["Nhan dang dang toan", "Xac dinh yeu cau"]
                    },
                    {
                        "step_id": 2,
                        "description": "Giai bai toan",
                        "points": 60,
                        "criteria": ["Ap dung phuong phap dung", "Tinh toan chinh xac"]
                    },
                    {
                        "step_id": 3,
                        "description": "Ket luan",
                        "points": 20,
                        "criteria": ["Tra loi day du", "Trinh bay ro rang"]
                    }
                ]
            }
    
    def generate_medium_rubric(self, problem):
        """Generate rubric for medium problems (4-5 steps)"""
        topic = problem.topic.lower()
        
        if 'giai tich' in topic or 'dao ham' in topic or 'tich phan' in topic:
            return {
                "total_points": 100,
                "steps": [
                    {
                        "step_id": 1,
                        "description": "Nhan dang dang bai toan",
                        "points": 10,
                        "criteria": ["Xac dinh loai ham", "Nhan dang phuong phap"]
                    },
                    {
                        "step_id": 2,
                        "description": "Ap dung cong thuc/dinh ly",
                        "points": 30,
                        "criteria": ["Chon cong thuc dung", "Ap dung chinh xac"]
                    },
                    {
                        "step_id": 3,
                        "description": "Bien doi va tinh toan",
                        "points": 40,
                        "criteria": ["Cac buoc bien doi hop li", "Tinh toan chinh xac"]
                    },
                    {
                        "step_id": 4,
                        "description": "Kiem tra va ket luan",
                        "points": 20,
                        "criteria": ["Kiem tra dieu kien (neu co)", "Trinh bay ket qua"]
                    }
                ]
            }
        
        elif 'xac suat' in topic or 'to hop' in topic:
            return {
                "total_points": 100,
                "steps": [
                    {
                        "step_id": 1,
                        "description": "Xac dinh khong gian mau",
                        "points": 20,
                        "criteria": ["Tim tong so truong hop", "Phan tich dung"]
                    },
                    {
                        "step_id": 2,
                        "description": "Xac dinh bien co thuan loi",
                        "points": 30,
                        "criteria": ["Liet ke cac truong hop thuan loi", "Dem dung so luong"]
                    },
                    {
                        "step_id": 3,
                        "description": "Tinh xac suat/to hop",
                        "points": 40,
                        "criteria": ["Ap dung cong thuc dung", "Tinh toan chinh xac"]
                    },
                    {
                        "step_id": 4,
                        "description": "Ket luan",
                        "points": 10,
                        "criteria": ["Dap so hop li", "Trinh bay ro"]
                    }
                ]
            }
        
        else:  # Generic medium problem
            return {
                "total_points": 100,
                "steps": [
                    {
                        "step_id": 1,
                        "description": "Phan tich yeu cau bai toan",
                        "points": 15,
                        "criteria": ["Hieu ro de bai", "Xac dinh dieu kien"]
                    },
                    {
                        "step_id": 2,
                        "description": "Chon phuong phap giai",
                        "points": 20,
                        "criteria": ["Lua chon phuong phap phu hop", "Giai thich ly do"]
                    },
                    {
                        "step_id": 3,
                        "description": "Thuc hien giai",
                        "points": 45,
                        "criteria": ["Cac buoc logic", "Tinh toan chinh xac"]
                    },
                    {
                        "step_id": 4,
                        "description": "Kiem tra va ket luan",
                        "points": 20,
                        "criteria": ["Kiem tra ket qua", "Dap so hop li"]
                    }
                ]
            }
    
    def generate_hard_rubric(self, problem):
        """Generate rubric for hard problems (5-6 steps)"""
        return {
            "total_points": 100,
            "steps": [
                {
                    "step_id": 1,
                    "description": "Phan tich toan hoc bai toan",
                    "points": 10,
                    "criteria": ["Hieu sau de bai", "Xac dinh cac dieu kien"]
                },
                {
                    "step_id": 2,
                    "description": "Xay dung chien luoc giai",
                    "points": 15,
                    "criteria": ["Chon phuong phap toi uu", "Lap ke hoach ro rang"]
                },
                {
                    "step_id": 3,
                    "description": "Thuc hien buoc 1 (phan chinh yeu)",
                    "points": 25,
                    "criteria": ["Ap dung dinh ly/phuong phap dung", "Bien doi hop li"]
                },
                {
                    "step_id": 4,
                    "description": "Thuc hien buoc 2 (phan bo sung)",
                    "points": 25,
                    "criteria": ["Tiep tuc giai nhan xet", "Xu ly cac truong hop dac biet"]
                },
                {
                    "step_id": 5,
                    "description": "Tong hop ket qua",
                    "points": 15,
                    "criteria": ["Kiem tra toan dien", "Trinh bay day du"]
                },
                {
                    "step_id": 6,
                    "description": "Nhan xet va ket luan",
                    "points": 10,
                    "criteria": ["Dap so chinh xac", "Co nhan xet (neu can)"]
                }
            ]
        }
