"""
Team management models.
"""
from django.db import models
from django.utils import timezone
from imagekit.models import ImageSpecField
from imagekit.processors import ResizeToFill


class TimeStampedModel(models.Model):
    """Abstract base model with created_at and updated_at fields."""
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        abstract = True


class TeamCategory(TimeStampedModel):
    """Category for team members."""
    
    name = models.CharField(max_length=100, unique=True, db_index=True)
    description = models.TextField(blank=True)
    
    class Meta:
        verbose_name = "Team Category"
        verbose_name_plural = "Team Categories"
        ordering = ['name']
    
    def __str__(self):
        return self.name


class TeamMember(TimeStampedModel):
    """Team member model."""
    
    photo = models.ImageField(
        upload_to='team_photos/',
        blank=True,
        null=True,
        help_text="Team member photo"
    )
    photo_thumbnail = ImageSpecField(
        source='photo',
        processors=[ResizeToFill(300, 300)],
        format='JPEG',
        options={'quality': 90}
    )
    full_name = models.CharField(max_length=200, db_index=True)
    position = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    expertise_tags = models.JSONField(
        default=list,
        blank=True,
        help_text="List of expertise areas"
    )
    is_leader = models.BooleanField(default=False, db_index=True)
    email = models.EmailField(blank=True)
    linkedin_url = models.URLField(blank=True)
    category = models.ForeignKey(
        TeamCategory,
        on_delete=models.CASCADE,
        related_name='members'
    )
    order = models.PositiveIntegerField(
        default=0,
        help_text="Order for manual sorting"
    )
    
    class Meta:
        verbose_name = "Team Member"
        verbose_name_plural = "Team Members"
        ordering = ['-is_leader', 'order', 'full_name']
        indexes = [
            models.Index(fields=['category', 'is_leader']),
            models.Index(fields=['is_leader', 'order']),
        ]
    
    def __str__(self):
        return f"{self.full_name} - {self.position}"
    
    @property
    def expertise_tags_display(self):
        """Return expertise tags as comma-separated string."""
        return ', '.join(self.expertise_tags) if self.expertise_tags else ''


class TeamMetadata(TimeStampedModel):
    """Team metadata for statistics and achievements."""
    
    number = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Numeric value for the metadata"
    )
    title = models.CharField(max_length=200)
    order = models.PositiveIntegerField(
        default=0,
        help_text="Order for display"
    )
    
    class Meta:
        verbose_name = "Team Metadata"
        verbose_name_plural = "Team Metadata"
        ordering = ['order', 'title']
    
    def __str__(self):
        return f"{self.title}: {self.number}"
