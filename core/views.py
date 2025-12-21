from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q, Count, Avg
from django.utils import timezone
from .models import *
from .utils import random_grade, calculate_rating_change, generate_payment_qr
import random

# Authentication Views
def student_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user and user.user_type == 'student':
            login(request, user)
            return redirect('home')
        messages.error(request, 'Tên đăng nhập hoặc mật khẩu không đúng')
    return render(request, 'auth/student_login.html')

def teacher_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user and user.user_type == 'teacher':
            login(request, user)
            return redirect('teacher_dashboard')
        messages.error(request, 'Tên đăng nhập hoặc mật khẩu không đúng')
    return render(request, 'auth/teacher_login.html')

def student_register(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        grade = request.POST.get('grade')
        school = request.POST.get('school')
        
        if CustomUser.objects.filter(username=username).exists():
            messages.error(request, 'Tên đăng nhập đã tồn tại')
        else:
            user = CustomUser.objects.create_user(
                username=username,
                email=email,
                password=password,
                user_type='student',
                grade=grade,
                school=school
            )
            login(request, user)
            return redirect('home')
    return render(request, 'auth/student_register.html')

def teacher_register(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        school = request.POST.get('school')
        
        if CustomUser.objects.filter(username=username).exists():
            messages.error(request, 'Tên đăng nhập đã tồn tại')
        else:
            user = CustomUser.objects.create_user(
                username=username,
                email=email,
                password=password,
                user_type='teacher',
                school=school
            )
            login(request, user)
            return redirect('teacher_dashboard')
    return render(request, 'auth/teacher_register.html')

def user_logout(request):
    logout(request)
    return redirect('home')

# Homepage
def home(request):
    total_problems = Problem.objects.count()
    total_users = CustomUser.objects.filter(user_type='student').count()
    top_rated = CustomUser.objects.filter(user_type='student').order_by('-rating')[:10]
    
    context = {
        'total_problems': total_problems,
        'total_users': total_users,
        'top_rated': top_rated,
    }
    return render(request, 'home.html', context)

# Practice Views
def practice_list(request):
    problems = Problem.objects.all()
    
    # Filters
    grade_filter = request.GET.get('grade')
    difficulty_filter = request.GET.get('difficulty')
    topic_filter = request.GET.get('topic')
    search_query = request.GET.get('search')
    
    if grade_filter:
        problems = problems.filter(grade=grade_filter)
    if difficulty_filter:
        problems = problems.filter(difficulty=difficulty_filter)
    if topic_filter:
        problems = problems.filter(topic=topic_filter)
    if search_query:
        problems = problems.filter(Q(title__icontains=search_query) | Q(topic__icontains=search_query))
    
    # Get unique values for filters
    grades = Problem.objects.values_list('grade', flat=True).distinct()
    topics = Problem.objects.values_list('topic', flat=True).distinct()
    
    context = {
        'problems': problems,
        'grades': grades,
        'topics': topics,
        'current_grade': grade_filter,
        'current_difficulty': difficulty_filter,
        'current_topic': topic_filter,
        'search_query': search_query,
    }
    return render(request, 'practice/problem_list.html', context)

def problem_detail(request, problem_id):
    problem = get_object_or_404(Problem, id=problem_id)
    comments = problem.comments.all()
    
    # Check if user has submitted
    user_submission = None
    if request.user.is_authenticated:
        user_submission = Submission.objects.filter(user=request.user, problem=problem).first()
    
    context = {
        'problem': problem,
        'comments': comments,
        'user_submission': user_submission,
    }
    return render(request, 'practice/problem_detail.html', context)

@login_required
def submit_solution(request, problem_id):
    if request.method == 'POST':
        problem = get_object_or_404(Problem, id=problem_id)
        answer_type = request.POST.get('answer_type')
        contest_id = request.POST.get('contest_id')  # Get contest_id if contest submission
        
        submission = Submission(
            user=request.user,
            problem=problem,
            answer_type=answer_type
        )
        
        # If this is a contest submission, link it to the contest
        if contest_id:
            contest = get_object_or_404(Contest, id=contest_id)
            submission.contest = contest
        
        if answer_type == 'markdown':
            submission.content = request.POST.get('content')
        else:
            submission.image = request.FILES.get('image')
        
        # Grade submission
        if answer_type == 'markdown' and submission.content:
            # Check if AI grading is enabled
            from django.conf import settings
            
            if settings.AI_GRADING_ENABLED:
                # Select AI backend
                import logging
                logger = logging.getLogger(__name__)
                
                try:
                    # Get appropriate service based on backend setting
                    if settings.AI_BACKEND == 'openai':
                        from .openai_service import get_openai_service
                        ai_service = get_openai_service()
                    else:  # default to huggingface
                        from .huggingface_service import get_huggingface_service
                        ai_service = get_huggingface_service()
                    
                    # Stage 1: Extract solution steps
                    steps_json = ai_service.extract_solution_steps(submission.content)
                    
                    # Stage 2: Grade with rubric (if available)
                    if problem.rubric:
                        grading_result = ai_service.grade_with_rubric(
                            steps_json=steps_json,
                            rubric_json=problem.rubric,
                            problem_statement=problem.statement
                        )
                        
                        score = grading_result['total_score']
                        feedback = grading_result['overall_feedback']
                        
                        # Store detailed grading info
                        submission.grading_details = {
                            'steps': steps_json,
                            'grading': grading_result,
                            'backend': settings.AI_BACKEND,
                            'timestamp': timezone.now().isoformat()
                        }
                    else:
                        # No rubric available → fallback to random
                        score, feedback = random_grade()
                        submission.grading_details = {
                            'steps': steps_json,
                            'note': 'No rubric available - random grading applied',
                            'backend': settings.AI_BACKEND
                        }
                        logger.warning(f"Problem {problem.id} has no rubric - using fallback")
                        
                except Exception as e:
                    # Fallback to random grading if AI fails
                    import traceback
                    error_details = traceback.format_exc()
                    logger.error(f"AI Grading error ({settings.AI_BACKEND}): {e}")
                    logger.error(f"Traceback: {error_details}")
                    print(f"[ERROR] AI Grading failed: {e}")
                    print(error_details)
                    score, feedback = random_grade()
                    submission.grading_details = {'error': str(e), 'traceback': error_details[:500]}
            else:
                # AI grading disabled - use random grading
                score, feedback = random_grade()
                submission.grading_details = {'note': 'AI grading disabled in settings'}
        else:
            # Image submissions: use random grading
            score, feedback = random_grade()
            submission.grading_details = {'note': 'Image submission - manual grading pending'}
            
        submission.score = score
        submission.feedback = feedback
        submission.save()
        
        # Update problem stats
        problem.attempt_count += 1
        if score >= 80:
            problem.solve_count += 1
        problem.save()
        
        return JsonResponse({
            'success': True,
            'score': score,
            'feedback': feedback
        })
    
    return JsonResponse({'success': False})

@login_required
def add_comment(request, problem_id):
    if request.method == 'POST':
        problem = get_object_or_404(Problem, id=problem_id)
        content = request.POST.get('content')
        
        comment = Comment.objects.create(
            problem=problem,
            user=request.user,
            content=content
        )
        
        return JsonResponse({
            'success': True,
            'comment_id': comment.id,
            'username': request.user.username,
            'content': content,
            'upvotes': 0
        })
    
    return JsonResponse({'success': False})

@login_required
def upvote_comment(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id)
    
    if request.user in comment.upvoted_by.all():
        comment.upvoted_by.remove(request.user)
        comment.upvotes -= 1
    else:
        comment.upvoted_by.add(request.user)
        comment.upvotes += 1
    
    comment.save()
    
    return JsonResponse({
        'success': True,
        'upvotes': comment.upvotes
    })

@login_required
def reply_to_comment(request, comment_id):
    if request.method == 'POST':
        comment = get_object_or_404(Comment, id=comment_id)
        content = request.POST.get('content')
        
        reply = Reply.objects.create(
            comment=comment,
            user=request.user,
            content=content
        )
        
        return JsonResponse({
            'success': True,
            'username': request.user.username,
            'content': content
        })
    
    return JsonResponse({'success': False})

# Contest Views
def contest_list(request):
    upcoming = Contest.objects.filter(start_time__gt=timezone.now()).order_by('start_time')
    ongoing = Contest.objects.filter(start_time__lte=timezone.now(), end_time__gte=timezone.now()).order_by('end_time')
    past = Contest.objects.filter(end_time__lt=timezone.now()).order_by('-end_time')
    
    context = {
        'upcoming': upcoming,
        'ongoing': ongoing,
        'past': past,
    }
    return render(request, 'contest/contest_list.html', context)

def contest_detail(request, contest_id):
    contest = get_object_or_404(Contest, id=contest_id)
    contest_problems = ContestProblem.objects.filter(contest=contest)
    
    is_participant = False
    if request.user.is_authenticated:
        is_participant = request.user in contest.participants.all()
    
    context = {
        'contest': contest,
        'contest_problems': contest_problems,
        'is_participant': is_participant,
    }
    return render(request, 'contest/contest_detail.html', context)

@login_required
def join_contest(request, contest_id):
    contest = get_object_or_404(Contest, id=contest_id)
    contest.participants.add(request.user)
    messages.success(request, f'Bạn đã tham gia {contest.name}')
    return redirect('contest_detail', contest_id=contest_id)

def contest_leaderboard(request, contest_id):
    contest = get_object_or_404(Contest, id=contest_id)
    contest_problems = ContestProblem.objects.filter(contest=contest).order_by('order')
    
    # Get all participants with their scores
    leaderboard = []
    for participant in contest.participants.all():
        total_score = 0
        scores = []
        
        for cp in contest_problems:
            submission = Submission.objects.filter(
                user=participant,
                problem=cp.problem,
                contest=contest
            ).order_by('-score').first()
            
            score = submission.score if submission else 0
            scores.append(score)
            total_score += score
        
        leaderboard.append({
            'user': participant,
            'total_score': total_score,
            'scores': scores
        })
    
    # Sort by total score
    leaderboard.sort(key=lambda x: x['total_score'], reverse=True)
    
    # Add rank
    for i, entry in enumerate(leaderboard):
        entry['rank'] = i + 1
    
    context = {
        'contest': contest,
        'leaderboard': leaderboard,
        'contest_problems': contest_problems
    }
    return render(request, 'contest/leaderboard.html', context)

def contest_problem_detail(request, contest_id, problem_id):
    contest = get_object_or_404(Contest, id=contest_id)
    problem = get_object_or_404(Problem, id=problem_id)
    
    # Check access restrictions
    if contest.status == 'upcoming':
        messages.warning(request, 'Cuộc thi chưa bắt đầu. Bạn không thể xem đề bài.')
        return redirect('contest_detail', contest_id=contest_id)
    
    # Check if user is participant
    is_participant = False
    user_submission = None
    if request.user.is_authenticated:
        is_participant = request.user in contest.participants.all()
        if is_participant:
            user_submission = Submission.objects.filter(
                user=request.user,
                problem=problem,
                contest=contest
            ).first()
    
    show_solution = contest.status == 'past'
    show_discussion = contest.status == 'past'
    
    comments = problem.comments.all() if show_discussion else []
    
    context = {
        'contest': contest,
        'problem': problem,
        'show_solution': show_solution,
        'show_discussion': show_discussion,
        'comments': comments,
        'user_submission': user_submission,
        'is_participant': is_participant,
    }
    return render(request, 'contest/problem_detail.html', context)

# Forum Views
def forum_list(request):
    posts = ForumPost.objects.all()
    context = {'posts': posts}
    return render(request, 'forum/forum_list.html', context)

@login_required
def create_forum_post(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        content = request.POST.get('content')
        
        post = ForumPost.objects.create(
            user=request.user,
            title=title,
            content=content
        )
        
        messages.success(request, 'Bài viết đã được tạo thành công')
        return redirect('forum_detail', post_id=post.id)
    
    return render(request, 'forum/create_post.html')

def forum_detail(request, post_id):
    post = get_object_or_404(ForumPost, id=post_id)
    comments = post.comments.all()
    
    context = {
        'post': post,
        'comments': comments,
    }
    return render(request, 'forum/forum_detail.html', context)

@login_required
def upvote_post(request, post_id):
    post = get_object_or_404(ForumPost, id=post_id)
    
    if request.user in post.upvoted_by.all():
        post.upvoted_by.remove(request.user)
        post.upvotes -= 1
    else:
        post.upvoted_by.add(request.user)
        post.upvotes += 1
    
    post.save()
    
    # Update contribution points
    post.user.contribution_points = ForumPost.objects.filter(user=post.user).aggregate(
        total=Count('upvoted_by')
    )['total'] or 0
    post.user.save()
    
    return JsonResponse({
        'success': True,
        'upvotes': post.upvotes
    })

@login_required
def add_forum_comment(request, post_id):
    if request.method == 'POST':
        post = get_object_or_404(ForumPost, id=post_id)
        content = request.POST.get('content')
        
        comment = ForumComment.objects.create(
            post=post,
            user=request.user,
            content=content
        )
        
        return JsonResponse({
            'success': True,
            'username': request.user.username,
            'content': content
        })
    
    return JsonResponse({'success': False})

# Profile Views
def user_profile(request, user_id):
    user = get_object_or_404(CustomUser, id=user_id)
    rating_history = RatingHistory.objects.filter(user=user)
    
    # Contest participation
    contests_participated = Contest.objects.filter(participants=user, end_time__lt=timezone.now()).count()
    
    # Problems solved (score >= 80)
    problems_solved = Submission.objects.filter(
        user=user,
        score__gte=80
    ).values('problem').distinct().count()
    
    context = {
        'profile_user': user,
        'rating_history': rating_history,
        'contests_participated': contests_participated,
        'problems_solved': problems_solved,
    }
    return render(request, 'profile/profile.html', context)

def rating_history_data(request, user_id):
    user = get_object_or_404(CustomUser, id=user_id)
    history = RatingHistory.objects.filter(user=user).order_by('created_at')
    
    data = {
        'labels': [h.contest.name for h in history],
        'ratings': [h.rating_after for h in history],
    }
    
    return JsonResponse(data)

# Premium Package Views
def package_list(request):
    packages = PremiumPackage.objects.all()
    context = {'packages': packages}
    return render(request, 'packages/package_list.html', context)

def package_detail(request, package_id):
    package = get_object_or_404(PremiumPackage, id=package_id)
    
    is_registered = False
    if request.user.is_authenticated:
        is_registered = PackageRegistration.objects.filter(
            package=package,
            student=request.user
        ).exists()
    
    context = {
        'package': package,
        'is_registered': is_registered,
    }
    return render(request, 'packages/package_detail.html', context)

@login_required
def register_package(request, package_id):
    package = get_object_or_404(PremiumPackage, id=package_id)
    
    registration, created = PackageRegistration.objects.get_or_create(
        package=package,
        student=request.user
    )
    
    if created:
        # Generate QR code for payment
        qr_code_url = generate_payment_qr(package, request.user)
        registration.payment_info = f'QR Code: {qr_code_url}'
        registration.save()
        messages.success(request, 'Đăng ký thành công! Vui lòng thanh toán theo mã QR.')
    else:
        messages.info(request, 'Bạn đã đăng ký gói này rồi.')
    
    return redirect('package_detail', package_id=package_id)

# Teacher Views
@login_required
def teacher_dashboard(request):
    if request.user.user_type != 'teacher':
        messages.error(request, 'Bạn không có quyền truy cập')
        return redirect('home')
    
    classes = Class.objects.filter(teacher=request.user)
    packages = PremiumPackage.objects.filter(teacher=request.user)
    
    context = {
        'classes': classes,
        'packages': packages,
    }
    return render(request, 'teacher/dashboard.html', context)

@login_required
def teacher_classes(request):
    if request.user.user_type != 'teacher':
        return redirect('home')
    
    classes = Class.objects.filter(teacher=request.user)
    context = {'classes': classes}
    return render(request, 'teacher/class_list.html', context)

@login_required
def create_class(request):
    if request.user.user_type != 'teacher':
        return redirect('home')
    
    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get('description')
        
        class_obj = Class.objects.create(
            teacher=request.user,
            name=name,
            description=description
        )
        
        messages.success(request, 'Lớp học đã được tạo thành công')
        return redirect('class_detail', class_id=class_obj.id)
    
    return render(request, 'teacher/create_class.html')

@login_required
def class_detail(request, class_id):
    class_obj = get_object_or_404(Class, id=class_id, teacher=request.user)
    students = class_obj.students.all()
    assignments = class_obj.assignments.all()
    
    context = {
        'class_obj': class_obj,
        'students': students,
        'assignments': assignments,
    }
    return render(request, 'teacher/class_detail.html', context)

@login_required
def add_student_to_class(request, class_id):
    if request.method == 'POST':
        class_obj = get_object_or_404(Class, id=class_id, teacher=request.user)
        student_id = request.POST.get('student_id')
        
        try:
            student = CustomUser.objects.get(id=student_id, user_type='student')
            ClassStudent.objects.get_or_create(class_obj=class_obj, student=student)
            messages.success(request, f'Đã thêm {student.username} vào lớp')
        except CustomUser.DoesNotExist:
            messages.error(request, 'Không tìm thấy học sinh')
        
        return redirect('class_detail', class_id=class_id)
    
    return redirect('class_detail', class_id=class_id)

@login_required
def create_assignment(request):
    if request.user.user_type != 'teacher':
        return redirect('home')
    
    if request.method == 'POST':
        class_id = request.POST.get('class_id')
        title = request.POST.get('title')
        description = request.POST.get('description')
        deadline = request.POST.get('deadline')
        problem_ids = request.POST.getlist('problem_ids')
        
        class_obj = get_object_or_404(Class, id=class_id, teacher=request.user)
        
        assignment = Assignment.objects.create(
            class_obj=class_obj,
            title=title,
            description=description,
            deadline=deadline
        )
        
        # Add selected problems to assignment
        for order, problem_id in enumerate(problem_ids):
            problem = get_object_or_404(Problem, id=problem_id)
            AssignmentProblem.objects.create(
                assignment=assignment,
                problem=problem,
                order=order
            )
        
        # Handle file upload (placeholder for AI analysis)
        if 'file' in request.FILES:
            # TODO: Process with AI model
            pass
        
        messages.success(request, 'Nhiệm vụ đã được tạo thành công')
        return redirect('class_detail', class_id=class_id)
    
    classes = Class.objects.filter(teacher=request.user)
    problems = Problem.objects.all()
    grades = Problem.objects.values_list('grade', flat=True).distinct()
    topics = Problem.objects.values_list('topic', flat=True).distinct()
    
    context = {
        'classes': classes,
        'problems': problems,
        'grades': grades,
        'topics': topics,
    }
    return render(request, 'teacher/create_assignment.html', context)

@login_required
def assignment_stats(request, assignment_id):
    assignment = get_object_or_404(Assignment, id=assignment_id)
    
    if assignment.class_obj.teacher != request.user:
        return redirect('home')
    
    # Calculate statistics for each problem
    stats = []
    for ap in AssignmentProblem.objects.filter(assignment=assignment):
        submissions = Submission.objects.filter(problem=ap.problem)
        
        if submissions.exists():
            avg_score = submissions.aggregate(Avg('score'))['score__avg']
            scores = list(submissions.values_list('score', flat=True))
            scores.sort()
            median_score = scores[len(scores) // 2] if scores else 0
            accuracy = (submissions.filter(score__gte=80).count() / submissions.count()) * 100
        else:
            avg_score = median_score = accuracy = 0
        
        stats.append({
            'problem': ap.problem,
            'avg_score': avg_score,
            'median_score': median_score,
            'accuracy': accuracy,
        })
    
    context = {
        'assignment': assignment,
        'stats': stats,
    }
    return render(request, 'teacher/assignment_stats.html', context)

@login_required
def create_package(request):
    if request.user.user_type != 'teacher':
        return redirect('home')
    
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        topic = request.POST.get('topic')
        price = request.POST.get('price')
        teacher_info = request.POST.get('teacher_info')
        
        package = PremiumPackage.objects.create(
            teacher=request.user,
            title=title,
            description=description,
            topic=topic,
            price=price,
            teacher_info=teacher_info
        )
        
        messages.success(request, 'Gói luyện thi đã được tạo thành công')
        return redirect('teacher_dashboard')
    
    return render(request, 'teacher/create_package.html')

@login_required
def teacher_revenue(request):
    if request.user.user_type != 'teacher':
        return redirect('home')
    
    packages = PremiumPackage.objects.filter(teacher=request.user)
    
    total_revenue = 0
    package_stats = []
    
    for package in packages:
        registrations = PackageRegistration.objects.filter(
            package=package,
            status='confirmed'
        )
        revenue = registrations.count() * package.price
        total_revenue += revenue
        
        package_stats.append({
            'package': package,
            'registrations': registrations.count(),
            'revenue': revenue,
        })
    
    context = {
        'total_revenue': total_revenue,
        'package_stats': package_stats,
    }
    return render(request, 'teacher/revenue.html', context)

# Student Assignment Views
@login_required
def student_assignments(request):
    if request.user.user_type != 'student':
        messages.error(request, 'Chỉ học sinh mới có thể xem nhiệm vụ')
        return redirect('home')
    
    # Get all classes the student is enrolled in
    student_classes = Class.objects.filter(students=request.user)
    
    # Get all assignments from those classes
    assignments = Assignment.objects.filter(class_obj__in=student_classes).order_by('-deadline')
    
    # Calculate progress for each assignment
    assignment_data = []
    for assignment in assignments:
        assignment_problems = AssignmentProblem.objects.filter(assignment=assignment)
        total_problems = assignment_problems.count()
        
        # Count how many problems the student has completed (score >= 80)
        completed = 0
        for ap in assignment_problems:
            submission = Submission.objects.filter(
                user=request.user,
                problem=ap.problem,
                score__gte=80
            ).first()
            if submission:
                completed += 1
        
        # Determine status
        now = timezone.now()
        if completed == total_problems and total_problems > 0:
            status = 'completed'
        elif now > assignment.deadline:
            status = 'overdue'
        elif completed > 0:
            status = 'in_progress'
        else:
            status = 'pending'
        
        assignment_data.append({
            'assignment': assignment,
            'total_problems': total_problems,
            'completed': completed,
            'status': status,
        })
    
    context = {
        'assignment_data': assignment_data,
    }
    return render(request, 'student/assignment_list.html', context)

@login_required
def assignment_detail_student(request, assignment_id):
    assignment = get_object_or_404(Assignment, id=assignment_id)
    
    # Check if student is enrolled in the class
    if request.user not in assignment.class_obj.students.all():
        messages.error(request, 'Bạn không có quyền truy cập nhiệm vụ này')
        return redirect('student_assignments')
    
    assignment_problems = AssignmentProblem.objects.filter(assignment=assignment).order_by('order')
    
    # Get submission status for each problem
    problem_data = []
    for ap in assignment_problems:
        submission = Submission.objects.filter(
            user=request.user,
            problem=ap.problem
        ).order_by('-score').first()
        
        problem_data.append({
            'problem': ap.problem,
            'submission': submission,
            'order': ap.order,
        })
    
    context = {
        'assignment': assignment,
        'problem_data': problem_data,
    }
    return render(request, 'student/assignment_detail.html', context)

@login_required
def submit_assignment_solution(request, assignment_id, problem_id):
    if request.method == 'POST':
        assignment = get_object_or_404(Assignment, id=assignment_id)
        problem = get_object_or_404(Problem, id=problem_id)
        
        # Check if student is enrolled
        if request.user not in assignment.class_obj.students.all():
            return JsonResponse({'success': False, 'error': 'Không có quyền truy cập'})
        
        answer_type = request.POST.get('answer_type')
        
        submission = Submission(
            user=request.user,
            problem=problem,
            answer_type=answer_type
        )
        
        if answer_type == 'markdown':
            submission.content = request.POST.get('content')
        else:
            submission.image = request.FILES.get('image')
        
        # Grade submission
        if answer_type == 'markdown' and submission.content:
            # Use HuggingFace AI 2-Stage Grading
            from .huggingface_service import get_huggingface_service
            import logging
            logger = logging.getLogger(__name__)
            
            try:
                hf_service = get_huggingface_service()
                
                # Stage 1: Extract solution steps
                steps_json = hf_service.extract_solution_steps(submission.content)
                
                # Stage 2: Grade with rubric (if available)
                if problem.rubric:
                    grading_result = hf_service.grade_with_rubric(
                        steps_json=steps_json,
                        rubric_json=problem.rubric,
                        problem_statement=problem.statement
                    )
                    
                    score = grading_result['total_score']
                    feedback = grading_result['overall_feedback']
                    
                    # Store detailed grading info
                    submission.grading_details = {
                        'steps': steps_json,
                        'grading': grading_result,
                        'timestamp': timezone.now().isoformat()
                    }
                else:
                    # No rubric available → fallback to random
                    score, feedback = random_grade()
                    submission.grading_details = {
                        'steps': steps_json,
                        'note': 'No rubric available - random grading applied'
                    }
                    logger.warning(f"Problem {problem.id} has no rubric - using fallback")
                    
            except Exception as e:
                # Fallback to random grading if AI fails
                logger.error(f"HuggingFace grading error: {e}")
                score, feedback = random_grade()
                submission.grading_details = {'error': str(e)}
        else:
            # Image submissions: use random grading
            score, feedback = random_grade()
            submission.grading_details = {'note': 'Image submission - manual grading pending'}
            
        submission.score = score
        submission.feedback = feedback
        submission.save()
        
        # Update problem stats
        problem.attempt_count += 1
        if score >= 80:
            problem.solve_count += 1
        problem.save()
        
        return JsonResponse({
            'success': True,
            'score': score,
            'feedback': feedback
        })
    
    return JsonResponse({'success': False})


@login_required
def assignment_detail_teacher(request, assignment_id):
    assignment = get_object_or_404(Assignment, id=assignment_id)
    
    if assignment.class_obj.teacher != request.user:
        messages.error(request, 'Bạn không có quyền truy cập')
        return redirect('teacher_dashboard')
    
    assignment_problems = AssignmentProblem.objects.filter(assignment=assignment).order_by('order')
    total_students = assignment.class_obj.students.count()
    
    problem_stats = []
    for ap in assignment_problems:
        completed_count = Submission.objects.filter(
            problem=ap.problem,
            user__in=assignment.class_obj.students.all(),
            score__gte=80
        ).values('user').distinct().count()
        
        problem_stats.append({
            'problem': ap.problem,
            'order': ap.order,
            'completed': completed_count,
            'total': total_students
        })
    
    context = {
        'assignment': assignment,
        'problem_stats': problem_stats,
    }
    return render(request, 'teacher/assignment_detail_teacher.html', context)

@login_required
def edit_assignment(request, assignment_id):
    assignment = get_object_or_404(Assignment, id=assignment_id)
    
    if assignment.class_obj.teacher != request.user:
        messages.error(request, 'Bạn không có quyền truy cập')
        return redirect('teacher_dashboard')
    
    if request.method == 'POST':
        assignment.title = request.POST.get('title')
        assignment.description = request.POST.get('description')
        assignment.deadline = request.POST.get('deadline')
        assignment.save()
        
        problem_ids = request.POST.getlist('problem_ids')
        AssignmentProblem.objects.filter(assignment=assignment).delete()
        
        for order, problem_id in enumerate(problem_ids):
            problem = get_object_or_404(Problem, id=problem_id)
            AssignmentProblem.objects.create(
                assignment=assignment,
                problem=problem,
                order=order
            )
        
        
        messages.success(request, 'Nhiệm vụ đã được cập nhật')
        return redirect('assignment_detail_teacher', assignment_id=assignment_id)
    
    current_problems = assignment.problems.all()
    all_problems = Problem.objects.all()
    grades = Problem.objects.values_list('grade', flat=True).distinct()
    topics = Problem.objects.values_list('topic', flat=True).distinct()
    
    context = {
        'assignment': assignment,
        'current_problems': current_problems,
        'all_problems': all_problems,
        'grades': grades,
        'topics': topics,
    }
    return render(request, 'teacher/edit_assignment.html', context)

@login_required
def delete_assignment(request, assignment_id):
    assignment = get_object_or_404(Assignment, id=assignment_id)
    
    if assignment.class_obj.teacher != request.user:
        messages.error(request, 'Bạn không có quyền truy cập')
        return redirect('teacher_dashboard')
    
    if request.method == 'POST':
        class_id = assignment.class_obj.id
        assignment.delete()
        messages.success(request, 'Nhiệm vụ đã được xóa')
        return redirect('class_detail', class_id=class_id)
    
    return redirect('assignment_detail_teacher', assignment_id=assignment_id)

@login_required
def assignment_leaderboard(request, assignment_id):
    assignment = get_object_or_404(Assignment, id=assignment_id)
    
    # Check access - teacher or enrolled student
    is_teacher = assignment.class_obj.teacher == request.user
    is_student = request.user in assignment.class_obj.students.all()
    
    if not (is_teacher or is_student):
        messages.error(request, 'Bạn không có quyền truy cập')
        return redirect('home')
    
    assignment_problems = AssignmentProblem.objects.filter(assignment=assignment).order_by('order')
    
    # Calculate leaderboard
    leaderboard = []
    for student in assignment.class_obj.students.all():
        total_score = 0
        scores = []
        
        for ap in assignment_problems:
            submission = Submission.objects.filter(
                user=student,
                problem=ap.problem
            ).order_by('-score').first()
            
            score = submission.score if submission else 0
            scores.append(score)
            total_score += score
        
        leaderboard.append({
            'user': student,
            'total_score': total_score,
            'scores': scores
        })
    
    # Sort by total score
    leaderboard.sort(key=lambda x: x['total_score'], reverse=True)
    
    # Add rank
    for i, entry in enumerate(leaderboard):
        entry['rank'] = i + 1
    
    context = {
        'assignment': assignment,
        'leaderboard': leaderboard,
        'assignment_problems': assignment_problems,
        'is_teacher': is_teacher,
    }
    return render(request, 'teacher/assignment_leaderboard.html', context)
@login_required
def class_analytics(request, class_id):
    """Analytics dashboard for a specific class"""
    if request.user.user_type != 'teacher':
        messages.error(request, 'Bạn không có quyền truy cập')
        return redirect('home')
    
    class_obj = get_object_or_404(Class, id=class_id, teacher=request.user)
    
    from core.analytics_service import get_analytics_service
    analytics = get_analytics_service()
    
    # Get analytics data
    stats = analytics.get_class_stats(class_obj)
    struggling = analytics.detect_struggling_students(class_obj)
    score_dist = analytics.get_score_distribution(class_obj)
    common_errors = analytics.get_common_errors(class_obj)
    
    context = {
        'class': class_obj,
        'stats': stats,
        'struggling_students': struggling,
        'score_distribution': score_dist,
        'common_errors': common_errors,
    }
    
    return render(request, 'teacher/class_analytics.html', context)


@login_required
def generate_student_insights(request, student_id):
    """AJAX endpoint to generate AI insights for a student"""
    if request.user.user_type != 'teacher':
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    student = get_object_or_404(User, id=student_id)
    submissions = Submission.objects.filter(user=student)
    
    from core.insight_generator import get_insight_generator
    generator = get_insight_generator()
    
    insights = generator.generate_student_insights(student, submissions)
    
    return JsonResponse({
        'success': True,
        'insights': insights,
        'student': student.username
    })
