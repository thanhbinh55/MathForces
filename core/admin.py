from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import (
    CustomUser, Problem, Contest, ContestProblem, Submission,
    Comment, Reply, ForumPost, ForumComment, Class, ClassStudent,
    Assignment, AssignmentProblem, PremiumPackage, PackageRegistration,
    RatingHistory
)

@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'email', 'user_type', 'rating', 'ranking']
    list_filter = ['user_type', 'ranking']
    fieldsets = UserAdmin.fieldsets + (
        ('Extra Info', {'fields': ('user_type', 'grade', 'school', 'rating', 'ranking', 'contribution_points')}),
    )

@admin.register(Problem)
class ProblemAdmin(admin.ModelAdmin):
    list_display = ['title', 'difficulty', 'topic', 'grade', 'solve_rate']
    list_filter = ['difficulty', 'grade', 'topic']
    search_fields = ['title', 'topic']

@admin.register(Contest)
class ContestAdmin(admin.ModelAdmin):
    list_display = ['name', 'grade', 'start_time', 'end_time', 'status']
    list_filter = ['grade', 'start_time']
    search_fields = ['name']

admin.site.register(ContestProblem)
admin.site.register(Submission)
admin.site.register(Comment)
admin.site.register(Reply)

@admin.register(ForumPost)
class ForumPostAdmin(admin.ModelAdmin):
    list_display = ['title', 'user', 'upvotes', 'created_at']
    list_filter = ['created_at']
    search_fields = ['title', 'content']

admin.site.register(ForumComment)

@admin.register(Class)
class ClassAdmin(admin.ModelAdmin):
    list_display = ['name', 'teacher', 'created_at']
    list_filter = ['created_at']
    search_fields = ['name']

admin.site.register(ClassStudent)
admin.site.register(Assignment)
admin.site.register(AssignmentProblem)

@admin.register(PremiumPackage)
class PremiumPackageAdmin(admin.ModelAdmin):
    list_display = ['title', 'teacher', 'price', 'topic']
    list_filter = ['teacher', 'topic']
    search_fields = ['title']

admin.site.register(PackageRegistration)
admin.site.register(RatingHistory)
