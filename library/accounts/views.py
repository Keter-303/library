from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from users.serializers import UserSerializer

from .serializers import UserRegistrationSerializer


class UserRegistrationView(generics.CreateAPIView):
    serializer_class = UserRegistrationSerializer


class LogOutView(APIView):
    """Blacklists the refresh token, so it cannot give new access tokens."""

    def post(self, request):
        try:
            # str: RefreshToken(None) would make a new token instead of refusing
            RefreshToken(str(request.data.get("refresh", ""))).blacklist()
        except TokenError:
            return Response(
                {"refresh": "Invalid or expired token."}, status=status.HTTP_400_BAD_REQUEST
            )
        return Response(status=status.HTTP_204_NO_CONTENT)


class ProfileView(generics.RetrieveUpdateAPIView):
    """The signed-in user's own data; nobody else's can be reached through it."""

    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user
