"""
API URL Configuration for the news application.
Maps API endpoints to views.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from . import api_views

# Create router and register viewsets
router = DefaultRouter()
router.register(r'articles', api_views.ArticleViewSet, basename='article')
router.register(r'publishers', api_views.PublisherViewSet, basename='publisher')
router.register(r'journalists', api_views.JournalistViewSet, basename='journalist')

app_name = 'api'

urlpatterns = [
    # JWT Authentication endpoints
    path('auth/login/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    
    # API endpoints (from router)
    path('', include(router.urls)),
]
