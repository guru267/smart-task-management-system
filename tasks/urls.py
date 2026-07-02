from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Auth views
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Password Reset views
    path('password-reset/', auth_views.PasswordResetView.as_view(
        template_name='tasks/auth/password_reset_form.html',
        email_template_name='tasks/auth/password_reset_email.html',
        subject_template_name='tasks/auth/password_reset_subject.txt',
        success_url='/password-reset/done/'
    ), name='password_reset'),
    path('password-reset/done/', auth_views.PasswordResetDoneView.as_view(
        template_name='tasks/auth/password_reset_done.html'
    ), name='password_reset_done'),
    path('password-reset-confirm/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(
        template_name='tasks/auth/password_reset_confirm.html',
        success_url='/password-reset-complete/'
    ), name='password_reset_confirm'),
    path('password-reset-complete/', auth_views.PasswordResetCompleteView.as_view(
        template_name='tasks/auth/password_reset_complete.html'
    ), name='password_reset_complete'),

    # Core views
    path('', views.dashboard_view, name='dashboard'),
    path('tasks/', views.task_list_view, name='task_list'),
    path('tasks/create/', views.task_create_view, name='task_create'),
    path('tasks/<int:pk>/', views.task_detail_view, name='task_detail'),
    path('tasks/<int:pk>/update/', views.task_update_view, name='task_update'),
    path('tasks/<int:pk>/delete/', views.task_delete_view, name='task_delete'),
    
    # Profile & Tags
    path('profile/', views.profile_view, name='profile'),
    path('tags/', views.tag_list_view, name='tag_list'),
    path('tags/<int:pk>/delete/', views.tag_delete_view, name='tag_delete'),
    
    # API Docs
    path('api-docs/', views.api_docs_view, name='api_docs'),
]
