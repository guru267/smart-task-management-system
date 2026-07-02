from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login as auth_login, logout as auth_logout, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Case, When, Value, IntegerField, Count
from django.core.paginator import Paginator
from django.http import Http404
from datetime import date
from .models import Task, Tag, Profile
from .forms import RegisterForm, UserUpdateForm, ProfileUpdateForm, TaskForm, TagForm
from rest_framework.authtoken.models import Token

# ==========================================
# AUTHENTICATION VIEWS
# ==========================================

def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
        
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            auth_login(request, user)
            messages.success(request, f"Welcome to Smart Task Manager, {user.username}! Your account has been created.")
            return redirect('dashboard')
        else:
            messages.error(request, "Registration failed. Please correct the errors below.")
    else:
        form = RegisterForm()
    return render(request, 'tasks/auth/register.html', {'form': form})

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                auth_login(request, user)
                messages.success(request, f"Welcome back, {username}!")
                next_url = request.GET.get('next', 'dashboard')
                return redirect(next_url)
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    return render(request, 'tasks/auth/login.html', {'form': form})

def logout_view(request):
    auth_logout(request)
    messages.info(request, "You have been logged out successfully.")
    return redirect('login')

@login_required
def profile_view(request):
    # Ensure profile exists (signal fallback)
    profile, created = Profile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        u_form = UserUpdateForm(request.POST, instance=request.user)
        p_form = ProfileUpdateForm(request.POST, instance=profile)
        if u_form.is_valid() and p_form.is_valid():
            u_form.save()
            p_form.save()
            messages.success(request, "Your profile has been updated successfully!")
            return redirect('profile')
        else:
            messages.error(request, "Profile update failed. Please check the forms.")
    else:
        u_form = UserUpdateForm(instance=request.user)
        p_form = ProfileUpdateForm(instance=profile)

    # Get or create API token for the user
    token, _ = Token.objects.get_or_create(user=request.user)

    context = {
        'u_form': u_form,
        'p_form': p_form,
        'api_token': token.key,
    }
    return render(request, 'tasks/profile.html', context)

def api_docs_view(request):
    return render(request, 'tasks/api_docs.html')


# ==========================================
# DASHBOARD VIEW
# ==========================================

@login_required
def dashboard_view(request):
    user_tasks = Task.objects.filter(user=request.user)
    
    # Task Counts
    total_tasks = user_tasks.count()
    completed_tasks = user_tasks.filter(status='COMPLETED').count()
    pending_tasks = user_tasks.filter(status='PENDING').count()
    in_progress_tasks = user_tasks.filter(status='IN_PROGRESS').count()
    
    # Priority Distribution
    high_priority = user_tasks.filter(priority='HIGH').count()
    medium_priority = user_tasks.filter(priority='MEDIUM').count()
    low_priority = user_tasks.filter(priority='LOW').count()

    # Time-based analytics
    today = date.today()
    due_today = user_tasks.exclude(status='COMPLETED').filter(due_date=today).count()
    overdue = user_tasks.exclude(status='COMPLETED').filter(due_date__lt=today).count()

    # Recent Tasks
    recent_tasks = user_tasks.order_by('-created_at')[:5]

    # Calculate completion percentage for UI progress bar
    completion_rate = 0
    if total_tasks > 0:
        completion_rate = int((completed_tasks / total_tasks) * 100)

    context = {
        'total_tasks': total_tasks,
        'completed_tasks': completed_tasks,
        'pending_tasks': pending_tasks,
        'in_progress_tasks': in_progress_tasks,
        'high_priority': high_priority,
        'medium_priority': medium_priority,
        'low_priority': low_priority,
        'due_today': due_today,
        'overdue': overdue,
        'recent_tasks': recent_tasks,
        'completion_rate': completion_rate,
    }
    return render(request, 'tasks/dashboard.html', context)


# ==========================================
# TASK CRUD VIEWS
# ==========================================

