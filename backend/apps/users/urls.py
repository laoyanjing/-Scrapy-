from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import UserViewSet, BrowseHistoryViewSet, FavoriteViewSet

router = DefaultRouter()
router.register(r'browse-history', BrowseHistoryViewSet, basename='browse-history')
router.register(r'favorites', FavoriteViewSet, basename='favorite')
router.register(r'', UserViewSet, basename='user')

urlpatterns = [
    path('', include(router.urls)),
]