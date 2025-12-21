from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Authentication
    path('login/student/', views.student_login, name='student_login'),
    path('login/teacher/', views.teacher_login, name='teacher_login'),
    path('register/student/', views.student_register, name='student_register'),
    path('register/teacher/', views.teacher_register, name='teacher_register'),
    path('logout/', views.user_logout, name='logout'),
    
    # Homepage
    path('', views.home, name='home'),
    
    # Practice
    path('practice/', views.practice_list, name='practice_list'),
    path('practice/<int:problem_id>/', views.problem_detail, name='problem_detail'),
    path('practice/<int:problem_id>/submit/', views.submit_solution, name='submit_solution'),
    path('practice/<int:problem_id>/comment/', views.add_comment, name='add_comment'),
    path('comment/<int:comment_id>/upvote/', views.upvote_comment, name='upvote_comment'),
    path('comment/<int:comment_id>/reply/', views.reply_to_comment, name='reply_to_comment'),
    
    # Contests
    path('contests/', views.contest_list, name='contest_list'),
    path('contests/<int:contest_id>/', views.contest_detail, name='contest_detail'),
    path('contests/<int:contest_id>/join/', views.join_contest, name='join_contest'),
    path('contests/<int:contest_id>/leaderboard/', views.contest_leaderboard, name='contest_leaderboard'),
    path('contests/<int:contest_id>/problem/<int:problem_id>/', views.contest_problem_detail, name='contest_problem_detail'),
    
    # Forum
    path('forum/', views.forum_list, name='forum_list'),
    path('forum/create/', views.create_forum_post, name='create_forum_post'),
    path('forum/<int:post_id>/', views.forum_detail, name='forum_detail'),
    path('forum/<int:post_id>/upvote/', views.upvote_post, name='upvote_post'),
    path('forum/<int:post_id>/comment/', views.add_forum_comment, name='add_forum_comment'),
    
    # Profile
    path('profile/<int:user_id>/', views.user_profile, name='user_profile'),
    path('profile/<int:user_id>/rating-history/', views.rating_history_data, name='rating_history_data'),
    
    # Premium Packages
    path('packages/', views.package_list, name='package_list'),
    path('packages/<int:package_id>/', views.package_detail, name='package_detail'),
    path('packages/<int:package_id>/register/', views.register_package, name='register_package'),
    
    # Student Assignments
    path('assignments/', views.student_assignments, name='student_assignments'),
    path('assignments/<int:assignment_id>/', views.assignment_detail_student, name='assignment_detail_student'),
    path('assignments/<int:assignment_id>/problems/<int:problem_id>/submit/', views.submit_assignment_solution, name='submit_assignment_solution'),
    
    # Teacher Dashboard
    path('teacher/', views.teacher_dashboard, name='teacher_dashboard'),
    path('teacher/classes/', views.teacher_classes, name='teacher_classes'),
    path('teacher/classes/create/', views.create_class, name='create_class'),
    path('teacher/classes/<int:class_id>/', views.class_detail, name='class_detail'),
    path('teacher/classes/<int:class_id>/add-student/', views.add_student_to_class, name='add_student_to_class'),
    path('teacher/assignments/create/', views.create_assignment, name='create_assignment'),
    path('teacher/assignments/<int:assignment_id>/', views.assignment_detail_teacher, name='assignment_detail_teacher'),
    path('teacher/assignments/<int:assignment_id>/edit/', views.edit_assignment, name='edit_assignment'),
    path('teacher/assignments/<int:assignment_id>/delete/', views.delete_assignment, name='delete_assignment'),
    path('teacher/assignments/<int:assignment_id>/stats/', views.assignment_stats, name='assignment_stats'),
    path('teacher/assignments/<int:assignment_id>/leaderboard/', views.assignment_leaderboard, name='assignment_leaderboard'),
    path('teacher/packages/create/', views.create_package, name='create_package'),
    path('teacher/revenue/', views.teacher_revenue, name='teacher_revenue'),
    
    # Teacher Analytics
    path('teacher/classes/<int:class_id>/analytics/', views.class_analytics, name='class_analytics'),
    path('teacher/students/<int:student_id>/insights/', views.generate_student_insights, name='generate_student_insights'),
]
