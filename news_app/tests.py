"""
Comprehensive test suite for the news application.
Tests models, permissions, API endpoints, and workflows.
"""
from django.test import TestCase
from django.contrib.auth.models import Group, Permission
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from .models import CustomUser, Publisher, Article, Newsletter


class UserModelTest(TestCase):
    """Test custom user model functionality"""
    
    def setUp(self):
        """Create groups for testing"""
        Group.objects.create(name='Reader')
        Group.objects.create(name='Editor')
        Group.objects.create(name='Journalist')
    
    def test_user_auto_assigned_to_group(self):
        """Test that users are automatically assigned to groups based on role"""
        user = CustomUser.objects.create_user(
            username='testuser',
            password='testpass123',
            role='reader'
        )
        
        self.assertTrue(user.groups.filter(name='Reader').exists())
        self.assertFalse(user.groups.filter(name='Editor').exists())
        self.assertFalse(user.groups.filter(name='Journalist').exists())
    
    def test_user_role_change_updates_group(self):
        """Test that changing user role updates their group"""
        user = CustomUser.objects.create_user(
            username='testuser',
            password='testpass123',
            role='reader'
        )
        
        # Change role to journalist
        user.role = 'journalist'
        user.save()
        
        self.assertTrue(user.groups.filter(name='Journalist').exists())
        self.assertFalse(user.groups.filter(name='Reader').exists())
    
    def test_journalist_subscriptions_cleared(self):
        """Test that journalists can't have subscriptions"""
        publisher = Publisher.objects.create(name='Test Publisher')
        user = CustomUser.objects.create_user(
            username='testjournalist',
            password='testpass123',
            role='journalist'
        )
        
        # Try to add subscription (should be cleared on save)
        user.subscriptions_to_publishers.add(publisher)
        user.save()
        
        self.assertEqual(user.subscriptions_to_publishers.count(), 0)
    
    def test_reader_can_subscribe(self):
        """Test that readers can subscribe to publishers"""
        publisher = Publisher.objects.create(name='Test Publisher')
        user = CustomUser.objects.create_user(
            username='testreader',
            password='testpass123',
            role='reader'
        )
        
        user.subscriptions_to_publishers.add(publisher)
        
        self.assertEqual(user.subscriptions_to_publishers.count(), 1)
        self.assertIn(publisher, user.subscriptions_to_publishers.all())


class ArticleModelTest(TestCase):
    """Test Article model functionality"""
    
    def setUp(self):
        """Set up test data"""
        Group.objects.create(name='Editor')
        Group.objects.create(name='Journalist')
        
        self.publisher = Publisher.objects.create(name='Test Publisher')
        
        self.journalist = CustomUser.objects.create_user(
            username='journalist',
            password='testpass123',
            role='journalist',
            publisher=self.publisher
        )
        
        self.editor = CustomUser.objects.create_user(
            username='editor',
            password='testpass123',
            role='editor',
            publisher=self.publisher
        )
        
        self.article = Article.objects.create(
            title='Test Article',
            content='Test content',
            author=self.journalist,
            publisher=self.publisher
        )
    
    def test_article_created_unapproved(self):
        """Test that new articles are created unapproved"""
        self.assertFalse(self.article.is_approved)
        self.assertIsNone(self.article.approved_by)
        self.assertIsNone(self.article.approved_at)
    
    def test_editor_can_approve_article(self):
        """Test that editor can approve article"""
        result = self.article.approve(self.editor)
        
        self.assertTrue(result)
        self.assertTrue(self.article.is_approved)
        self.assertEqual(self.article.approved_by, self.editor)
        self.assertIsNotNone(self.article.approved_at)
    
    def test_non_editor_cannot_approve(self):
        """Test that non-editors cannot approve articles"""
        result = self.article.approve(self.journalist)
        
        self.assertFalse(result)
        self.assertFalse(self.article.is_approved)
        self.assertIsNone(self.article.approved_by)


