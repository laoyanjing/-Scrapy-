"""
用户模块 - 视图
"""

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.authentication import SessionAuthentication
from django.contrib.auth import login, logout

from .models import User, BrowseHistory, Favorite
from .serializers import (
    UserSerializer,
    UserRegisterSerializer,
    UserLoginSerializer,
    ChangePasswordSerializer,
    BrowseHistorySerializer,
    FavoriteSerializer,
)


class CsrfExemptSessionAuthentication(SessionAuthentication):
    def enforce_csrf(self, request):
        return


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer

    def get_permissions(self):
        if self.action in ['register', 'login']:
            return [AllowAny()]
        return [IsAuthenticated()]

    @action(detail=False, methods=['post'], permission_classes=[AllowAny])
    def register(self, request):
        serializer = UserRegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response({'message': '注册成功', 'user': UserSerializer(user).data}, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['post'], permission_classes=[AllowAny])
    def login(self, request):
        serializer = UserLoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        login(request, user)
        return Response({'message': '登录成功', 'user': UserSerializer(user).data})

    @action(detail=False, methods=['post'])
    def logout(self, request):
        logout(request)
        return Response({'message': '登出成功'})

    @action(detail=False, methods=['get'])
    def profile(self, request):
        return Response(UserSerializer(request.user).data)

    @action(detail=False, methods=['put', 'patch'])
    def update_profile(self, request):
        serializer = UserSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({'message': '更新成功', 'user': serializer.data})

    @action(detail=False, methods=['post'])
    def change_password(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = request.user
        if not user.check_password(serializer.validated_data['old_password']):
            return Response({'error': '旧密码错误'}, status=status.HTTP_400_BAD_REQUEST)
        user.set_password(serializer.validated_data['new_password'])
        user.save()
        return Response({'message': '密码修改成功，请重新登录'})


class BrowseHistoryViewSet(viewsets.ModelViewSet):
    serializer_class = BrowseHistorySerializer
    permission_classes = [IsAuthenticated]
    authentication_classes = [CsrfExemptSessionAuthentication]

    def get_queryset(self):
        return BrowseHistory.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=False, methods=['delete'])
    def clear(self, request):
        count = BrowseHistory.objects.filter(user=request.user).delete()[0]
        return Response({'message': f'已清空 {count} 条浏览记录'})


class FavoriteViewSet(viewsets.ModelViewSet):
    serializer_class = FavoriteSerializer
    permission_classes = [IsAuthenticated]
    authentication_classes = [CsrfExemptSessionAuthentication]

    def get_queryset(self):
        return Favorite.objects.filter(user=self.request.user).select_related('announcement')

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    def create(self, request, *args, **kwargs):
        announcement_id = request.data.get('announcement')
        if Favorite.objects.filter(user=request.user, announcement_id=announcement_id).exists():
            return Response({'message': '已收藏', 'already': True}, status=status.HTTP_200_OK)
        return super().create(request, *args, **kwargs)

    @action(detail=False, methods=['delete'])
    def remove_by_announcement(self, request):
        announcement_id = request.query_params.get('announcement_id')
        if not announcement_id:
            return Response({'error': '缺少announcement_id参数'}, status=400)
        deleted, _ = Favorite.objects.filter(
            user=request.user, announcement_id=announcement_id
        ).delete()
        if deleted:
            return Response({'message': '已取消收藏'})
        return Response({'error': '未找到收藏记录'}, status=404)

    @action(detail=False, methods=['get'])
    def check(self, request):
        announcement_id = request.query_params.get('announcement_id')
        is_fav = Favorite.objects.filter(
            user=request.user, announcement_id=announcement_id
        ).exists()
        return Response({'is_favorited': is_fav})