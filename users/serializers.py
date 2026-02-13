from rest_framework import serializers
from django.contrib.auth.models import User
from .models import UserProfile


class UserProfileSerializer(serializers.ModelSerializer):
    """User profile data"""
    class Meta:
        model = UserProfile
        fields = ['phone', 'avatar', 'total_expenses', 'total_paid', 'created_at']


class UserSerializer(serializers.ModelSerializer):
    """User with profile data"""
    profile = UserProfileSerializer(read_only=True)
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'profile']
        read_only_fields = ['id']


class UserRegistrationSerializer(serializers.ModelSerializer):
    """User registration"""
    password = serializers.CharField(write_only=True, min_length=6)
    password_confirm = serializers.CharField(write_only=True, min_length=6)
    
    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'password_confirm', 'first_name', 'last_name']
    
    def validate(self, data):
        if data['password'] != data['password_confirm']:
            raise serializers.ValidationError("Passwords don't match!")
        return data
    
    def create(self, validated_data):
        validated_data.pop('password_confirm')
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password'],
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', '')
        )
        # ❌ Token.objects.create(user=user)  ← DELETE THIS LINE
        return user


class LoginSerializer(serializers.Serializer):
    """Login credentials"""
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)



















# from rest_framework import serializers
# from django.contrib.auth.models import User
# from .models import UserProfile
# from rest_framework.authtoken.models import Token


# class UserProfileSerializer(serializers.ModelSerializer):
#     """User profile data"""
#     class Meta:
#         model = UserProfile
#         fields = ['phone', 'avatar', 'total_expenses', 'total_paid', 'created_at']


# class UserSerializer(serializers.ModelSerializer):
#     """User with profile data"""
#     profile = UserProfileSerializer(read_only=True)
    
#     class Meta:
#         model = User
#         fields = ['id', 'username', 'email', 'first_name', 'last_name', 'profile']
#         read_only_fields = ['id']


# class UserRegistrationSerializer(serializers.ModelSerializer):
#     """User registration"""
#     password = serializers.CharField(write_only=True, min_length=6)
#     password_confirm = serializers.CharField(write_only=True, min_length=6)
    
#     class Meta:
#         model = User
#         fields = ['username', 'email', 'password', 'password_confirm', 'first_name', 'last_name']
    
#     def validate(self, data):
#         if data['password'] != data['password_confirm']:
#             raise serializers.ValidationError("Passwords don't match!")
#         return data
    
#     def create(self, validated_data):
#         validated_data.pop('password_confirm')
#         user = User.objects.create_user(
#             username=validated_data['username'],
#             email=validated_data['email'],
#             password=validated_data['password'],
#             first_name=validated_data.get('first_name', ''),
#             last_name=validated_data.get('last_name', '')
#         )
#         # Token banao
#         Token.objects.create(user=user)
#         return user


# class LoginSerializer(serializers.Serializer):
#     """Login credentials"""
#     username = serializers.CharField()
#     password = serializers.CharField(write_only=True)