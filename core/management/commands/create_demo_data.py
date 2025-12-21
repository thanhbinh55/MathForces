from django.core.management.base import BaseCommand
from django.utils import timezone
from django.db import models
from datetime import timedelta
from core.models import *
import random

class Command(BaseCommand):
    help = 'Create demo data for MathForces'
    
    def handle(self, *args, **kwargs):
        self.stdout.write('Creating demo data...')
        
        # Create teachers
        teachers = []
        teacher_names = ['GV Nguyen Van A', 'GV Tran Thi B', 'GV Le Van C']
        for name in teacher_names:
            teacher, _ = CustomUser.objects.get_or_create(
                username=name.replace(' ', '_').lower(),
                defaults={
                    'email': f"{name.replace(' ', '_').lower()}@mathforces.vn",
                    'user_type': 'teacher',
                    'school': 'THPT Chuyên Lê Hồng Phong',
                }
            )
            teacher.set_password('password123')
            teacher.save()
            teachers.append(teacher)
            self.stdout.write(f'Created teacher: {teacher.username}')
        
        # Create students
        students = []
        student_data = [
            ('Nguyen Minh Duc', 'Lớp 10', 'THPT Chuyên Lê Hồng Phong', 1850),
            ('Tran Thanh Tam', 'Lớp 11', 'THPT Trần Phú', 1650),
            ('Le Hoang Nam', 'Lớp 10', 'THPT Nguyễn Huệ', 1450),
            ('Pham Thi Huong', 'Lớp 12', 'THPT Chuyên Lê Hồng Phong', 2100),
            ('Hoang Van Binh', 'Lớp 11', 'THPT Chu Văn An', 1300),
            ('Vo Thi Mai', 'Lớp 10', 'THPT Lê Quý Đôn', 1550),
            ('Dang Quoc Cuong', 'Lớp 12', 'THPT Trần Đại Nghĩa', 1950),
            ('Bui Thi Lan', 'Lớp 11', 'THPT Chuyên Lê Hồng Phong', 1750),
        ]
        
        for name, grade, school, rating in student_data:
            student, _ = CustomUser.objects.get_or_create(
                username=name.replace(' ', '_').lower(),
                defaults={
                    'email': f"{name.replace(' ', '_').lower()}@student.vn",
                    'user_type': 'student',
                    'grade': grade,
                    'school': school,
                    'rating': rating,
                }
            )
            student.set_password('password123')
            student.update_ranking()
            student.save()
            students.append(student)
            self.stdout.write(f'Created student: {student.username}')
        
        # Create problems
        problems = []
        problem_data = [
            ('Phương trình bậc hai', 'Tìm nghiệm của phương trình x² - 5x + 6 = 0', 'easy', 'Đại số', 'Lớp 10', 'Phân tích thành (x-2)(x-3) = 0, suy ra x = 2 hoặc x = 3'),
            ('Bất đẳng thức AM-GM', 'Cho a, b > 0. Chứng minh a + b ≥ 2√(ab)', 'medium', 'Bất đẳng thức', 'Lớp 10', 'Sử dụng (√a - √b)² ≥ 0'),
            ('Tổng dãy số', 'Tính tổng S = 1 + 2 + 3 + ... + 100', 'easy', 'Dãy số', 'Lớp 11', 'S = n(n+1)/2 = 100×101/2 = 5050'),
            ('Đạo hàm hàm hợp', 'Tính đạo hàm của y = sin(2x + 1)', 'medium', 'Giải tích', 'Lớp 12', "y' = 2cos(2x + 1)"),
            ('Tích phân cơ bản', 'Tính ∫(0 to 1) x² dx', 'medium', 'Tích phân', 'Lớp 12', '∫x² dx = x³/3, từ 0 đến 1 = 1/3'),
            ('Hình học không gian', 'Tính thể tích khối lập phương cạnh 5cm', 'easy', 'Hình học', 'Lớp 10', 'V = a³ = 5³ = 125 cm³'),
            ('Số phức', 'Tìm phần thực và phần ảo của z = (1+i)²', 'medium', 'Số phức', 'Lớp 12', 'z = 1 + 2i + i² = 1 + 2i - 1 = 2i'),
            ('Xác suất', 'Tung 2 con xúc xắc, tính xác suất tổng bằng 7', 'medium', 'Xác suất', 'Lớp 11', 'Có 6 cách: (1,6)(2,5)(3,4)(4,3)(5,2)(6,1). P = 6/36 = 1/6'),
            ('Logarit', 'Tính log₂(8)', 'easy', 'Mũ và logarit', 'Lớp 12', '2³ = 8 nên log₂(8) = 3'),
            ('Hệ phương trình', 'Giải hệ: x + y = 5, x - y = 1', 'easy', 'Đại số', 'Lớp 10', 'Cộng 2 phương trình: 2x = 6, x = 3. Suy ra y = 2'),
            ('Tam giác vuông', 'Cho tam giác vuông ABC, góc C = 90°, AB = 10, AC = 6. Tính BC', 'easy', 'Hình học', 'Lớp 10', 'BC² = AB² - AC² = 100 - 36 = 64, BC = 8'),
            ('Tổ hợp', 'Tính C(5,2)', 'easy', 'Tổ hợp', 'Lớp 11', 'C(5,2) = 5!/(2!×3!) = 10'),
        ]
        
        for title, statement, difficulty, topic, grade, solution in problem_data:
            problem, _ = Problem.objects.get_or_create(
                title=title,
                defaults={
                    'statement': statement,
                    'difficulty': difficulty,
                    'topic': topic,
                    'grade': grade,
                    'solution': solution,
                    'attempt_count': random.randint(50, 200),
                    'solve_count': random.randint(20, 100),
                }
            )
            problems.append(problem)
        
        self.stdout.write(f'Created {len(problems)} problems')
        
        # Create contests
        now = timezone.now()
        contests_data = [
            # More historic contests for rating history
            ('Olympic Toán Hồ Chí Minh 2023', 'Lớp 12', now - timedelta(days=90), now - timedelta(days=89)),
            ('Kỳ thi Toán học trực tuyến tháng 9', 'Lớp 11', now - timedelta(days=75), now - timedelta(days=74)),
            ('Olympic Toán Đà Nẵng 2023', 'Lớp 10', now - timedelta(days=60), now - timedelta(days=59)),
            ('Cuộc thi Toán nâng cao tháng 10', 'Lớp 12', now - timedelta(days=45), now - timedelta(days=44)),
            ('Olympic Toán Hà Nội 2024', 'Lớp 10', now - timedelta(days=30), now - timedelta(days=29)),
            ('Olympic Toán Huế 2024', 'Lớp 11', now - timedelta(days=15), now - timedelta(days=14)),
            ('Cuộc thi Toán học trực tuyến', 'Lớp 11', now - timedelta(hours=2), now + timedelta(hours=2)),
            ('Kỳ thi Olympic Toán Quốc gia 2024', 'Lớp 12', now + timedelta(days=7), now + timedelta(days=8)),
        ]
        
        contests = []
        for name, grade, start, end in contests_data:
            contest, _ = Contest.objects.get_or_create(
                name=name,
                defaults={
                    'description': f'Cuộc thi dành cho học sinh {grade}',
                    'grade': grade,
                    'start_time': start,
                    'end_time': end,
                }
            )
            
            # Add problems to contest
            contest_problems = random.sample(problems, min(5, len(problems)))
            for i, problem in enumerate(contest_problems):
                ContestProblem.objects.get_or_create(
                    contest=contest,
                    problem=problem,
                    defaults={'order': i, 'points': 100}
                )
            
            # Add participants
            participants = random.sample(students, random.randint(3, 6))
            for student in participants:
                contest.participants.add(student)
            
            contests.append(contest)
        
        self.stdout.write(f'Created {len(contests)} contests')
        
        # Create submissions
        for contest in contests:
            if contest.status == 'past' or contest.status == 'ongoing':
                for participant in contest.participants.all():
                    contest_problems = ContestProblem.objects.filter(contest=contest)
                    for cp in contest_problems:
                        if random.random() > 0.3:  # 70% chance of submission
                            score = random.randint(60, 100)
                            Submission.objects.get_or_create(
                                user=participant,
                                problem=cp.problem,
                                contest=contest,
                                defaults={
                                    'answer_type': 'markdown',
                                    'content': 'Demo solution',
                                    'score': score,
                                    'feedback': 'Good work!'
                                }
                            )
        
        # Create rating history for past contests
        self.stdout.write('Creating rating history...')
        for contest in contests:
            if contest.status == 'past':
                # Get leaderboard
                participant_scores = []
                for participant in contest.participants.all():
                    total_score = Submission.objects.filter(
                        user=participant,
                        contest=contest
                    ).aggregate(total=models.Sum('score'))['total'] or 0
                    participant_scores.append((participant, total_score))
                
                # Sort by score (descending)
                participant_scores.sort(key=lambda x: x[1], reverse=True)
                
                # Create rating history for each participant
                for rank, (participant, score) in enumerate(participant_scores, 1):
                    # Calculate rating change based on rank
                    if rank == 1:
                        rating_change = random.randint(100, 150)
                    elif rank <= 3:
                        rating_change = random.randint(50, 100)
                    elif rank <= len(participant_scores) // 2:
                        rating_change = random.randint(0, 50)
                    else:
                        rating_change = random.randint(-50, 0)
                    
                    rating_before = participant.rating - rating_change
                    
                    RatingHistory.objects.get_or_create(
                        user=participant,
                        contest=contest,
                        defaults={
                            'rating_before': rating_before,
                            'rating_after': participant.rating,
                            'rating_change': rating_change,
                            'rank': rank
                        }
                    )
        
        self.stdout.write('Created rating history entries')
        
        # Create comments
        for problem in random.sample(problems, 5):
            for student in random.sample(students, 3):
                comment = Comment.objects.create(
                    problem=problem,
                    user=student,
                    content=f'Bài này rất hay! Cảm ơn thầy/cô đã ra đề.',
                    upvotes=random.randint(1, 10)
                )
                # Add random upvoters
                upvoters = random.sample(students, min(comment.upvotes, len(students)))
                for upvoter in upvoters:
                    comment.upvoted_by.add(upvoter)
        
        # Create forum posts
        forum_topics = [
            ('Cách học Toán hiệu quả', 'Mình muốn hỏi các bạn có cách nào để học Toán hiệu quả không? Mình thấy học mãi vẫn không tiến bộ.'),
            ('Giải đáp thắc mắc về Tích phân', 'Các bạn có thể giải thích cho mình về tích phân được không? Mình không hiểu lắm về phần này.'),
            ('Tài liệu luyện thi Olympic', 'Mọi người có tài liệu nào hay để luyện thi Olympic Toán không? Chia sẻ với mình nhé!'),
            ('Mẹo giải nhanh phương trình', 'Mình có một số mẹo giải nhanh phương trình bậc hai muốn chia sẻ với mọi người.'),
        ]
        
        for title, content in forum_topics:
            author = random.choice(students)
            post = ForumPost.objects.create(
                user=author,
                title=title,
                content=content,
                upvotes=random.randint(2, 15)
            )
            
            # Add upvoters
            upvoters = random.sample(students, min(post.upvotes, len(students)))
            for upvoter in upvoters:
                post.upvoted_by.add(upvoter)
            
            # Add comments
            for commenter in random.sample(students, random.randint(1, 3)):
                ForumComment.objects.create(
                    post=post,
                    user=commenter,
                    content='Cảm ơn bạn đã chia sẻ!'
                )
        
        self.stdout.write('Created forum posts and comments')
        
        # Create classes
        for teacher in teachers:
            for i in range(2):
                class_obj = Class.objects.create(
                    teacher=teacher,
                    name=f'Lớp Toán nâng cao {i+1}',
                    description=f'Lớp học nâng cao dành cho học sinh giỏi Toán'
                )
                
                # Add students
                class_students = random.sample(students, random.randint(3, 5))
                for student in class_students:
                    ClassStudent.objects.get_or_create(
                        class_obj=class_obj,
                        student=student
                    )
        
        self.stdout.write('Created classes')
        
        # Create assignments with problems
        self.stdout.write('Creating assignments...')
        for teacher in teachers:
            classes = Class.objects.filter(teacher=teacher)
            for class_obj in classes:
                # Create 2-3 assignments per class
                for i in range(random.randint(2, 3)):
                    # Vary deadlines
                    if i == 0:
                        deadline = now + timedelta(days=random.randint(3, 7))  # upcoming
                    elif i == 1:
                        deadline = now + timedelta(days=random.randint(1, 2))  # soon
                    else:
                        deadline = now - timedelta(days=random.randint(1, 3))  # overdue
                    
                    assignment = Assignment.objects.create(
                        class_obj=class_obj,
                        title=f'Bài tập {["Đại số", "Hình học", "Giải tích"][i]}',
                        description=f'Bài tập về {["phương trình và bất đẳng thức", "hình học không gian", "đạo hàm và tích phân"][i]}',
                        deadline=deadline
                    )
                    
                    # Add 3-5 problems to each assignment
                    assignment_problems = random.sample(problems, random.randint(3, 5))
                    for order, problem in enumerate(assignment_problems):
                        AssignmentProblem.objects.create(
                            assignment=assignment,
                            problem=problem,
                            order=order
                        )
                    
                    # Create some submissions for students
                    for student in class_obj.students.all():
                        for ap in AssignmentProblem.objects.filter(assignment=assignment)[:random.randint(1, 3)]:
                            if random.random() > 0.3:  # 70% chance
                                Submission.objects.get_or_create(
                                    user=student,
                                    problem=ap.problem,
                                    defaults={
                                        'answer_type': 'markdown',
                                        'content': 'Assignment solution',
                                        'score': random.randint(60, 100),
                                        'feedback': 'Good work!'
                                    }
                                )
        
        self.stdout.write('Created assignments with problems')
        
        # Create premium packages
        package_topics = [
            ('Luyện thi Đại học', 300000, 'Bộ đề luyện thi Toán THPT Quốc gia'),
            ('Olympic Toán', 500000, 'Bộ đề luyện thi Olympic Toán cấp quốc gia'),
            ('Toán nâng cao lớp 10', 200000, 'Tài liệu nâng cao dành cho học sinh lớp 10'),
        ]
        
        for teacher in teachers:
            for topic, price, description in package_topics:
                package = PremiumPackage.objects.create(
                    teacher=teacher,
                    title=topic,
                    description=description,
                    topic=topic.split()[0],
                    price=price,
                    teacher_info=f'Giáo viên {teacher.username} - 10 năm kinh nghiệm'
                )
                
                # Add some problems
                package_problems = random.sample(problems, min(8, len(problems)))
                for problem in package_problems:
                    package.problems.add(problem)
        
        self.stdout.write('Created premium packages')
        
        # Update contribution points
        for student in students:
            total_upvotes = ForumPost.objects.filter(user=student).aggregate(
                total=models.Sum('upvotes')
            )['total'] or 0
            student.contribution_points = total_upvotes
            student.save()
        
        self.stdout.write(self.style.SUCCESS('Successfully created demo data!'))
        self.stdout.write('Login credentials:')
        self.stdout.write('  Students: nguyen_minh_duc / password123 (and others)')
        self.stdout.write('  Teachers: gv_nguyen_van_a / password123 (and others)')
