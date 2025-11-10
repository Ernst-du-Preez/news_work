"""
Django forms for the news application.
"""
from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser, Article, Newsletter, Publisher


class UserRegistrationForm(UserCreationForm):
    """Form for user registration with role selection"""
    email = forms.EmailField(required=True)
    
    class Meta:
        model = CustomUser
        fields = ['username', 'email', 'password1', 'password2', 'role', 'publisher']
        help_texts = {
            'role': 'Select your role in the platform',
            'publisher': 'Required for Editors and Journalists only',
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Make publisher optional for readers
        self.fields['publisher'].required = False
        
        # Add CSS classes for styling
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-control'


class ArticleForm(forms.ModelForm):
    """Form for creating/editing articles"""
    
    class Meta:
        model = Article
        fields = ['title', 'summary', 'content', 'publisher', 'published_independently']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'summary': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 10}),
            'publisher': forms.Select(attrs={'class': 'form-control'}),
            'published_independently': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
        help_texts = {
            'summary': 'Brief summary for article listings (max 500 characters)',
            'published_independently': 'Check if publishing without a publisher',
        }
    
    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        # If user has a publisher, set it as default
        if self.user and self.user.publisher:
            self.fields['publisher'].initial = self.user.publisher
        
        # Make publisher optional if publishing independently
        self.fields['publisher'].required = False
    
    def clean(self):
        cleaned_data = super().clean()
        publisher = cleaned_data.get('publisher')
        published_independently = cleaned_data.get('published_independently')
        
        # Must have either publisher or publish independently
        if not publisher and not published_independently:
            raise forms.ValidationError(
                'You must either select a publisher or check "Publish Independently"'
            )
        
        return cleaned_data


class NewsletterForm(forms.ModelForm):
    """Form for creating/editing newsletters"""
    
    class Meta:
        model = Newsletter
        fields = ['title', 'content', 'publisher', 'published_independently']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 15}),
            'publisher': forms.Select(attrs={'class': 'form-control'}),
            'published_independently': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
    
    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        if self.user and self.user.publisher:
            self.fields['publisher'].initial = self.user.publisher
        
        self.fields['publisher'].required = False


class PublisherForm(forms.ModelForm):
    """Form for creating/editing publishers"""
    
    class Meta:
        model = Publisher
        fields = ['name', 'description', 'address', 'website']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'website': forms.URLInput(attrs={'class': 'form-control'}),
        }


class ArticleApprovalForm(forms.Form):
    """Form for editor article approval"""
    ACTION_CHOICES = [
        ('approve', 'Approve Article'),
        ('reject', 'Reject Article'),
    ]
    
    action = forms.ChoiceField(
        choices=ACTION_CHOICES,
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'}),
        required=True
    )
    
    notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Optional notes about this decision...'
        }),
        help_text='Optional notes (for internal use)'
    )