@login_required
def task_list_view(request):
    queryset = Task.objects.filter(user=request.user)

    # Search
    search_query = request.GET.get('q', '')
    if search_query:
        queryset = queryset.filter(
            Q(title__icontains=search_query) | 
            Q(description__icontains=search_query)
        )

    # Filters
    status_filter = request.GET.get('status', '')
    if status_filter:
        queryset = queryset.filter(status=status_filter)

    priority_filter = request.GET.get('priority', '')
    if priority_filter:
        queryset = queryset.filter(priority=priority_filter)

    tag_filter = request.GET.get('tag', '')
    if tag_filter:
        queryset = queryset.filter(tags__id=tag_filter)

    # Sorting
    sort_by = request.GET.get('sort', 'due_date')
    if sort_by == 'priority_high':
        priority_order = Case(
            When(priority='HIGH', then=Value(1)),
            When(priority='MEDIUM', then=Value(2)),
            When(priority='LOW', then=Value(3)),
            output_field=IntegerField()
        )
        queryset = queryset.annotate(priority_val=priority_order).order_by('priority_val', 'due_date')
    elif sort_by == 'priority_low':
        priority_order = Case(
            When(priority='LOW', then=Value(1)),
            When(priority='MEDIUM', then=Value(2)),
            When(priority='HIGH', then=Value(3)),
            output_field=IntegerField()
        )
        queryset = queryset.annotate(priority_val=priority_order).order_by('priority_val', 'due_date')
    elif sort_by == 'due_date_asc':
        queryset = queryset.order_by('due_date')
    elif sort_by == 'due_date_desc':
        queryset = queryset.order_by('-due_date')
    elif sort_by == 'created_desc':
        queryset = queryset.order_by('-created_at')
    else:
        # Default: show null due_date last, then sort by due_date ascending
        queryset = queryset.order_by('due_date')

    # Pagination
    paginator = Paginator(queryset, 10) # 10 tasks per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Retrieve all tags of user for filtering dropdown
    user_tags = Tag.objects.filter(user=request.user)

    context = {
        'page_obj': page_obj,
        'user_tags': user_tags,
        'search_query': search_query,
        'status_filter': status_filter,
        'priority_filter': priority_filter,
        'tag_filter': tag_filter,
        'sort_by': sort_by,
        'today': date.today(),
    }
    return render(request, 'tasks/task_list.html', context)

@login_required
def task_create_view(request):
    if request.method == 'POST':
        form = TaskForm(request.POST, user=request.user)
        if form.is_valid():
            task = form.save(commit=False)
            task.user = request.user
            task.save()
            form.save_m2m() # Save tags (m2m relationship)
            messages.success(request, f"Task '{task.title}' created successfully!")
            return redirect('task_list')
        else:
            messages.error(request, "Failed to create task. Please check the inputs.")
    else:
        form = TaskForm(user=request.user)
    return render(request, 'tasks/task_form.html', {'form': form, 'title': 'Create New Task'})

@login_required
def task_detail_view(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    return render(request, 'tasks/task_detail.html', {'task': task, 'today': date.today()})

@login_required
def task_update_view(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    if request.method == 'POST':
        form = TaskForm(request.POST, instance=task, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, f"Task '{task.title}' updated successfully!")
            return redirect('task_detail', pk=task.pk)
        else:
            messages.error(request, "Failed to update task. Please check the inputs.")
    else:
        form = TaskForm(instance=task, user=request.user)
    return render(request, 'tasks/task_form.html', {'form': form, 'title': 'Edit Task', 'task': task})

@login_required
def task_delete_view(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    if request.method == 'POST':
        title = task.title
        task.delete()
        messages.success(request, f"Task '{title}' deleted successfully.")
        return redirect('task_list')
    # Safe redirect to detail view if someone tries GET access directly
    return redirect('task_detail', pk=pk)


# ==========================================
# TAG MANAGEMENT VIEWS
# ==========================================

@login_required
def tag_list_view(request):
    tags = Tag.objects.filter(user=request.user)
    if request.method == 'POST':
        form = TagForm(request.POST, user=request.user)
        if form.is_valid():
            tag = form.save(commit=False)
            tag.user = request.user
            tag.save()
            messages.success(request, f"Tag '{tag.name}' created successfully!")
            return redirect('tag_list')
        else:
            messages.error(request, "Failed to create tag. It may already exist.")
    else:
        form = TagForm()
    
    context = {
        'tags': tags,
        'form': form
    }
    return render(request, 'tasks/tag_list.html', context)

@login_required
def tag_delete_view(request, pk):
    tag = get_object_or_404(Tag, pk=pk, user=request.user)
    if request.method == 'POST':
        name = tag.name
        tag.delete()
        messages.success(request, f"Tag '{name}' deleted successfully.")
        return redirect('tag_list')
    return redirect('tag_list')
