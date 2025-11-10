"""
DRF Serializers for the news application API.
Handles serialization/deserialization of models to/from JSON.
"""
from rest_framework import serializers
from .models import Article, Newsletter, Publisher, CustomUser


class PublisherSerializer(serializers.ModelSerializer):
    """Serializer for Publisher model"""
    article_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Publisher
        fields = [
            'id', 'name', 'description', 'website',
            'article_count', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']
    
    def get_article_count(self, obj):
        """Get count of approved articles for this publisher"""
        return obj.articles.filter(is_approved=True).count()


class UserSerializer(serializers.ModelSerializer):
    """Serializer for CustomUser model"""
    class Meta:
        model = CustomUser
        fields = ['id', 'username', 'email', 'role', 'first_name', 'last_name']
        read_only_fields = ['id', 'role']


class ArticleListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for article listings"""
    author = serializers.StringRelatedField()
    publisher = serializers.StringRelatedField()
    
    class Meta:
        model = Article
        fields = [
            'id', 'title', 'summary',
            'author', 'publisher',
            'created_at'
        ]
        read_only_fields = fields


class ArticleDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for individual article view"""
    author = UserSerializer(read_only=True)
    publisher = PublisherSerializer(read_only=True)
    approved_by = UserSerializer(read_only=True)
    
    class Meta:
        model = Article
        fields = [
            'id', 'title', 'content', 'summary',
            'author', 'publisher',
            'is_approved', 'approved_by', 'approved_at',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'author', 'is_approved', 'approved_by',
            'approved_at', 'created_at', 'updated_at'
        ]


class NewsletterSerializer(serializers.ModelSerializer):
    """Serializer for Newsletter model"""
    author = UserSerializer(read_only=True)
    publisher = PublisherSerializer(read_only=True)
    approved_by = UserSerializer(read_only=True)
    
    class Meta:
        model = Newsletter
        fields = [
            'id', 'title', 'content',
            'author', 'publisher',
            'is_approved', 'approved_by', 'approved_at',
            'sent_at', 'created_at'
        ]
        read_only_fields = [
            'id', 'author', 'is_approved', 'approved_by',
            'approved_at', 'sent_at', 'created_at'
        ]


class SubscriptionSerializer(serializers.Serializer):
    """Serializer for subscription operations"""
    publisher_id = serializers.IntegerField(required=False)
    journalist_id = serializers.IntegerField(required=False)
    
    def validate(self, data):
        """Ensure at least one ID is provided"""
        if not data.get('publisher_id') and not data.get('journalist_id'):
            raise serializers.ValidationError(
                "Either publisher_id or journalist_id must be provided"
            )
        return data
