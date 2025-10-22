"""
Service layer for team management business logic.
"""
from typing import List, Optional, Dict, Any
from django.db.models import QuerySet, Q
from django.core.paginator import Paginator
from .models import TeamMember, TeamCategory, TeamMetadata


class TeamMemberService:
    """Service for team member operations."""
    
    @staticmethod
    def get_members(
        category_id: Optional[int] = None,
        is_leader: Optional[bool] = None,
        search: Optional[str] = None,
        page: int = 1,
        page_size: int = 20
    ) -> Dict[str, Any]:
        """
        Get filtered and paginated team members.
        
        Args:
            category_id: Filter by category ID
            is_leader: Filter by leadership status
            search: Search in name, position, email
            page: Page number
            page_size: Items per page
            
        Returns:
            Dict with members, pagination info
        """
        queryset = TeamMember.objects.select_related('category').all()
        
        # Apply filters
        if category_id:
            queryset = queryset.filter(category_id=category_id)
        
        if is_leader is not None:
            queryset = queryset.filter(is_leader=is_leader)
        
        if search:
            queryset = queryset.filter(
                Q(full_name__icontains=search) |
                Q(position__icontains=search) |
                Q(email__icontains=search)
            )
        
        # Paginate
        paginator = Paginator(queryset, page_size)
        page_obj = paginator.get_page(page)
        
        return {
            'members': page_obj.object_list,
            'pagination': {
                'current_page': page_obj.number,
                'total_pages': paginator.num_pages,
                'total_items': paginator.count,
                'has_next': page_obj.has_next(),
                'has_previous': page_obj.has_previous(),
            }
        }
    
    @staticmethod
    def get_leaders() -> QuerySet[TeamMember]:
        """Get all team leaders."""
        return TeamMember.objects.filter(is_leader=True).select_related('category')
    
    @staticmethod
    def get_by_category(category_id: int) -> QuerySet[TeamMember]:
        """Get members by category."""
        return TeamMember.objects.filter(
            category_id=category_id
        ).select_related('category')
    
    @staticmethod
    def create_member(data: Dict[str, Any]) -> TeamMember:
        """Create a new team member."""
        return TeamMember.objects.create(**data)
    
    @staticmethod
    def update_member(member_id: int, data: Dict[str, Any]) -> TeamMember:
        """Update a team member."""
        member = TeamMember.objects.get(id=member_id)
        for key, value in data.items():
            setattr(member, key, value)
        member.save()
        return member
    
    @staticmethod
    def delete_member(member_id: int) -> bool:
        """Delete a team member."""
        try:
            TeamMember.objects.get(id=member_id).delete()
            return True
        except TeamMember.DoesNotExist:
            return False


class TeamCategoryService:
    """Service for team category operations."""
    
    @staticmethod
    def get_categories() -> QuerySet[TeamCategory]:
        """Get all categories."""
        return TeamCategory.objects.all()
    
    @staticmethod
    def get_category_with_members(category_id: int) -> Optional[TeamCategory]:
        """Get category with its members."""
        try:
            return TeamCategory.objects.prefetch_related('members').get(id=category_id)
        except TeamCategory.DoesNotExist:
            return None
    
    @staticmethod
    def create_category(data: Dict[str, Any]) -> TeamCategory:
        """Create a new category."""
        return TeamCategory.objects.create(**data)
    
    @staticmethod
    def update_category(category_id: int, data: Dict[str, Any]) -> TeamCategory:
        """Update a category."""
        category = TeamCategory.objects.get(id=category_id)
        for key, value in data.items():
            setattr(category, key, value)
        category.save()
        return category
    
    @staticmethod
    def delete_category(category_id: int) -> bool:
        """Delete a category."""
        try:
            TeamCategory.objects.get(id=category_id).delete()
            return True
        except TeamCategory.DoesNotExist:
            return False


class TeamMetadataService:
    """Service for team metadata operations."""
    
    @staticmethod
    def get_metadata() -> QuerySet[TeamMetadata]:
        """Get all metadata ordered by display order."""
        return TeamMetadata.objects.all()
    
    @staticmethod
    def create_metadata(data: Dict[str, Any]) -> TeamMetadata:
        """Create new metadata."""
        return TeamMetadata.objects.create(**data)
    
    @staticmethod
    def update_metadata(metadata_id: int, data: Dict[str, Any]) -> TeamMetadata:
        """Update metadata."""
        metadata = TeamMetadata.objects.get(id=metadata_id)
        for key, value in data.items():
            setattr(metadata, key, value)
        metadata.save()
        return metadata
    
    @staticmethod
    def delete_metadata(metadata_id: int) -> bool:
        """Delete metadata."""
        try:
            TeamMetadata.objects.get(id=metadata_id).delete()
            return True
        except TeamMetadata.DoesNotExist:
            return False
