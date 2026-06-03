"""
用户模块 - 序列化器
"""

from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User, BrowseHistory, Favorite


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'phone', 'real_name', 'company_name', 'is_active', 'date_joined', 'last_login']
        read_only_fields = ['id', 'date_joined', 'last_login']


class UserRegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)
    password_confirm = serializers.CharField(write_only=True, min_length=6)

    class Meta:
        model = User
        fields = ['username', 'password', 'password_confirm', 'email', 'phone', 'real_name', 'company_name']

    def validate(self, data):
        if data['password'] != data['password_confirm']:
            raise serializers.ValidationError("两次输入的密码不一致")
        return data

    def create(self, validated_data):
        validated_data.pop('password_confirm')
        return User.objects.create_user(**validated_data)


class UserLoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        user = authenticate(username=data['username'], password=data['password'])
        if not user:
            raise serializers.ValidationError("用户名或密码错误")
        if not user.is_active:
            raise serializers.ValidationError("用户账号已被禁用")
        data['user'] = user
        return data


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(required=True, write_only=True)
    new_password = serializers.CharField(required=True, write_only=True, min_length=6)
    new_password_confirm = serializers.CharField(required=True, write_only=True)

    def validate(self, data):
        if data['new_password'] != data['new_password_confirm']:
            raise serializers.ValidationError("两次输入的新密码不一致")
        return data


class BrowseHistorySerializer(serializers.ModelSerializer):
    announcement_title = serializers.CharField(source='announcement.title', read_only=True)
    announcement_region = serializers.CharField(source='announcement.region', read_only=True)
    announcement_publish_time = serializers.DateTimeField(source='announcement.publish_time', read_only=True)

    class Meta:
        model = BrowseHistory
        fields = ['id', 'announcement', 'announcement_title', 'announcement_region',
                  'announcement_publish_time', 'browse_duration', 'created_at']
        read_only_fields = ['id', 'created_at']


class FavoriteSerializer(serializers.ModelSerializer):
    announcement_title = serializers.CharField(source='announcement.title', read_only=True)
    announcement_region = serializers.CharField(source='announcement.region', read_only=True)
    announcement_budget = serializers.DecimalField(
        source='announcement.budget_amount', max_digits=15, decimal_places=2, read_only=True
    )
    announcement_type = serializers.CharField(source='announcement.procurement_type', read_only=True)
    announcement_publish_time = serializers.DateTimeField(source='announcement.publish_time', read_only=True)

    class Meta:
        model = Favorite
        fields = [
            'id', 'announcement', 'announcement_title', 'announcement_region',
            'announcement_budget', 'announcement_type', 'announcement_publish_time',
            'note', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']
