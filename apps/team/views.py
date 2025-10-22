"""
Views for team management API.
"""
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q
from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiParameter
from drf_spectacular.types import OpenApiTypes

from .models import TeamMember, TeamCategory, TeamMetadata
from .serializers import (
    TeamMemberListSerializer,
    TeamMemberDetailSerializer,
    TeamMemberCreateSerializer,
    TeamCategorySerializer,
    TeamMetadataSerializer,
    TeamStatisticsSerializer
)
from .services import (
    TeamMemberService,
    TeamCategoryService,
    TeamMetadataService
)


@extend_schema_view(
    list=extend_schema(
        summary="List team categories",
        description="Get a list of all team categories with member counts",
        tags=["Categories"]
    ),
    create=extend_schema(
        summary="Create team category",
        description="Create a new team category",
        tags=["Categories"]
    ),
    retrieve=extend_schema(
        summary="Get team category",
        description="Get a specific team category by ID",
        tags=["Categories"]
    ),
    update=extend_schema(
        summary="Update team category",
        description="Update a specific team category",
        tags=["Categories"]
    ),
    destroy=extend_schema(
        summary="Delete team category",
        description="Delete a specific team category",
        tags=["Categories"]
    )
)
class TeamCategoryViewSet(viewsets.ModelViewSet):
    """ViewSet for team categories."""
    
    queryset = TeamCategory.objects.all()
    serializer_class = TeamCategorySerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'created_at']
    ordering = ['name']
    
    @extend_schema(
        summary="Get category members",
        description="Get all members of a specific category",
        tags=["Categories"],
        parameters=[
            OpenApiParameter(
                name='search',
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                description='Search in member names, positions, or emails'
            ),
            OpenApiParameter(
                name='is_leader',
                type=OpenApiTypes.BOOL,
                location=OpenApiParameter.QUERY,
                description='Filter by leadership status'
            )
        ]
    )
    @action(detail=True, methods=['get'])
    def members(self, request, pk=None):
        """Get members of a specific category."""
        category = self.get_object()
        members = TeamMember.objects.filter(category=category).select_related('category')
        
        # Apply search if provided
        search = request.query_params.get('search')
        if search:
            members = members.filter(
                Q(full_name__icontains=search) |
                Q(position__icontains=search) |
                Q(email__icontains=search)
            )
        
        # Apply leader filter if provided
        is_leader = request.query_params.get('is_leader')
        if is_leader is not None:
            members = members.filter(is_leader=is_leader.lower() == 'true')
        
        serializer = TeamMemberListSerializer(members, many=True, context={'request': request})
        return Response(serializer.data)


