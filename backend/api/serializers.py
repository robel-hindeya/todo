from django.contrib.auth.models import User
from rest_framework import serializers

from .models import Note, Profile, Task


class SignupSerializer(serializers.Serializer):
  username = serializers.CharField(max_length=150)
  password = serializers.CharField(min_length=4, write_only=True)

  def validate_username(self, value: str) -> str:
    value = value.strip()
    if not value:
      raise serializers.ValidationError('Username is required.')
    return value

  def create(self, validated_data):
    username = validated_data['username']
    password = validated_data['password']
    user = User.objects.create_user(username=username, password=password)
    Profile.objects.create(user=user, display_name=username, updated_at_ms=0)
    return user


class ProfileSerializer(serializers.ModelSerializer):
  avatar_url = serializers.SerializerMethodField()

  class Meta:
    model = Profile
    fields = ['display_name', 'gender', 'bio', 'avatar_url', 'updated_at_ms']

  def get_avatar_url(self, obj: Profile):
    if not obj.avatar:
      return None
    request = self.context.get('request')
    url = obj.avatar.url
    if request is None:
      return url
    return request.build_absolute_uri(url)


class MeSerializer(serializers.Serializer):
  username = serializers.CharField()
  profile = ProfileSerializer()


class TaskSerializer(serializers.ModelSerializer):
  updatedAt = serializers.IntegerField(source='updated_at_ms')
  deletedAt = serializers.IntegerField(source='deleted_at_ms', allow_null=True, required=False)
  createdAt = serializers.IntegerField(source='created_at_ms')
  scheduledFor = serializers.DateField(source='scheduled_for')
  categoryId = serializers.CharField(source='category_id')
  durationMinutes = serializers.IntegerField(source='duration_minutes')
  timerEndsAt = serializers.IntegerField(source='timer_ends_at_ms', allow_null=True, required=False)

  class Meta:
    model = Task
    fields = [
      'id',
      'title',
      'time',
      'categoryId',
      'done',
      'createdAt',
      'updatedAt',
      'deletedAt',
      'scheduledFor',
      'durationMinutes',
      'timerEndsAt',
    ]


class NoteSerializer(serializers.ModelSerializer):
  createdAt = serializers.IntegerField(source='created_at_ms')
  updatedAt = serializers.IntegerField(source='updated_at_ms')
  deletedAt = serializers.IntegerField(source='deleted_at_ms', allow_null=True, required=False)

  class Meta:
    model = Note
    fields = ['id', 'title', 'body', 'createdAt', 'updatedAt', 'deletedAt']


class SyncPayloadSerializer(serializers.Serializer):
  tasks = TaskSerializer(many=True, required=False)
  notes = NoteSerializer(many=True, required=False)

