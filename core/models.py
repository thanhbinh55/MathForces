from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone

class CustomUser(AbstractUser):
    USER_TYPE_CHOICES = (
        ('student', 'Student'),
        ('teacher', 'Teacher'),
    )
    
    RANKING_CHOICES = (
        ('bronze', 'Đồng'),
        ('silver', 'Bạc'),
        ('gold', 'Vàng'),
        ('platinum', 'Bạch Kim'),
        ('diamond', 'Kim Cương'),
        ('master', 'Cao Thủ'),
        ('challenger', 'Thách Đấu'),
    )
    
    user_type = models.CharField(max_length=10, choices=USER_TYPE_CHOICES, default='student')
    grade = models.CharField(max_length=50, blank=True, null=True)
    school = models.CharField(max_length=200, blank=True, null=True)
    rating = models.IntegerField(default=1000)
    ranking = models.CharField(max_length=20, choices=RANKING_CHOICES, default='bronze')
    contribution_points = models.IntegerField(default=0)
    
    def update_ranking(self):
        if self.rating < 1200:
            self.ranking = 'bronze'
        elif self.rating < 1400:
            self.ranking = 'silver'
        elif self.rating < 1600:
            self.ranking = 'gold'
        elif self.rating < 1800:
            self.ranking = 'platinum'
        elif self.rating < 2000:
            self.ranking = 'diamond'
        elif self.rating < 2200:
            self.ranking = 'master'
        else:
            self.ranking = 'challenger'
        self.save()
    
    def __str__(self):
        return self.username


class Problem(models.Model):
    DIFFICULTY_CHOICES = (
        ('easy', 'Dễ'),
        ('medium', 'Trung bình'),
        ('hard', 'Khó'),
    )
    
    title = models.CharField(max_length=200)
    statement = models.TextField()
    solution = models.TextField(blank=True, null=True)
    difficulty = models.CharField(max_length=10, choices=DIFFICULTY_CHOICES)
    topic = models.CharField(max_length=100)
    grade = models.CharField(max_length=50)
    solve_count = models.IntegerField(default=0)
    attempt_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    
    # AI Grading: Rubric for automatic grading
    rubric = models.JSONField(
        null=True, 
        blank=True,
        help_text="Biểu điểm cho bài toán (JSON format)"
    )
    
    # Detailed solution steps (for reference and AI grading)
    solution_steps = models.JSONField(
        null=True,
        blank=True,
        help_text="Lời giải mẫu chi tiết từng bước (JSON format)"
    )
    
    @property
    def solve_rate(self):
        if self.attempt_count == 0:
            return 0
        return round((self.solve_count / self.attempt_count) * 100, 1)
    
    def __str__(self):
        return self.title


class Contest(models.Model):
    STATUS_CHOICES = (
        ('upcoming', 'Sắp diễn ra'),
        ('ongoing', 'Đang diễn ra'),
        ('past', 'Đã kết thúc'),
    )
    
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    grade = models.CharField(max_length=50)
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    problems = models.ManyToManyField(Problem, through='ContestProblem')
    participants = models.ManyToManyField(CustomUser, related_name='contests', blank=True)
    
    @property
    def status(self):
        now = timezone.now()
        if now < self.start_time:
            return 'upcoming'
        elif now <= self.end_time:
            return 'ongoing'
        else:
            return 'past'
    
    def __str__(self):
        return self.name


class ContestProblem(models.Model):
    contest = models.ForeignKey(Contest, on_delete=models.CASCADE)
    problem = models.ForeignKey(Problem, on_delete=models.CASCADE)
    order = models.IntegerField(default=0)
    points = models.IntegerField(default=100)
    
    class Meta:
        ordering = ['order']
        unique_together = ['contest', 'problem']


class Submission(models.Model):
    ANSWER_TYPE_CHOICES = (
        ('image', 'Hình ảnh'),
        ('markdown', 'Markdown'),
    )
    
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    problem = models.ForeignKey(Problem, on_delete=models.CASCADE)
    contest = models.ForeignKey(Contest, on_delete=models.CASCADE, null=True, blank=True)
    answer_type = models.CharField(max_length=10, choices=ANSWER_TYPE_CHOICES)
    content = models.TextField(blank=True)
    image = models.ImageField(upload_to='submissions/', null=True, blank=True)
    score = models.FloatField(null=True, blank=True)
    feedback = models.TextField(blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)
    
    # AI Grading: Detailed grading results
    grading_details = models.JSONField(
        null=True,
        blank=True,
        help_text="Chi tiết chấm điểm AI (step extraction + grading)"
    )
    
    def __str__(self):
        return f"{self.user.username} - {self.problem.title}"


class Comment(models.Model):
    problem = models.ForeignKey(Problem, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    content = models.TextField()
    upvotes = models.IntegerField(default=0)
    upvoted_by = models.ManyToManyField(CustomUser, related_name='upvoted_comments', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-upvotes', '-created_at']
    
    def __str__(self):
        return f"{self.user.username} on {self.problem.title}"


class Reply(models.Model):
    comment = models.ForeignKey(Comment, on_delete=models.CASCADE, related_name='replies')
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['created_at']
    
    def __str__(self):
        return f"{self.user.username} replied to comment"


class ForumPost(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    content = models.TextField()
    upvotes = models.IntegerField(default=0)
    upvoted_by = models.ManyToManyField(CustomUser, related_name='upvoted_posts', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return self.title


class ForumComment(models.Model):
    post = models.ForeignKey(ForumPost, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['created_at']
    
    def __str__(self):
        return f"{self.user.username} on {self.post.title}"


class Class(models.Model):
    teacher = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='teacher_classes')
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    students = models.ManyToManyField(CustomUser, through='ClassStudent', related_name='student_classes')
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name


class ClassStudent(models.Model):
    class_obj = models.ForeignKey(Class, on_delete=models.CASCADE)
    student = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    joined_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['class_obj', 'student']


class Assignment(models.Model):
    class_obj = models.ForeignKey(Class, on_delete=models.CASCADE, related_name='assignments')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    problems = models.ManyToManyField(Problem, through='AssignmentProblem')
    deadline = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.title


class AssignmentProblem(models.Model):
    assignment = models.ForeignKey(Assignment, on_delete=models.CASCADE)
    problem = models.ForeignKey(Problem, on_delete=models.CASCADE)
    order = models.IntegerField(default=0)
    
    class Meta:
        ordering = ['order']
        unique_together = ['assignment', 'problem']


class PremiumPackage(models.Model):
    teacher = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='packages')
    title = models.CharField(max_length=200)
    description = models.TextField()
    topic = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=0)
    teacher_info = models.TextField(blank=True)
    problems = models.ManyToManyField(Problem, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.title


class PackageRegistration(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Chờ xác nhận'),
        ('confirmed', 'Đã xác nhận'),
        ('cancelled', 'Đã hủy'),
    )
    
    package = models.ForeignKey(PremiumPackage, on_delete=models.CASCADE)
    student = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    registered_at = models.DateTimeField(auto_now_add=True)
    payment_info = models.TextField(blank=True)
    
    class Meta:
        unique_together = ['package', 'student']
    
    def __str__(self):
        return f"{self.student.username} - {self.package.title}"


class RatingHistory(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='rating_history')
    contest = models.ForeignKey(Contest, on_delete=models.CASCADE)
    rating_before = models.IntegerField()
    rating_after = models.IntegerField()
    rating_change = models.IntegerField()
    rank = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['created_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.contest.name}"
