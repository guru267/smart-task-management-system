from rest_framework import serializers
from datetime import date
from .models import Tag, Task

class TagSerializer(serializers.ModelSerializer):
    user = serializers.ReadOnlyField(source='user.username')

    class Meta:
        model = Tag
        fields = ['id', 'name', 'user']

    def validate_name(self, value):
        name = value.strip()
        if not name:
            raise serializers.ValidationError("Tag name cannot be empty.")
        request = self.context.get('request')
        if request and request.user:
            if Tag.objects.filter(user=request.user, name__iexact=name).exists():
                raise serializers.ValidationError("You already have a tag with this name.")
        return name

class TaskSerializer(serializers.ModelSerializer):
    tags_details = TagSerializer(source='tags', many=True, read_only=True)
    tags = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=Tag.objects.all(),
        required=False
    )
    user = serializers.ReadOnlyField(source='user.username')

    class Meta:
        model = Task
        fields = [
            'id', 'title', 'description', 'status', 'priority', 
            'due_date', 'tags', 'tags_details', 'user', 
            'created_at', 'updated_at'
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Limit tags choice queryset to only the authenticated user's tags
        request = self.context.get('request')
        if request and hasattr(request, 'user') and request.user.is_authenticated:
            self.fields['tags'].queryset = Tag.objects.filter(user=request.user)

    def validate_due_date(self, value):
        if value and value < date.today():
            raise serializers.ValidationError("The due date cannot be in the past.")
        return value

