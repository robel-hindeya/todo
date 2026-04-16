from __future__ import annotations

from django.contrib.auth.models import User
from django.db import transaction
from rest_framework import permissions, status
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView

from .models import Note, Profile, Task
from .serializers import (
  MeSerializer,
  NoteSerializer,
  ProfileSerializer,
  SignupSerializer,
  SyncPayloadSerializer,
  TaskSerializer,
)


def tokens_for_user(user: User):
  refresh = RefreshToken.for_user(user)
  return {'refresh': str(refresh), 'access': str(refresh.access_token)}


class SignupView(APIView):
  permission_classes = [permissions.AllowAny]

  def post(self, request):
    serializer = SignupSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    username = serializer.validated_data['username']
    if User.objects.filter(username=username).exists():
      return Response({'detail': 'Username already exists.'}, status=status.HTTP_400_BAD_REQUEST)
    user = serializer.save()
    return Response({'tokens': tokens_for_user(user)}, status=status.HTTP_201_CREATED)


class MeView(APIView):
  def get(self, request):
    profile, _ = Profile.objects.get_or_create(user=request.user, defaults={'display_name': request.user.username})
    payload = {'username': request.user.username, 'profile': ProfileSerializer(profile, context={'request': request}).data}
    return Response(MeSerializer(payload).data)

  def patch(self, request):
    profile, _ = Profile.objects.get_or_create(user=request.user, defaults={'display_name': request.user.username})
    serializer = ProfileSerializer(profile, data=request.data, partial=True, context={'request': request})
    serializer.is_valid(raise_exception=True)
    updated = serializer.save()
    return Response(ProfileSerializer(updated, context={'request': request}).data)


class MeAvatarView(APIView):
  parser_classes = [MultiPartParser, FormParser]

  def post(self, request):
    profile, _ = Profile.objects.get_or_create(user=request.user, defaults={'display_name': request.user.username})
    avatar = request.FILES.get('avatar')
    if not avatar:
      return Response({'detail': 'Missing avatar file.'}, status=status.HTTP_400_BAD_REQUEST)
    profile.avatar = avatar
    profile.updated_at_ms = int(profile.updated_at_ms or 0) + 1
    profile.save(update_fields=['avatar', 'updated_at_ms'])
    return Response(ProfileSerializer(profile, context={'request': request}).data)


class SyncView(APIView):
  @transaction.atomic
  def post(self, request):
    payload = SyncPayloadSerializer(data=request.data)
    payload.is_valid(raise_exception=True)
    tasks_in = payload.validated_data.get('tasks') or []
    notes_in = payload.validated_data.get('notes') or []

    # Upsert tasks (last-write-wins by updatedAt)
    for raw in tasks_in:
      tid = raw['id']
      incoming_updated = raw['updated_at_ms']
      existing = Task.objects.filter(user=request.user, id=tid).first()
      if existing is None:
        Task.objects.create(user=request.user, **raw)
      else:
        if int(incoming_updated) > int(existing.updated_at_ms):
          for k, v in raw.items():
            setattr(existing, k, v)
          existing.save()

    # Upsert notes
    for raw in notes_in:
      nid = raw['id']
      incoming_updated = raw['updated_at_ms']
      existing = Note.objects.filter(user=request.user, id=nid).first()
      if existing is None:
        Note.objects.create(user=request.user, **raw)
      else:
        if int(incoming_updated) > int(existing.updated_at_ms):
          for k, v in raw.items():
            setattr(existing, k, v)
          existing.save()

    tasks = Task.objects.filter(user=request.user).all()
    notes = Note.objects.filter(user=request.user).all()
    return Response(
      {
        'tasks': TaskSerializer(tasks, many=True).data,
        'notes': NoteSerializer(notes, many=True).data,
      }
    )


class TokenView(TokenObtainPairView):
  permission_classes = [permissions.AllowAny]

