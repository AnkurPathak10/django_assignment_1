from django.db import IntegrityError, transaction
from rest_framework import generics, permissions, serializers
from rest_framework_simplejwt.views import TokenObtainPairView

from .serializers import EmailTokenSerializer, RegisterSerializer


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def perform_create(self, serializer):
        try:
            with transaction.atomic():
                serializer.save()
        except IntegrityError:
            raise serializers.ValidationError({'email': ['An account with this email already exists.']})


class LoginView(TokenObtainPairView):
    serializer_class = EmailTokenSerializer
    authentication_classes = []
