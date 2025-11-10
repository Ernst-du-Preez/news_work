"""
Management command to set up groups and permissions for the news application.
Run with: python manage.py setup_groups
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from news_app.models import Article, Newsletter


class Command(BaseCommand):
    help = 'Set up user groups and permissions for Reader, Editor, and Journalist roles'

    def handle(self, *args, **kwargs):
        # Get content types
        article_ct = ContentType.objects.get_for_model(Article)
        newsletter_ct = ContentType.objects.get_for_model(Newsletter)

        # Define permissions for each group
        groups_permissions = {
            'Reader': {
                'Article': ['view'],
                'Newsletter': ['view'],
            },
            'Editor': {
                'Article': ['view', 'change', 'delete', 'approve'],
                'Newsletter': ['view', 'change', 'delete', 'approve'],
            },
            'Journalist': {
                'Article': ['add', 'view', 'change', 'delete'],
                'Newsletter': ['add', 'view', 'change', 'delete'],
            },
        }

        for group_name, permissions_dict in groups_permissions.items():
            # Create or get the group
            group, created = Group.objects.get_or_create(name=group_name)
            
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created group: {group_name}'))
            else:
                self.stdout.write(f'Group already exists: {group_name}')
            
            # Clear existing permissions
            group.permissions.clear()
            
            # Add Article permissions
            if 'Article' in permissions_dict:
                for perm_codename in permissions_dict['Article']:
                    if perm_codename == 'approve':
                        # Custom permission
                        perm = Permission.objects.get(
                            codename='approve_article',
                            content_type=article_ct
                        )
                    else:
                        # Standard permission
                        perm = Permission.objects.get(
                            codename=f'{perm_codename}_article',
                            content_type=article_ct
                        )
                    group.permissions.add(perm)
                    self.stdout.write(f'  Added {perm.name} to {group_name}')
            
            # Add Newsletter permissions
            if 'Newsletter' in permissions_dict:
                for perm_codename in permissions_dict['Newsletter']:
                    if perm_codename == 'approve':
                        # Custom permission
                        perm = Permission.objects.get(
                            codename='approve_newsletter',
                            content_type=newsletter_ct
                        )
                    else:
                        # Standard permission
                        perm = Permission.objects.get(
                            codename=f'{perm_codename}_newsletter',
                            content_type=newsletter_ct
                        )
                    group.permissions.add(perm)
                    self.stdout.write(f'  Added {perm.name} to {group_name}')
        
        self.stdout.write(self.style.SUCCESS('\nSuccessfully set up all groups and permissions!'))
        self.stdout.write('\nSummary:')
        self.stdout.write('  Reader: Can view articles and newsletters')
        self.stdout.write('  Editor: Can view, update, delete, and approve articles and newsletters')
        self.stdout.write('  Journalist: Can create, view, update, and delete articles and newsletters')
