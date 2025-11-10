"""
Main URL configuration for news_project.
"""
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/v1/', include('news_app.api_urls', namespace='api')),
    path('', include('news_app.urls')),
]