@extend_schema_view(
    list=extend_schema(
        summary="📋 List Team Members",
        description="""
        Get a paginated list of all team members with advanced filtering options.
        
        **Filtering Options:**
        - `category` - Filter by team category ID
        - `is_leader` - Show only leaders (true) or non-leaders (false)
        - `search` - Search across names, positions, emails, and descriptions
        - `ordering` - Sort by any field (full_name, position, order, created_at)
        
        **Response includes:**
        - Basic member info with photo thumbnails
        - Category information
        - Leadership status
        - Pagination metadata
        """,
        tags=["👥 Members"],
        parameters=[
            OpenApiParameter(
                name='category',
                type=OpenApiTypes.INT,
                location=OpenApiParameter.QUERY,
                description='Filter by category ID (e.g., 1 for Development)'
            ),
            OpenApiParameter(
                name='is_leader',
                type=OpenApiTypes.BOOL,
                location=OpenApiParameter.QUERY,
                description='Show only leaders (true) or non-leaders (false)'
            ),
            OpenApiParameter(
                name='search',
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                description='Search in names, positions, emails, or descriptions'
            ),
            OpenApiParameter(
                name='ordering',
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                description='Sort by field (full_name, position, order, created_at). Use - for descending'
            )
        ]
    ),
    create=extend_schema(
        summary="➕ Create Team Member",
        description="""
        Create a new team member with all profile information.
        
        **Required fields:**
        - `full_name` - Member's full name
        - `position` - Job position/title
        - `category` - Team category ID
        
        **Optional fields:**
        - `photo` - Profile photo (will generate thumbnails automatically)
        - `description` - Bio or description
        - `expertise_tags` - Array of skills/expertise areas
        - `is_leader` - Leadership status (default: false)
        - `email` - Contact email
        - `linkedin_url` - LinkedIn profile URL
        - `order` - Display order for sorting
        """,
        tags=["👥 Members"]
    ),
    retrieve=extend_schema(
        summary="👤 Get Team Member Details",
        description="""
        Get detailed information about a specific team member.
        
        **Returns:**
        - Complete profile information
        - Full-size and thumbnail photo URLs
        - Category details
        - Expertise tags as both array and display string
        - All contact information
        """,
        tags=["👥 Members"]
    ),
    update=extend_schema(
        summary="✏️ Update Team Member",
        description="Update team member information. Use PATCH for partial updates.",
        tags=["👥 Members"]
    ),
    destroy=extend_schema(
        summary="🗑️ Delete Team Member",
        description="Permanently delete a team member from the system.",
        tags=["👥 Members"]
    )
)
class TeamMemberViewSet(viewsets.ModelViewSet):
    """ViewSet for team members."""
    
    queryset = TeamMember.objects.select_related('category').all()
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'is_leader']
    search_fields = ['full_name', 'position', 'email', 'description']
    ordering_fields = ['full_name', 'position', 'order', 'created_at']
    ordering = ['-is_leader', 'order', 'full_name']
    
    def get_serializer_class(self):
        """Return appropriate serializer based on action."""
        if self.action == 'list':
            return TeamMemberListSerializer
        elif self.action == 'create':
            return TeamMemberCreateSerializer
        return TeamMemberDetailSerializer
    
    @extend_schema(
        summary="👑 Get Team Leaders",
        description="""
        Get all team members who have leadership status.
        
        **Use cases:**
        - Display leadership team on website
        - Management dashboard
        - Contact information for leaders
        
        **Returns:** List of leaders with basic info and photos
        """,
        tags=["👥 Members"]
    )
    @action(detail=False, methods=['get'])
    def leaders(self, request):
        """Get all team leaders."""
        leaders = TeamMember.objects.filter(is_leader=True).select_related('category')
        serializer = TeamMemberListSerializer(leaders, many=True, context={'request': request})
        return Response(serializer.data)
    
    @extend_schema(
        summary="📂 Get Members by Category",
        description="""
        Get all members organized by their categories.
        
        **Perfect for:**
        - Department-based team pages
        - Category filtering on frontend
        - Organizational charts
        
        **Returns:** Categories with their respective members
        """,
        tags=["👥 Members"]
    )
    @action(detail=False, methods=['get'])
    def by_category(self, request):
        """Get members grouped by category."""
        categories = TeamCategory.objects.prefetch_related('members').all()
        result = []
        
        for category in categories:
            members = category.members.all()
            members_serializer = TeamMemberListSerializer(
                members, many=True, context={'request': request}
            )
            result.append({
                'category': TeamCategorySerializer(category).data,
                'members': members_serializer.data
            })
        
        return Response(result)
    
    @extend_schema(
        summary="Advanced member search",
        description="Search team members with advanced filtering options",
        tags=["Members"],
        parameters=[
            OpenApiParameter(
                name='q',
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                description='Search query for names, positions, emails, or descriptions'
            ),
            OpenApiParameter(
                name='category',
                type=OpenApiTypes.INT,
                location=OpenApiParameter.QUERY,
                description='Filter by category ID'
            ),
            OpenApiParameter(
                name='is_leader',
                type=OpenApiTypes.BOOL,
                location=OpenApiParameter.QUERY,
                description='Filter by leadership status'
            )
        ]
    )
    @action(detail=False, methods=['get'])
    def search(self, request):
        """Advanced search for team members."""
        search_query = request.query_params.get('q', '')
        category_id = request.query_params.get('category')
        is_leader = request.query_params.get('is_leader')
        
        queryset = self.get_queryset()
        
        if search_query:
            queryset = queryset.filter(
                Q(full_name__icontains=search_query) |
                Q(position__icontains=search_query) |
                Q(email__icontains=search_query) |
                Q(description__icontains=search_query)
            )
        
        if category_id:
            queryset = queryset.filter(category_id=category_id)
        
        if is_leader is not None:
            queryset = queryset.filter(is_leader=is_leader.lower() == 'true')
        
        serializer = TeamMemberListSerializer(queryset, many=True, context={'request': request})
        return Response(serializer.data)


@extend_schema_view(
    list=extend_schema(
        summary="List team metadata",
        description="Get a list of all team metadata/statistics",
        tags=["Metadata"]
    ),
    create=extend_schema(
        summary="Create team metadata",
        description="Create new team metadata",
        tags=["Metadata"]
    ),
    retrieve=extend_schema(
        summary="Get team metadata",
        description="Get specific team metadata by ID",
        tags=["Metadata"]
    ),
    update=extend_schema(
        summary="Update team metadata",
        description="Update specific team metadata",
        tags=["Metadata"]
    ),
    destroy=extend_schema(
        summary="Delete team metadata",
        description="Delete specific team metadata",
        tags=["Metadata"]
    )
)
class TeamMetadataViewSet(viewsets.ModelViewSet):
    """ViewSet for team metadata."""
    
    queryset = TeamMetadata.objects.all()
    serializer_class = TeamMetadataSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['title']
    ordering_fields = ['title', 'number', 'order']
    ordering = ['order', 'title']
    
    @extend_schema(
        summary="Get team statistics",
        description="Get comprehensive team statistics and metadata",
        tags=["Metadata"],
        responses={200: TeamStatisticsSerializer}
    )
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Get team statistics summary."""
        total_members = TeamMember.objects.count()
        total_leaders = TeamMember.objects.filter(is_leader=True).count()
        total_categories = TeamCategory.objects.count()
        
        # Get metadata
        metadata = TeamMetadata.objects.all()
        metadata_serializer = TeamMetadataSerializer(metadata, many=True)
        
        statistics_data = {
            'total_members': total_members,
            'total_leaders': total_leaders,
            'total_categories': total_categories,
            'metadata': metadata_serializer.data
        }
        
        serializer = TeamStatisticsSerializer(statistics_data)
        return Response(serializer.data)