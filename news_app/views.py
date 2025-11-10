"""
Web views for the news application.
Handles user authentication, article management, and editor approval workflow.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import login, authenticate
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from .models import Article, Newsletter, Publisher, CustomUser
from .forms import (
    UserRegistrationForm, ArticleForm, NewsletterForm,
    PublisherForm, ArticleApprovalForm
)


# Helper functions for role checking
def is_reader(user):
    return user.is_authenticated and user.role == 'reader'

def is_editor(user):
    return user.is_authenticated and user.role == 'editor'

def is_journalist(user):
    return user.is_authenticated and user.role == 'journalist'


# ============================================================================
# PUBLIC VIEWS
# ============================================================================

def home(request):
    """Homepage - shows latest approved articles"""
    articles = Article.objects.filter(
        is_approved=True
    ).select_related('author', 'publisher').order_by('-created_at')[:10]
    
    publishers = Publisher.objects.all()[:5]
    
    context = {
        'articles': articles,
        'publishers': publishers,
    }
    return render(request, 'news_app/home.html', context)


def article_list(request):
    """List all approved articles with pagination"""
    articles = Article.objects.filter(
        is_approved=True
    ).select_related('author', 'publisher').order_by('-created_at')
    
    # Pagination
    paginator = Paginator(articles, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
    }
    return render(request, 'news_app/article_list.html', context)


def article_detail(request, pk):
    """View individual article detail"""
    article = get_object_or_404(
        Article.objects.select_related('author', 'publisher', 'approved_by'),
        pk=pk,
        is_approved=True  # Only show approved articles publicly
    )
    
    # Check if user is subscribed to the journalist
    is_subscribed_to_journalist = False
    if request.user.is_authenticated and request.user.role == 'reader':
        is_subscribed_to_journalist = request.user.subscriptions_to_journalists.filter(
            pk=article.author.pk
        ).exists()
    
    context = {
        'article': article,
        'is_subscribed_to_journalist': is_subscribed_to_journalist,
    }
    return render(request, 'news_app/article_detail.html', context)


def publisher_detail(request, pk):
    """View publisher and their articles"""
    publisher = get_object_or_404(Publisher, pk=pk)
    articles = Article.objects.filter(
        publisher=publisher,
        is_approved=True
    ).select_related('author').order_by('-created_at')[:20]
    
    # Check if user is subscribed
    is_subscribed = False
    if request.user.is_authenticated and request.user.role == 'reader':
        is_subscribed = request.user.subscriptions_to_publishers.filter(pk=pk).exists()
    
    context = {
        'publisher': publisher,
        'articles': articles,
        'is_subscribed': is_subscribed,
    }
    return render(request, 'news_app/publisher_detail.html', context)


def newsletter_list(request):
    """List all approved newsletters for public viewing"""
    newsletters = Newsletter.objects.filter(
        is_approved=True
    ).select_related('author', 'publisher').order_by('-created_at')
    
    # Pagination
    paginator = Paginator(newsletters, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
    }
    return render(request, 'news_app/newsletter_list.html', context)


def newsletter_detail(request, pk):
    """View individual newsletter detail"""
    newsletter = get_object_or_404(
        Newsletter.objects.select_related('author', 'publisher', 'approved_by'),
        pk=pk,
        is_approved=True  # Only show approved newsletters publicly
    )
    
    # Check if user is subscribed to the journalist
    is_subscribed_to_journalist = False
    if request.user.is_authenticated and request.user.role == 'reader':
        is_subscribed_to_journalist = request.user.subscriptions_to_journalists.filter(
            pk=newsletter.author.pk
        ).exists()
    
    context = {
        'newsletter': newsletter,
        'is_subscribed_to_journalist': is_subscribed_to_journalist,
    }
    return render(request, 'news_app/newsletter_detail.html', context)


# ============================================================================
# AUTHENTICATION VIEWS
# ============================================================================

def register(request):
    """User registration"""
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome {user.username}! Your account has been created.')
            return redirect('news_app:redirect_by_role')
    else:
        form = UserRegistrationForm()
    
    return render(request, 'news_app/register.html', {'form': form})


@login_required
def redirect_by_role(request):
    """Redirect users to appropriate dashboard based on role"""
    user = request.user
    
    if user.role == 'reader':
        return redirect('news_app:reader_dashboard')
    elif user.role == 'editor':
        return redirect('news_app:editor_dashboard')
    elif user.role == 'journalist':
        return redirect('news_app:journalist_dashboard')
    else:
        return redirect('news_app:home')


# ============================================================================
# READER VIEWS
# ============================================================================

@login_required
@user_passes_test(is_reader)
def reader_dashboard(request):
    """Reader dashboard - shows subscribed content"""
    user = request.user
    
    # Get subscriptions
    subscribed_publishers = user.subscriptions_to_publishers.all()
    subscribed_journalists = user.subscriptions_to_journalists.all()
    
    # Get articles from subscriptions
    articles = Article.objects.filter(
        is_approved=True
    ).filter(
        Q(publisher__in=subscribed_publishers) |
        Q(author__in=subscribed_journalists)
    ).distinct().select_related('author', 'publisher').order_by('-created_at')[:20]
    
    context = {
        'subscribed_publishers': subscribed_publishers,
        'subscribed_journalists': subscribed_journalists,
        'articles': articles,
    }
    return render(request, 'news_app/reader_dashboard.html', context)


@login_required
@user_passes_test(is_reader)
def subscribe_publisher(request, pk):
    """Subscribe to a publisher"""
    publisher = get_object_or_404(Publisher, pk=pk)
    request.user.subscriptions_to_publishers.add(publisher)
    messages.success(request, f'Successfully subscribed to {publisher.name}')
    return redirect('news_app:publisher_detail', pk=pk)


@login_required
@user_passes_test(is_reader)
def unsubscribe_publisher(request, pk):
    """Unsubscribe from a publisher"""
    publisher = get_object_or_404(Publisher, pk=pk)
    request.user.subscriptions_to_publishers.remove(publisher)
    messages.success(request, f'Unsubscribed from {publisher.name}')
    return redirect('news_app:reader_dashboard')


@login_required
@user_passes_test(is_reader)
def subscribe_journalist(request, pk):
    """Subscribe to a journalist"""
    journalist = get_object_or_404(CustomUser, pk=pk, role='journalist')
    request.user.subscriptions_to_journalists.add(journalist)
    messages.success(request, f'Successfully subscribed to {journalist.username}')
    return redirect('news_app:reader_dashboard')


@login_required
@user_passes_test(is_reader)
def unsubscribe_journalist(request, pk):
    """Unsubscribe from a journalist"""
    journalist = get_object_or_404(CustomUser, pk=pk, role='journalist')
    request.user.subscriptions_to_journalists.remove(journalist)
    messages.success(request, f'Unsubscribed from {journalist.username}')
    return redirect('news_app:reader_dashboard')


# ============================================================================
# JOURNALIST VIEWS
# ============================================================================

@login_required
@user_passes_test(is_journalist)
def journalist_dashboard(request):
    """Journalist dashboard - manage articles"""
    articles = Article.objects.filter(
        author=request.user
    ).select_related('publisher', 'approved_by').order_by('-created_at')
    
    newsletters = Newsletter.objects.filter(
        author=request.user
    ).select_related('publisher', 'approved_by').order_by('-created_at')
    
    context = {
        'articles': articles,
        'newsletters': newsletters,
    }
    return render(request, 'news_app/journalist_dashboard.html', context)


@login_required
@user_passes_test(is_journalist)
def create_article(request):
    """Create new article"""
    if request.method == 'POST':
        form = ArticleForm(request.POST, user=request.user)
        if form.is_valid():
            article = form.save(commit=False)
            article.author = request.user
            article.save()
            messages.success(request, 'Article created successfully! Waiting for editor approval.')
            return redirect('news_app:journalist_dashboard')
    else:
        form = ArticleForm(user=request.user)
    
    return render(request, 'news_app/article_form.html', {'form': form})


@login_required
@user_passes_test(is_journalist)
def edit_article(request, pk):
    """Edit existing article"""
    article = get_object_or_404(Article, pk=pk, author=request.user)
    
    if request.method == 'POST':
        form = ArticleForm(request.POST, instance=article, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Article updated successfully!')
            return redirect('news_app:journalist_dashboard')
    else:
        form = ArticleForm(instance=article, user=request.user)
    
    return render(request, 'news_app/article_form.html', {'form': form, 'article': article})


@login_required
@user_passes_test(is_journalist)
def delete_article(request, pk):
    """Delete article"""
    article = get_object_or_404(Article, pk=pk, author=request.user)
    
    if request.method == 'POST':
        article.delete()
        messages.success(request, 'Article deleted successfully!')
        return redirect('news_app:journalist_dashboard')
    
    return render(request, 'news_app/article_confirm_delete.html', {'article': article})


@login_required
@user_passes_test(is_journalist)
def create_newsletter(request):
    """Create new newsletter"""
    if request.method == 'POST':
        form = NewsletterForm(request.POST, user=request.user)
        if form.is_valid():
            newsletter = form.save(commit=False)
            newsletter.author = request.user
            newsletter.save()
            messages.success(request, 'Newsletter created successfully!')
            return redirect('news_app:journalist_dashboard')
    else:
        form = NewsletterForm(user=request.user)
    
    return render(request, 'news_app/newsletter_form.html', {'form': form})


# ============================================================================
# EDITOR VIEWS - ARTICLE APPROVAL WORKFLOW
# ============================================================================

@login_required
@user_passes_test(is_editor)
def editor_dashboard(request):
    """
    Editor dashboard - review and approve articles.
    REQUIREMENT: Templates, views, and routes for editor article approval.
    """
    # Get articles needing approval from editor's publisher
    if request.user.publisher:
        pending_articles = Article.objects.filter(
            publisher=request.user.publisher,
            is_approved=False
        ).select_related('author', 'publisher').order_by('-created_at')
        
        approved_articles = Article.objects.filter(
            publisher=request.user.publisher,
            is_approved=True
        ).select_related('author', 'approved_by').order_by('-approved_at')[:10]
    else:
        # If no publisher, show all
        pending_articles = Article.objects.filter(
            is_approved=False
        ).select_related('author', 'publisher').order_by('-created_at')
        
        approved_articles = Article.objects.filter(
            is_approved=True
        ).select_related('author', 'approved_by').order_by('-approved_at')[:10]
    
    context = {
        'pending_articles': pending_articles,
        'approved_articles': approved_articles,
    }
    return render(request, 'news_app/editor_dashboard.html', context)


@login_required
@user_passes_test(is_editor)
def review_article(request, pk):
    """
    Review and approve/reject article.
    REQUIREMENT: Editor approval workflow with access control.
    """
    # Get article - editor can only review articles from their publisher
    if request.user.publisher:
        article = get_object_or_404(
            Article,
            pk=pk,
            publisher=request.user.publisher
        )
    else:
        article = get_object_or_404(Article, pk=pk)
    
    if request.method == 'POST':
        form = ArticleApprovalForm(request.POST)
        if form.is_valid():
            action = form.cleaned_data['action']
            
            if action == 'approve':
                # Approve article - this triggers signals!
                article.approve(request.user)
                messages.success(
                    request,
                    f'Article "{article.title}" approved and published! '
                    f'Notifications sent to subscribers.'
                )
            elif action == 'reject':
                # Just mark as not approved (could add rejection reason field)
                article.is_approved = False
                article.save()
                messages.info(request, f'Article "{article.title}" rejected.')
            
            return redirect('news_app:editor_dashboard')
    else:
        form = ArticleApprovalForm()
    
    context = {
        'article': article,
        'form': form,
    }
    return render(request, 'news_app/review_article.html', context)


@login_required
@user_passes_test(is_editor)
def approve_article(request, pk):
    """Quick approve article (POST only)"""
    if request.method == 'POST':
        if request.user.publisher:
            article = get_object_or_404(
                Article,
                pk=pk,
                publisher=request.user.publisher
            )
        else:
            article = get_object_or_404(Article, pk=pk)
        
        article.approve(request.user)
        messages.success(
            request,
            f'Article "{article.title}" approved! Notifications sent.'
        )
    
    return redirect('news_app:editor_dashboard')


@login_required
@user_passes_test(is_editor)
def edit_article_as_editor(request, pk):
    """Edit article as editor - can modify content and approval status"""
    if request.user.publisher:
        article = get_object_or_404(Article, pk=pk, publisher=request.user.publisher)
    else:
        article = get_object_or_404(Article, pk=pk)
    
    if request.method == 'POST':
        form = ArticleForm(request.POST, instance=article, user=request.user)
        if form.is_valid():
            article = form.save()
            
            # Handle approval status change
            approve_action = request.POST.get('approve_action')
            if approve_action == 'approve' and not article.is_approved:
                article.approve(request.user)
                messages.success(request, f'Article "{article.title}" updated and approved!')
            elif approve_action == 'unapprove' and article.is_approved:
                article.is_approved = False
                article.approved_by = None
                article.approved_at = None
                article.save()
                messages.success(request, f'Article "{article.title}" updated and unapproved.')
            else:
                messages.success(request, f'Article "{article.title}" updated successfully!')
            
            return redirect('news_app:editor_dashboard')
    else:
        form = ArticleForm(instance=article, user=request.user)
    
    context = {
        'form': form,
        'article': article,
        'is_editor_edit': True,
    }
    return render(request, 'news_app/article_form.html', context)


@login_required
@user_passes_test(is_editor)
def edit_newsletter_as_editor(request, pk):
    """Edit newsletter as editor - can modify content and approval status"""
    if request.user.publisher:
        newsletter = get_object_or_404(Newsletter, pk=pk, publisher=request.user.publisher)
    else:
        newsletter = get_object_or_404(Newsletter, pk=pk)
    
    if request.method == 'POST':
        form = NewsletterForm(request.POST, instance=newsletter, user=request.user)
        if form.is_valid():
            newsletter = form.save()
            
            # Handle approval status change
            approve_action = request.POST.get('approve_action')
            if approve_action == 'approve' and not newsletter.is_approved:
                newsletter.approve(request.user)
                messages.success(request, f'Newsletter "{newsletter.title}" updated and approved!')
            elif approve_action == 'unapprove' and newsletter.is_approved:
                newsletter.is_approved = False
                newsletter.approved_by = None
                newsletter.approved_at = None
                newsletter.save()
                messages.success(request, f'Newsletter "{newsletter.title}" updated and unapproved.')
            else:
                messages.success(request, f'Newsletter "{newsletter.title}" updated successfully!')
            
            return redirect('news_app:editor_dashboard')
    else:
        form = NewsletterForm(instance=newsletter, user=request.user)
    
    context = {
        'form': form,
        'newsletter': newsletter,
        'is_editor_edit': True,
    }
    return render(request, 'news_app/newsletter_form.html', context)


# ============================================================================
# PUBLISHER VIEWS
# ============================================================================

def publisher_list(request):
    """List all publishers"""
    publishers = Publisher.objects.all().order_by('name')
    
    # Get subscribed publisher IDs for current user
    subscribed_ids = []
    if request.user.is_authenticated and request.user.role == 'reader':
        subscribed_ids = list(
            request.user.subscriptions_to_publishers.values_list('id', flat=True)
        )
    
    context = {
        'publishers': publishers,
        'subscribed_ids': subscribed_ids,
    }
    return render(request, 'news_app/publisher_list.html', context)
@login_required  
def create_publisher(request):  
    if request.method == 'POST':  
        form = PublisherForm(request.POST)  
        if form.is_valid():  
            publisher = form.save()  
            messages.success(request, f'Publisher "{publisher.name}" created!')  
            return redirect('news_app:publisher_detail', pk=publisher.pk)  
    else:  
        form = PublisherForm()  
    return render(request, 'news_app/publisher_form.html', {'form': form}) 


@login_required
@user_passes_test(is_editor)
def edit_article_as_editor(request, pk):
    if request.user.publisher:
        article = get_object_or_404(Article, pk=pk, publisher=request.user.publisher)
    else:
        article = get_object_or_404(Article, pk=pk)
    if request.method == "POST":
        form = ArticleForm(request.POST, user=article.author)
        if form.is_valid():
            form.save()
            messages.success(request, "Article updated successfully!")
            return redirect("news_app:editor_dashboard")
    else:
        form = ArticleForm(instance=article, user=article.author)
    return render(request, "news_app/article_form.html", {"form": form, "article": article})


def newsletter_list(request):
    newsletters = Newsletter.objects.filter(is_approved=True).select_related("author", "publisher").order_by("-created_at")
    paginator = Paginator(newsletters, 12)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)
    return render(request, "news_app/newsletter_list.html", {"page_obj": page_obj})

def newsletter_detail(request, pk):
    newsletter = get_object_or_404(Newsletter.objects.select_related("author", "publisher"), pk=pk, is_approved=True)
    return render(request, "news_app/newsletter_detail.html", {"newsletter": newsletter})
