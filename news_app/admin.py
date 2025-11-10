from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, Publisher, Article, Newsletter


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    """Custom admin for CustomUser model"""
    list_display = ('username', 'email', 'role', 'publisher', 'is_staff')
    list_filter = ('role', 'is_staff', 'is_active')
    search_fields = ('username', 'email')
    
    fieldsets = UserAdmin.fieldsets + (
        ('Role & Publisher', {
            'fields': ('role', 'publisher')
        }),
        ('Subscriptions (Reader only)', {
            'fields': ('subscriptions_to_publishers', 'subscriptions_to_journalists'),
            'classes': ('collapse',)
        }),
    )
    
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Role & Publisher', {
            'fields': ('role', 'publisher')
        }),
    )


@admin.register(Publisher)
class PublisherAdmin(admin.ModelAdmin):
    """Admin for Publisher model"""
    list_display = ('name', 'website', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('name', 'description')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        (None, {
            'fields': ('name', 'description')
        }),
        ('Contact Information', {
            'fields': ('website', 'address')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    """Admin for Article model"""
    list_display = ('title', 'author', 'publisher', 'is_approved', 'approved_by', 'created_at')
    list_filter = ('is_approved', 'created_at', 'publisher')
    search_fields = ('title', 'content', 'author__username')
    readonly_fields = ('created_at', 'updated_at', 'approved_at', 'approved_by')
    
    fieldsets = (
        (None, {
            'fields': ('title', 'summary', 'content')
        }),
        ('Author & Publisher', {
            'fields': ('author', 'publisher')
        }),
        ('Approval Status', {
            'fields': ('is_approved', 'approved_by', 'approved_at')
        }),
        ('Publishing', {
            'fields': ('published_independently',)
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def save_model(self, request, obj, form, change):
        """Auto-approve if editor is saving"""
        if request.user.role == 'editor' and 'is_approved' in form.changed_data:
            if obj.is_approved and not obj.approved_by:
                obj.approve(request.user)
                return
        super().save_model(request, obj, form, change)


@admin.register(Newsletter)
class NewsletterAdmin(admin.ModelAdmin):
    """Admin for Newsletter model"""
    list_display = ('title', 'author', 'publisher', 'is_approved', 'sent_at', 'created_at')
    list_filter = ('is_approved', 'sent_at', 'created_at', 'publisher')
    search_fields = ('title', 'content', 'author__username')
    readonly_fields = ('created_at', 'updated_at', 'approved_at', 'approved_by', 'sent_at')
    
    fieldsets = (
        (None, {
            'fields': ('title', 'content')
        }),
        ('Author & Publisher', {
            'fields': ('author', 'publisher')
        }),
        ('Approval Status', {
            'fields': ('is_approved', 'approved_by', 'approved_at')
        }),
        ('Publishing', {
            'fields': ('published_independently', 'sent_at')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def save_model(self, request, obj, form, change):
        """Auto-approve if editor is saving"""
        if request.user.role == 'editor' and 'is_approved' in form.changed_data:
            if obj.is_approved and not obj.approved_by:
                obj.approve(request.user)
                return
        super().save_model(request, obj, form, change)
