"""
爬虫控制模块 - URL配置
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CrawlTaskViewSet

router = DefaultRouter()
router.register(r'tasks', CrawlTaskViewSet, basename='crawl-task')

urlpatterns = [
    path('', include(router.urls)),
]