class ArticleAPITest(APITestCase):
    """Test Article API endpoints - CORE REQUIREMENT"""
    
    def setUp(self):
        """Set up test data"""
        # Create groups
        Group.objects.create(name='Reader')
        Group.objects.create(name='Editor')
        Group.objects.create(name='Journalist')
        
        # Create publishers
        self.publisher1 = Publisher.objects.create(name='Publisher 1')
        self.publisher2 = Publisher.objects.create(name='Publisher 2')
        
        # Create users
        self.reader = CustomUser.objects.create_user(
            username='reader',
            email='reader@test.com',
            password='testpass123',
            role='reader'
        )
        
        self.journalist1 = CustomUser.objects.create_user(
            username='journalist1',
            password='testpass123',
            role='journalist',
            publisher=self.publisher1
        )
        
        self.journalist2 = CustomUser.objects.create_user(
            username='journalist2',
            password='testpass123',
            role='journalist',
            publisher=self.publisher2
        )
        
        self.editor = CustomUser.objects.create_user(
            username='editor',
            password='testpass123',
            role='editor',
            publisher=self.publisher1
        )
        
        # Create articles
        self.article1 = Article.objects.create(
            title='Article 1 - Publisher 1',
            content='Content 1',
            author=self.journalist1,
            publisher=self.publisher1,
            is_approved=True
        )
        
        self.article2 = Article.objects.create(
            title='Article 2 - Publisher 2',
            content='Content 2',
            author=self.journalist2,
            publisher=self.publisher2,
            is_approved=True
        )
        
        self.article3 = Article.objects.create(
            title='Article 3 - Unapproved',
            content='Content 3',
            author=self.journalist1,
            publisher=self.publisher1,
            is_approved=False  # Not approved
        )
        
        self.client = APIClient()
    
    def test_unauthenticated_access_denied(self):
        """Test that unauthenticated users can't access API"""
        response = self.client.get('/api/v1/articles/')
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_reader_without_subscription_sees_nothing(self):
        """
        CORE REQUIREMENT: Readers without subscriptions see no articles
        """
        self.client.force_authenticate(user=self.reader)
        
        response = self.client.get('/api/v1/articles/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 0)
    
    def test_reader_sees_only_subscribed_publisher_articles(self):
        """
        CORE REQUIREMENT: Readers only see articles from subscribed publishers
        """
        # Subscribe reader to publisher 1
        self.reader.subscriptions_to_publishers.add(self.publisher1)
        
        self.client.force_authenticate(user=self.reader)
        response = self.client.get('/api/v1/articles/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Should only see article1 (from publisher1, approved)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['title'], 'Article 1 - Publisher 1')
    
    def test_reader_sees_only_subscribed_journalist_articles(self):
        """
        CORE REQUIREMENT: Readers see articles from subscribed journalists
        """
        # Subscribe reader to journalist2
        self.reader.subscriptions_to_journalists.add(self.journalist2)
        
        self.client.force_authenticate(user=self.reader)
        response = self.client.get('/api/v1/articles/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Should only see article2 (from journalist2, approved)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['title'], 'Article 2 - Publisher 2')
    
    def test_reader_does_not_see_unapproved_articles(self):
        """
        CORE REQUIREMENT: Readers only see approved articles
        """
        # Subscribe to publisher1 which has both approved and unapproved articles
        self.reader.subscriptions_to_publishers.add(self.publisher1)
        
        self.client.force_authenticate(user=self.reader)
        response = self.client.get('/api/v1/articles/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Should only see article1 (approved), not article3 (unapproved)
        self.assertEqual(len(response.data['results']), 1)
        self.assertNotIn('Article 3', [a['title'] for a in response.data['results']])
    
    def test_reader_multiple_subscriptions(self):
        """
        CORE REQUIREMENT: Readers see combined articles from all subscriptions
        """
        # Subscribe to both publishers
        self.reader.subscriptions_to_publishers.add(self.publisher1, self.publisher2)
        
        self.client.force_authenticate(user=self.reader)
        response = self.client.get('/api/v1/articles/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Should see both article1 and article2 (both approved)
        self.assertEqual(len(response.data['results']), 2)
        titles = [a['title'] for a in response.data['results']]
        self.assertIn('Article 1 - Publisher 1', titles)
        self.assertIn('Article 2 - Publisher 2', titles)
    
    def test_journalist_sees_own_articles(self):
        """Test that journalists see their own articles"""
        self.client.force_authenticate(user=self.journalist1)
        response = self.client.get('/api/v1/articles/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Should see article1 and article3 (their own articles)
        self.assertEqual(len(response.data['results']), 2)
        # Check all articles are by journalist1 (author is string in list serializer)
        for article_data in response.data['results']:
            self.assertIn('journalist1', str(article_data['author']))


class SubscriptionAPITest(APITestCase):
    """Test subscription functionality via API"""
    
    def setUp(self):
        """Set up test data"""
        Group.objects.create(name='Reader')
        Group.objects.create(name='Journalist')
        
        self.publisher = Publisher.objects.create(name='Test Publisher')
        
        self.reader = CustomUser.objects.create_user(
            username='reader',
            password='testpass123',
            role='reader'
        )
        
        self.journalist = CustomUser.objects.create_user(
            username='journalist',
            password='testpass123',
            role='journalist',
            publisher=self.publisher
        )
        
        self.client = APIClient()
    
    def test_reader_can_subscribe_to_publisher(self):
        """Test that readers can subscribe to publishers via API"""
        self.client.force_authenticate(user=self.reader)
        
        response = self.client.post(
            f'/api/v1/publishers/{self.publisher.id}/subscribe/'
        )
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['status'], 'subscribed')
        
        # Verify subscription in database
        self.assertTrue(
            self.reader.subscriptions_to_publishers.filter(
                id=self.publisher.id
            ).exists()
        )
    
    def test_reader_can_unsubscribe_from_publisher(self):
        """Test that readers can unsubscribe from publishers"""
        # First subscribe
        self.reader.subscriptions_to_publishers.add(self.publisher)
        
        self.client.force_authenticate(user=self.reader)
        response = self.client.post(
            f'/api/v1/publishers/{self.publisher.id}/unsubscribe/'
        )
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['status'], 'unsubscribed')
        
        # Verify unsubscription
        self.assertFalse(
            self.reader.subscriptions_to_publishers.filter(
                id=self.publisher.id
            ).exists()
        )
    
    def test_non_reader_cannot_subscribe(self):
        """Test that non-readers cannot subscribe"""
        self.client.force_authenticate(user=self.journalist)
        
        response = self.client.post(
            f'/api/v1/publishers/{self.publisher.id}/subscribe/'
        )
        
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


class JWTAuthenticationTest(APITestCase):
    """Test JWT authentication for API"""
    
    def setUp(self):
        """Set up test user"""
        Group.objects.create(name='Reader')
        
        self.user = CustomUser.objects.create_user(
            username='testuser',
            password='testpass123',
            role='reader'
        )
        
        self.client = APIClient()
    
    def test_can_obtain_jwt_token(self):
        """Test obtaining JWT token with valid credentials"""
        response = self.client.post('/api/v1/auth/login/', {
            'username': 'testuser',
            'password': 'testpass123'
        })
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)
    
    def test_cannot_obtain_token_with_invalid_credentials(self):
        """Test that invalid credentials are rejected"""
        response = self.client.post('/api/v1/auth/login/', {
            'username': 'testuser',
            'password': 'wrongpassword'
        })
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_can_access_api_with_valid_token(self):
        """Test accessing API endpoints with valid JWT token"""
        # Get token
        token_response = self.client.post('/api/v1/auth/login/', {
            'username': 'testuser',
            'password': 'testpass123'
        })
        
        token = token_response.data['access']
        
        # Use token to access API
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        response = self.client.get('/api/v1/articles/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)


# Run tests with: python manage.py test
# Run specific test: python manage.py test news_app.tests.ArticleAPITest
