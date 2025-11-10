from django.contrib.auth.decorators import user_passes_test

def group_required(group_name):
    def in_group(user):
        return user.groups.filter(name=group_name).exists()
    return user_passes_test(in_group)

from django.contrib.auth.decorators import user_passes_test
from django.shortcuts import get_object_or_404
from .models import Article

def group_required(group_name):
    def in_group(user):
        return user.groups.filter(name=group_name).exists()
    return user_passes_test(in_group)

def journalist_owns_article(view_func):
    def _wrapped_view(request, *args, **kwargs):
        article = get_object_or_404(Article, pk=kwargs.get("pk"))
        if request.user.role == "journalist" and article.author != request.user:
            return redirect("home")
        return view_func(request, *args, **kwargs)
    return _wrapped_view

from django.contrib.auth.decorators import user_passes_test

def group_required(group_name):
    def in_group(user):
        return user.groups.filter(name=group_name).exists()
    return user_passes_test(in_group)