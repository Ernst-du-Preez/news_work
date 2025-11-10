from django.contrib.auth.models import AbstractUser, Group, Permission
from django.db import models
from django.conf import settings
from django.utils import timezone


class Publisher(models.Model):
    """Publisher can have multiple editors and journalists"""
    name = models.CharField(max_length=255, unique=True)
    description = models.TextField(blank=True)
    address = models.TextField(blank=True, null=True)
    website = models.URLField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Publisher"
        verbose_name_plural = "Publishers"

    def __str__(self):
        return self.name


class CustomUser(AbstractUser):
    """
    Custom user model with roles: Reader, Editor, Journalist
    - Readers can subscribe to publishers and journalists
    - Journalists have published articles and newsletters
    - Editors belong to publishers
    """
    ROLE_CHOICES = [
        ("reader", "Reader"),
        ("editor", "Editor"),
        ("journalist", "Journalist"),
    ]
    
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="reader")
    publisher = models.ForeignKey(
        Publisher, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name="staff_members",
        help_text="Publisher this user belongs to (for editors and journalists)"
    )
    
    # Reader-specific fields
    subscriptions_to_publishers = models.ManyToManyField(
        Publisher, 
        blank=True, 
        related_name="subscribed_readers"
    )
    subscriptions_to_journalists = models.ManyToManyField(
        "self", 
        blank=True, 
        symmetrical=False, 
        related_name="subscribers",
        limit_choices_to={'role': 'journalist'}
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "User"
        verbose_name_plural = "Users"

    def save(self, *args, **kwargs):
        """Automatically assign user to appropriate group based on role"""
        is_new = self.pk is None
        super().save(*args, **kwargs)
        
        # Assign to group based on role
        if self.role:
            group_name = self.role.capitalize()
            group, created = Group.objects.get_or_create(name=group_name)
            
            # Clear existing groups and add the new one
            self.groups.clear()
            self.groups.add(group)
            
            # Clear subscriptions for non-readers
            if self.role != "reader":
                self.subscriptions_to_publishers.clear()
                self.subscriptions_to_journalists.clear()

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
    
    @property
    def is_reader(self):
        return self.role == "reader"
    
    @property
    def is_editor(self):
        return self.role == "editor"
    
    @property
    def is_journalist(self):
        return self.role == "journalist"


class Article(models.Model):
    """
    Article model with approval workflow
    - Created by journalists
    - Approved by editors
    - Viewed by readers
    """
    title = models.CharField(max_length=255)
    content = models.TextField()
    summary = models.TextField(max_length=500, blank=True, help_text="Brief summary for listings")
    
    # Author and Publisher
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name="authored_articles",
        limit_choices_to={'role': 'journalist'}
    )
    publisher = models.ForeignKey(
        Publisher, 
        on_delete=models.CASCADE, 
        related_name="articles",
        null=True,
        blank=True,
        help_text="Publisher this article belongs to (optional for independent publishing)"
    )
    
    # Approval workflow
    is_approved = models.BooleanField(default=False, db_index=True)
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="approved_articles",
        limit_choices_to={'role': 'editor'}
    )
    approved_at = models.DateTimeField(null=True, blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_independently = models.BooleanField(
        default=False,
        help_text="Published by journalist without publisher"
    )

    class Meta:
        verbose_name = "Article"
        verbose_name_plural = "Articles"
        ordering = ['-created_at']
        permissions = [
            ("approve_article", "Can approve articles"),
        ]

    def __str__(self):
        return f"{self.title} by {self.author.username}"
    
    def approve(self, editor):
        """Approve the article"""
        if editor.role == "editor":
            self.is_approved = True
            self.approved_by = editor
            self.approved_at = timezone.now()
            self.save()
            return True
        return False


class Newsletter(models.Model):
    """
    Newsletter model
    - Created by journalists
    - Approved by editors
    - Sent to subscribers
    """
    title = models.CharField(max_length=255)
    content = models.TextField()
    
    # Author and Publisher
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="authored_newsletters",
        limit_choices_to={'role': 'journalist'}
    )
    publisher = models.ForeignKey(
        Publisher,
        on_delete=models.CASCADE,
        related_name="newsletters",
        null=True,
        blank=True
    )
    
    # Approval workflow
    is_approved = models.BooleanField(default=False, db_index=True)
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="approved_newsletters",
        limit_choices_to={'role': 'editor'}
    )
    approved_at = models.DateTimeField(null=True, blank=True)
    sent_at = models.DateTimeField(null=True, blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_independently = models.BooleanField(
        default=False,
        help_text="Published by journalist without publisher"
    )

    class Meta:
        verbose_name = "Newsletter"
        verbose_name_plural = "Newsletters"
        ordering = ['-created_at']
        permissions = [
            ("approve_newsletter", "Can approve newsletters"),
        ]

    def __str__(self):
        return f"{self.title} by {self.author.username}"
    
    def approve(self, editor):
        """Approve the newsletter"""
        if editor.role == "editor":
            self.is_approved = True
            self.approved_by = editor
            self.approved_at = timezone.now()
            self.save()
            return True
        return False

