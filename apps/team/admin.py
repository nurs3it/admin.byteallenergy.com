"""
Django admin configuration for team management.
"""
from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe

from .models import TeamMember, TeamCategory, TeamMetadata


@admin.register(TeamCategory)
class TeamCategoryAdmin(admin.ModelAdmin):
    """Admin interface for team categories."""
    
    list_display = ['name', 'description', 'members_count', 'created_at']
    list_filter = ['created_at']
    search_fields = ['name', 'description']
    ordering = ['name']
    
    def members_count(self, obj):
        """Display count of members in this category."""
        return obj.members.count()
    members_count.short_description = 'Members Count'


@admin.register(TeamMember)
class TeamMemberAdmin(admin.ModelAdmin):
    """Admin interface for team members."""
    
    list_display = [
        'photo_thumbnail', 'full_name', 'position', 'category', 
        'is_leader', 'email', 'order', 'created_at'
    ]
    list_filter = ['category', 'is_leader', 'created_at']
    search_fields = ['full_name', 'position', 'email', 'description']
    list_editable = ['is_leader', 'order']
    ordering = ['-is_leader', 'order', 'full_name']
    filter_horizontal = []
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('photo', 'full_name', 'position', 'description')
        }),
        ('Contact Information', {
            'fields': ('email', 'linkedin_url')
        }),
        ('Professional Details', {
            'fields': ('category', 'is_leader', 'order', 'expertise_tags')
        }),
    )
    
    def photo_thumbnail(self, obj):
        """Display photo thumbnail in admin list."""
        if obj.photo:
            return format_html(
                '<img src="{}" width="50" height="50" style="border-radius: 50%;" />',
                obj.photo_thumbnail.url
            )
        return "No Photo"
    photo_thumbnail.short_description = 'Photo'
    
    def get_queryset(self, request):
        """Optimize queryset with select_related."""
        return super().get_queryset(request).select_related('category')
    
    class Media:
        css = {
            'all': ('admin/css/team_admin.css',)
        }


@admin.register(TeamMetadata)
class TeamMetadataAdmin(admin.ModelAdmin):
    """Admin interface for team metadata."""
    
    list_display = ['title', 'number', 'order', 'created_at']
    list_editable = ['number', 'order']
    search_fields = ['title']
    ordering = ['order', 'title']
    
    fieldsets = (
        ('Metadata Information', {
            'fields': ('title', 'number', 'order')
        }),
    )


# Customize admin site
admin.site.site_header = "ByteAllEnergy Admin"
admin.site.site_title = "ByteAllEnergy Admin"
admin.site.index_title = "Team Management System"
