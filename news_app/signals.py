"""
Signal handlers for the news application.
Handles article approval notifications via email and Twitter/X.
"""
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from django.conf import settings
from django.db.models import Q
from .models import Article, Newsletter


@receiver(post_save, sender=Article)
def article_approved_handler(sender, instance, created, **kwargs):
    """
    Signal handler triggered when an article is saved.
    Sends notifications when an article is approved for the first time.
    """
    # Only trigger when article is approved (not on creation)
    # Check if this is a transition to approved status
    if not created and instance.is_approved and instance.approved_at:
        # Check if we've already sent notifications by checking if we have a flag
        # In a production app, you'd track this in the database
        
        # Get subscribers
        subscribers = get_article_subscribers(instance)
        
        # Send email notifications
        if subscribers:
            send_article_notification_emails(instance, subscribers)
        
        # Post to Twitter/X if enabled
        if settings.TWITTER_ENABLED:
            post_article_to_twitter(instance)


@receiver(post_save, sender=Newsletter)
def newsletter_approved_handler(sender, instance, created, **kwargs):
    """
    Signal handler for newsletter approval.
    Similar to article approval but for newsletters.
    """
    if not created and instance.is_approved and instance.approved_at:
        subscribers = get_newsletter_subscribers(instance)
        
        if subscribers:
            send_newsletter_notification_emails(instance, subscribers)


def get_article_subscribers(article):
    """
    Get all readers subscribed to the article's publisher or journalist.
    
    Args:
        article: Article instance
        
    Returns:
        QuerySet of CustomUser instances (readers only)
    """
    from .models import CustomUser
    
    # Build query based on what exists
    query = Q(subscriptions_to_journalists=article.author)
    
    if article.publisher:
        query |= Q(subscriptions_to_publishers=article.publisher)
    
    # Get readers subscribed to either the publisher or the journalist
    subscribers = CustomUser.objects.filter(
        role='reader'
    ).filter(query).distinct()
    
    return subscribers


def get_newsletter_subscribers(newsletter):
    """Get all readers subscribed to the newsletter's publisher or journalist"""
    from .models import CustomUser
    
    subscribers = CustomUser.objects.filter(
        role='reader'
    ).filter(
        Q(subscriptions_to_publishers=newsletter.publisher) |
        Q(subscriptions_to_journalists=newsletter.author)
    ).distinct()
    
    return subscribers


def send_article_notification_emails(article, subscribers):
    """
    Send email notification to all subscribers about the new article.
    
    Args:
        article: Article instance
        subscribers: QuerySet of CustomUser instances
    """
    subject = f"New Article: {article.title}"
    
    publisher_name = article.publisher.name if article.publisher else "Independent"
    
    message = f"""
Hello,

A new article has been published that you might be interested in!

Title: {article.title}
Author: {article.author.username}
Publisher: {publisher_name}

{article.summary if article.summary else article.content[:200] + '...'}

Login to read the full article on our platform.

---
This email was sent because you are subscribed to {publisher_name if article.publisher else article.author.username}.
"""
    
    # Get list of email addresses
    recipient_list = [sub.email for sub in subscribers if sub.email]
    
    if recipient_list:
        try:
            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=recipient_list,
                fail_silently=True,  # Don't crash if email fails
            )
            print(f"✅ Sent article notification emails to {len(recipient_list)} subscribers")
        except Exception as e:
            print(f"❌ Error sending article emails: {e}")


def send_newsletter_notification_emails(newsletter, subscribers):
    """Send email notification about new newsletter"""
    subject = f"Newsletter: {newsletter.title}"
    
    message = f"""
Hello,

A new newsletter has been published!

Title: {newsletter.title}
Author: {newsletter.author.username}

{newsletter.content[:500]}

Login to read the full newsletter on our platform.
"""
    
    recipient_list = [sub.email for sub in subscribers if sub.email]
    
    if recipient_list:
        try:
            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=recipient_list,
                fail_silently=True,
            )
            print(f"✅ Sent newsletter emails to {len(recipient_list)} subscribers")
        except Exception as e:
            print(f"❌ Error sending newsletter emails: {e}")


def post_article_to_twitter(article):
    """
    Post article announcement to Twitter/X using API v2.
    
    Args:
        article: Article instance
    """
    try:
        import tweepy
        
        # Authenticate with Twitter API v2 Client
        client = tweepy.Client(
            consumer_key=settings.TWITTER_API_KEY,
            consumer_secret=settings.TWITTER_API_SECRET,
            access_token=settings.TWITTER_ACCESS_TOKEN,
            access_token_secret=settings.TWITTER_ACCESS_SECRET
        )
        
        # Create tweet text (max 280 characters)
        publisher_hashtag = article.publisher.name.replace(' ', '') if article.publisher else 'Independent'
        tweet_text = (
            f"📰 New Article: {article.title}\n"
            f"By: {article.author.username}\n"
            f"#{publisher_hashtag} #News"
        )
        
        # Truncate if too long
        if len(tweet_text) > 280:
            tweet_text = tweet_text[:277] + "..."
        
        # Post tweet using API v2
        client.create_tweet(text=tweet_text)
        print(f"✅ Posted article to Twitter: {article.title}")
        
    except ImportError:
        print("⚠️ Tweepy not installed. Install with: pip install tweepy")
    except Exception as e:
        print(f"❌ Error posting to Twitter: {e}")
        # Don't crash the application if Twitter fails
