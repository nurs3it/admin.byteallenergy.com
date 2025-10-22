"""
Serializers for team management API.
"""
from rest_framework import serializers
from drf_spectacular.utils import extend_schema_field
from .models import TeamMember, TeamCategory, TeamMetadata


class TeamCategorySerializer(serializers.ModelSerializer):
    """Serializer for team categories."""
    
    members_count = serializers.SerializerMethodField()
    
    class Meta:
        model = TeamCategory
        fields = ['id', 'name', 'description', 'members_count', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    @extend_schema_field(serializers.IntegerField)
    def get_members_count(self, obj) -> int:
        """Get the number of members in this category."""
        return obj.members.count()


class TeamMemberListSerializer(serializers.ModelSerializer):
    """Optimized serializer for team member list view."""
    
    category_name = serializers.CharField(source='category.name', read_only=True)
    photo_url = serializers.SerializerMethodField()
    
    class Meta:
        model = TeamMember
        fields = [
            'id', 'full_name', 'position', 'is_leader', 'email',
            'category', 'category_name', 'photo_url', 'order'
        ]
    
    @extend_schema_field(serializers.URLField(allow_null=True))
    def get_photo_url(self, obj) -> str:
        """Get photo URL or thumbnail URL."""
        if obj.photo:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.photo_thumbnail.url)
            return obj.photo_thumbnail.url
        return None


class TeamMemberDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for team member."""
    
    category = TeamCategorySerializer(read_only=True)
    category_id = serializers.IntegerField(write_only=True)
    photo_url = serializers.SerializerMethodField()
    photo_thumbnail_url = serializers.SerializerMethodField()
    
    class Meta:
        model = TeamMember
        fields = [
            'id', 'photo', 'photo_url', 'photo_thumbnail_url', 'full_name',
            'position', 'description', 'expertise_tags',
            'is_leader', 'email', 'linkedin_url', 'category', 'category_id',
            'order', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    @extend_schema_field(serializers.URLField(allow_null=True))
    def get_photo_url(self, obj) -> str:
        """Get full photo URL."""
        if obj.photo:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.photo.url)
            return obj.photo.url
        return None
    
    @extend_schema_field(serializers.URLField(allow_null=True))
    def get_photo_thumbnail_url(self, obj) -> str:
        """Get thumbnail URL."""
        if obj.photo:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.photo_thumbnail.url)
            return obj.photo_thumbnail.url
        return None
    
    
    def validate_expertise_tags(self, value):
        """Validate expertise tags."""
        if not isinstance(value, list):
            raise serializers.ValidationError("Expertise tags must be a list.")
        
        for tag in value:
            if not isinstance(tag, str):
                raise serializers.ValidationError("Each expertise tag must be a string.")
            if len(tag.strip()) == 0:
                raise serializers.ValidationError("Expertise tags cannot be empty.")
        
        return value
    
    def validate_category_id(self, value):
        """Validate category exists."""
        try:
            TeamCategory.objects.get(id=value)
        except TeamCategory.DoesNotExist:
            raise serializers.ValidationError("Category does not exist.")
        return value


class TeamMetadataSerializer(serializers.ModelSerializer):
    """Serializer for team metadata."""
    
    class Meta:
        model = TeamMetadata
        fields = ['id', 'number', 'title', 'order', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def validate_number(self, value):
        """Validate number is positive."""
        if value <= 0:
            raise serializers.ValidationError("Number must be positive.")
        return value


class TeamMemberCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating team members."""
    
    class Meta:
        model = TeamMember
        fields = [
            'photo', 'full_name', 'position', 'description',
            'expertise_tags', 'is_leader', 'email', 'linkedin_url',
            'category', 'order'
        ]
    
    def validate_expertise_tags(self, value):
        """Validate expertise tags."""
        if not isinstance(value, list):
            raise serializers.ValidationError("Expertise tags must be a list.")
        
        for tag in value:
            if not isinstance(tag, str):
                raise serializers.ValidationError("Each expertise tag must be a string.")
            if len(tag.strip()) == 0:
                raise serializers.ValidationError("Expertise tags cannot be empty.")
        
        return value


class TeamStatisticsSerializer(serializers.Serializer):
    """Serializer for team statistics."""
    
    total_members = serializers.IntegerField()
    total_leaders = serializers.IntegerField()
    total_categories = serializers.IntegerField()
    metadata = TeamMetadataSerializer(many=True)