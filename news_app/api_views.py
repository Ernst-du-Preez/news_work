"""
API Views for the news application.
Provides RESTful endpoints for articles, publishers, and subscriptions.
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q
from .models import Article, Newsletter, Publisher, CustomUser
from .serializers import (
    ArticleListSerializer, ArticleDetailSerializer,
    NewsletterSerializer, PublisherSerializer,
    SubscriptionSerializer, UserSerializer
)


class ArticleViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint for retrieving articles.
    
    Readers: See approved articles from their subscriptions
    Journalists: See their own articles
    Editors: See all articles from their publisher
    """
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        """Use detailed serializer for detail view, list serializer for list"""
        if self.action == 'retrieve':
            return ArticleDetailSerializer
        return ArticleListSerializer
    
    def get_queryset(self):
        """
        Return articles based on user role and subscriptions.
        This is the core requirement: subscription-based article retrieval.
        """
        user = self.request.user
        
        if user.role == 'reader':
            # REQUIREMENT: Return only approved articles from subscribed publishers/journalists
            subscribed_publishers = user.subscriptions_to_publishers.all()
            subscribed_journalists = user.subscriptions_to_journalists.all()
            
            queryset = Article.objects.filter(
                is_approved=True  # Only approved articles
            ).filter(
                Q(publisher__in=subscribed_publishers) |
                Q(author__in=subscribed_journalists)
            ).distinct().select_related('author', 'publisher', 'approved_by')
            
            return queryset.order_by('-created_at')
        
        elif user.role == 'journalist':
            # Journalists see their own articles
            return Article.objects.filter(
                author=user
            ).select_related('publisher', 'approved_by').order_by('-created_at')
        
        elif user.role == 'editor':
            # Editors see all articles from their publisher
            if user.publisher:
                return Article.objects.filter(
                    publisher=user.publisher
                ).select_related('author', 'approved_by').order_by('-created_at')
            # If editor has no publisher, show all
            return Article.objects.all().select_related(
                'author', 'publisher', 'approved_by'
            ).order_by('-created_at')
        
        # Default: empty queryset
        return Article.objects.none()
    
    @action(detail=False, methods=['get'])
    def by_publisher(self, request):
        """
        Get approved articles by specific publisher.
        Query param: publisher_id
        """
        publisher_id = request.query_params.get('publisher_id')
        
        if not publisher_id:
            return Response(
                {'error': 'publisher_id query parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            publisher = Publisher.objects.get(id=publisher_id)
        except Publisher.DoesNotExist:
            return Response(
                {'error': 'Publisher not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        articles = Article.objects.filter(
            publisher=publisher,
            is_approved=True
        ).select_related('author', 'publisher').order_by('-created_at')
        
        page = self.paginate_queryset(articles)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(articles, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def by_journalist(self, request):
        """
        Get approved articles by specific journalist.
        Query param: journalist_id
        """
        journalist_id = request.query_params.get('journalist_id')
        
        if not journalist_id:
            return Response(
                {'error': 'journalist_id query parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            journalist = CustomUser.objects.get(id=journalist_id, role='journalist')
        except CustomUser.DoesNotExist:
            return Response(
                {'error': 'Journalist not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        articles = Article.objects.filter(
            author=journalist,
            is_approved=True
        ).select_related('publisher').order_by('-created_at')
        
        page = self.paginate_queryset(articles)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(articles, many=True)
        return Response(serializer.data)


class PublisherViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint for publishers.
    Allows viewing publishers and managing subscriptions.
    """
    queryset = Publisher.objects.all().order_by('name')
    serializer_class = PublisherSerializer
    permission_classes = [IsAuthenticated]
    
    @action(detail=True, methods=['post'])
    def subscribe(self, request, pk=None):
        """
        Subscribe to a publisher (readers only).
        """
        publisher = self.get_object()
        user = request.user
        
        # Only readers can subscribe
        if user.role != 'reader':
            return Response(
                {'error': 'Only readers can subscribe to publishers'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Add subscription
        user.subscriptions_to_publishers.add(publisher)
        
        return Response({
            'status': 'subscribed',
            'publisher': publisher.name,
            'message': f'Successfully subscribed to {publisher.name}'
        })
    
    @action(detail=True, methods=['post', 'delete'])
    def unsubscribe(self, request, pk=None):
        """
        Unsubscribe from a publisher (readers only).
        """
        publisher = self.get_object()
        user = request.user
        
        if user.role != 'reader':
            return Response(
                {'error': 'Only readers can unsubscribe from publishers'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Remove subscription
        user.subscriptions_to_publishers.remove(publisher)
        
        return Response({
            'status': 'unsubscribed',
            'publisher': publisher.name,
            'message': f'Successfully unsubscribed from {publisher.name}'
        })
    
    @action(detail=False, methods=['get'])
    def my_subscriptions(self, request):
        """Get list of publishers the current user is subscribed to"""
        user = request.user
        
        if user.role != 'reader':
            return Response(
                {'error': 'Only readers have publisher subscriptions'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        publishers = user.subscriptions_to_publishers.all()
        serializer = self.get_serializer(publishers, many=True)
        
        return Response({
            'count': publishers.count(),
            'subscriptions': serializer.data
        })


class JournalistViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint for journalists.
    Allows viewing journalists and managing subscriptions to them.
    """
    queryset = CustomUser.objects.filter(role='journalist').order_by('username')
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]
    
    @action(detail=True, methods=['post'])
    def subscribe(self, request, pk=None):
        """Subscribe to a journalist (readers only)"""
        journalist = self.get_object()
        user = request.user
        
        if user.role != 'reader':
            return Response(
                {'error': 'Only readers can subscribe to journalists'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        user.subscriptions_to_journalists.add(journalist)
        
        return Response({
            'status': 'subscribed',
            'journalist': journalist.username,
            'message': f'Successfully subscribed to {journalist.username}'
        })
    
    @action(detail=True, methods=['post', 'delete'])
    def unsubscribe(self, request, pk=None):
        """Unsubscribe from a journalist (readers only)"""
        journalist = self.get_object()
        user = request.user
        
        if user.role != 'reader':
            return Response(
                {'error': 'Only readers can unsubscribe from journalists'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        user.subscriptions_to_journalists.remove(journalist)
        
        return Response({
            'status': 'unsubscribed',
            'journalist': journalist.username,
            'message': f'Successfully unsubscribed from {journalist.username}'
        })
