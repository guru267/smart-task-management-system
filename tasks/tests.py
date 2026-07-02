from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework.authtoken.models import Token
from datetime import date, timedelta
from .models import Task, Tag, Profile

class TaskModelAndFormsTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='password123')
        self.tag = Tag.objects.create(name='Urgent', user=self.user)

    def test_task_creation(self):
        task = Task.objects.create(
            title='Test Task',
            description='Test description',
            status='PENDING',
            priority='HIGH',
            due_date=date.today() + timedelta(days=2),
            user=self.user
        )
        task.tags.add(self.tag)
        
        self.assertEqual(task.title, 'Test Task')
        self.assertEqual(task.user, self.user)
        self.assertEqual(task.tags.first(), self.tag)
        self.assertEqual(str(task), 'Test Task')

    def test_profile_creation_signal(self):
        self.assertIsNotNone(self.user.profile)
        self.assertEqual(self.user.profile.avatar_color, 'primary')

class TaskWebViewsTests(TestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(username='user1', password='password123')
        self.user2 = User.objects.create_user(username='user2', password='password123')
        
        self.task_user1 = Task.objects.create(
            title='User1 Task',
            status='PENDING',
            priority='MEDIUM',
            user=self.user1
        )
        self.task_user2 = Task.objects.create(
            title='User2 Task',
            status='PENDING',
            priority='HIGH',
            user=self.user2
        )

    def test_dashboard_redirects_for_anonymous_user(self):
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 302) # Redirects to login

    def test_dashboard_accessible_by_logged_in_user(self):
        self.client.login(username='user1', password='password123')
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'User1 Task')
        # Dashboard must not contain user2 task
        self.assertNotContains(response, 'User2 Task')

    def test_task_isolation_in_list_view(self):
        self.client.login(username='user1', password='password123')
        response = self.client.get(reverse('task_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'User1 Task')
        self.assertNotContains(response, 'User2 Task')

    def test_unauthorized_access_to_task_detail(self):
        self.client.login(username='user1', password='password123')
        # Try to view user2's task
        response = self.client.get(reverse('task_detail', args=[self.task_user2.id]))
        self.assertEqual(response.status_code, 404) # Not Found / Safe block

    def test_api_docs_view_accessible_by_anyone(self):
        response = self.client.get(reverse('api_docs'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'REST API Reference')

    def test_profile_view_contains_token(self):
        self.client.login(username='user1', password='password123')
        response = self.client.get(reverse('profile'))
        self.assertEqual(response.status_code, 200)
        self.assertIn('api_token', response.context)
        from rest_framework.authtoken.models import Token
        token = Token.objects.get(user=self.user1)
        self.assertEqual(response.context['api_token'], token.key)

class TaskAPITests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='apiuser', password='password123')
        self.token = Token.objects.create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + self.token.key)
        
        self.tag = Tag.objects.create(name='Work', user=self.user)
        self.task = Task.objects.create(
            title='API Task',
            description='Verify rest apis',
            status='PENDING',
            priority='LOW',
            user=self.user
        )

    def test_api_task_list(self):
        url = reverse('task-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Verify JSON list contains the task
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['title'], 'API Task')

    def test_api_task_create_with_future_date(self):
        url = reverse('task-list')
        data = {
            'title': 'New API Task',
            'status': 'PENDING',
            'priority': 'MEDIUM',
            'due_date': (date.today() + timedelta(days=5)).strftime('%Y-%m-%d'),
            'tags': [self.tag.id]
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Task.objects.filter(title='New API Task').count(), 1)

    def test_api_task_create_validation_past_date(self):
        url = reverse('task-list')
        data = {
            'title': 'New API Task Past Due',
            'status': 'PENDING',
            'priority': 'MEDIUM',
            'due_date': (date.today() - timedelta(days=5)).strftime('%Y-%m-%d')
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('due_date', response.data)
