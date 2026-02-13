from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken  # ✅ JWT IMPORT
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from .models import UserProfile
from .serializers import (
    UserSerializer, 
    UserRegistrationSerializer, 
    LoginSerializer,
    UserProfileSerializer
)


class UserViewSet(viewsets.ModelViewSet):
    """User CRUD operations"""
    queryset = User.objects.all()
    serializer_class = UserSerializer
    
    def get_permissions(self):
        if self.action in ['create', 'login', 'register']:
            return [AllowAny()]
        return [IsAuthenticated()]
    
    @action(detail=False, methods=['get'])
    def me(self, request):
        """Current logged-in user"""
        serializer = UserSerializer(request.user)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'], permission_classes=[AllowAny])
    def register(self, request):
        """Register new user with JWT tokens"""
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            
            # ✅ JWT TOKENS GENERATE KARO
            refresh = RefreshToken.for_user(user)
            
            return Response({
                'user': UserSerializer(user).data,
                'tokens': {
                    'refresh': str(refresh),
                    'access': str(refresh.access_token),
                },
                'message': 'Registration successful!'
            }, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['post'], permission_classes=[AllowAny])
    def login(self, request):
        """Login user with JWT tokens"""
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            username = serializer.validated_data['username']
            password = serializer.validated_data['password']
            
            user = authenticate(username=username, password=password)
            
            if user:
                # ✅ JWT TOKENS GENERATE KARO
                refresh = RefreshToken.for_user(user)
                
                return Response({
                    'user': UserSerializer(user).data,
                    'tokens': {
                        'refresh': str(refresh),
                        'access': str(refresh.access_token),
                    },
                    'message': 'Login successful!'
                })
            
            return Response({
                'error': 'Invalid credentials'
            }, status=status.HTTP_401_UNAUTHORIZED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['post'])
    def logout(self, request):
        """Logout user (client should delete tokens)"""
        # JWT me logout client-side hota hai
        # Server pe optional blacklist kar sakte ho
        try:
            refresh_token = request.data.get('refresh')
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()  # Blacklist the refresh token
            
            return Response({'message': 'Logout successful!'})
        except Exception as e:
            return Response({'error': 'Invalid token'}, status=status.HTTP_400_BAD_REQUEST)





















































# from rest_framework import viewsets, status
# from rest_framework.decorators import action, api_view, permission_classes
# from rest_framework.response import Response
# from rest_framework.permissions import AllowAny, IsAuthenticated
# from rest_framework.authtoken.models import Token
# from django.contrib.auth import authenticate
# from django.contrib.auth.models import User
# from .models import UserProfile
# from .serializers import (
#     UserSerializer, 
#     UserRegistrationSerializer, 
#     LoginSerializer,
#     UserProfileSerializer
# )


# class UserViewSet(viewsets.ModelViewSet):
#     """User CRUD operations"""
#     queryset = User.objects.all()
#     serializer_class = UserSerializer
    
#     def get_permissions(self):
#         if self.action in ['create', 'login', 'register']:
#             return [AllowAny()]
#         return [IsAuthenticated()]
    
#     @action(detail=False, methods=['get'])
#     def me(self, request):
#         """Current logged-in user"""
#         serializer = UserSerializer(request.user)
#         return Response(serializer.data)
    
#     @action(detail=False, methods=['post'], permission_classes=[AllowAny])
#     def register(self, request):
#         """Register new user"""
#         serializer = UserRegistrationSerializer(data=request.data)
#         if serializer.is_valid():
#             user = serializer.save()
#             token = Token.objects.get(user=user)
            
#             return Response({
#                 'user': UserSerializer(user).data,
#                 'token': token.key,
#                 'message': 'Registration successful!'
#             }, status=status.HTTP_201_CREATED)
        
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
#     @action(detail=False, methods=['post'], permission_classes=[AllowAny])
#     def login(self, request):
#         """Login user"""
#         serializer = LoginSerializer(data=request.data)
#         if serializer.is_valid():
#             username = serializer.validated_data['username']
#             password = serializer.validated_data['password']
            
#             user = authenticate(username=username, password=password)
            
#             if user:
#                 token, created = Token.objects.get_or_create(user=user)
#                 return Response({
#                     'user': UserSerializer(user).data,
#                     'token': token.key,
#                     'message': 'Login successful!'
#                 })
            
#             return Response({
#                 'error': 'Invalid credentials'
#             }, status=status.HTTP_401_UNAUTHORIZED)
        
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
#     @action(detail=False, methods=['post'])
#     def logout(self, request):
#         """Logout user"""
#         if request.user.is_authenticated:
#             Token.objects.filter(user=request.user).delete()
#             return Response({'message': 'Logout successful!'})
        
#         return Response({'error': 'Not authenticated'}, status=status.HTTP_401_UNAUTHORIZED)