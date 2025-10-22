"""
URL configuration for team app.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import TeamCategoryViewSet, TeamMemberViewSet, TeamMetadataViewSet

# Create router and register viewsets
router = DefaultRouter()
router.register(r'categories', TeamCategoryViewSet)
router.register(r'members', TeamMemberViewSet)
router.register(r'metadata', TeamMetadataViewSet)

urlpatterns = [
    path('team/', include(router.urls)),
]
