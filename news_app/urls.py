"""
URL configuration for news_app.
Maps views to URL paths.
"""
from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = 'news_app'

urlpatterns = [
    # ========== PUBLIC URLS ==========
    path('', views.home, name='home'),
    path('articles/', views.article_list, name='article_list'),
    path('articles/<int:pk>/', views.article_detail, name='article_detail'),
    path('newsletters/', views.newsletter_list, name='newsletter_list'),
    path('newsletters/<int:pk>/', views.newsletter_detail, name='newsletter_detail'),
    path('publishers/', views.publisher_list, name='publisher_list'),
    path('publishers/create/', views.create_publisher, name='create_publisher'),
    path('publishers/<int:pk>/', views.publisher_detail, name='publisher_detail'),
    
    # ========== AUTHENTICATION ==========
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='news_app/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='/'), name='logout'),
    path('redirect/', views.redirect_by_role, name='redirect_by_role'),
    
    # ========== READER URLS ==========
    path('reader/dashboard/', views.reader_dashboard, name='reader_dashboard'),
    path('reader/subscribe/publisher/<int:pk>/', views.subscribe_publisher, name='subscribe_publisher'),
    path('reader/unsubscribe/publisher/<int:pk>/', views.unsubscribe_publisher, name='unsubscribe_publisher'),
    path('reader/subscribe/journalist/<int:pk>/', views.subscribe_journalist, name='subscribe_journalist'),
    path('reader/unsubscribe/journalist/<int:pk>/', views.unsubscribe_journalist, name='unsubscribe_journalist'),
    
    # ========== JOURNALIST URLS ==========
    path('journalist/dashboard/', views.journalist_dashboard, name='journalist_dashboard'),
    path('journalist/articles/create/', views.create_article, name='create_article'),
    path('journalist/articles/<int:pk>/edit/', views.edit_article, name='edit_article'),
    path('journalist/articles/<int:pk>/delete/', views.delete_article, name='delete_article'),
    path('journalist/newsletters/create/', views.create_newsletter, name='create_newsletter'),
    
    # ========== EDITOR URLS (APPROVAL WORKFLOW) ==========
    path('editor/dashboard/', views.editor_dashboard, name='editor_dashboard'),
    path('editor/review/<int:pk>/', views.review_article, name='review_article'),
    path('editor/approve/<int:pk>/', views.approve_article, name='approve_article'),
    path('editor/articles/<int:pk>/edit/', views.edit_article_as_editor, name='edit_article_as_editor'),
    path('editor/newsletters/<int:pk>/edit/', views.edit_newsletter_as_editor, name='edit_newsletter_as_editor'),
]
