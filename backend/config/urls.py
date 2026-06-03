"""
广东政府采购信息智能分析平台 - URL路由配置
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi

# API文档配置
schema_view = get_schema_view(
    openapi.Info(
        title="政府采购信息智能分析平台 API",
        default_version='v1',
        description="广东政府采购信息智能分析平台后端API文档",
        contact=openapi.Contact(email="2420601305@gdufs.edu.cn"),
        license=openapi.License(name="MIT License"),
    ),
    public=True,
    permission_classes=[permissions.AllowAny],
)

urlpatterns = [
    # Django Admin
    path('admin/', admin.site.urls),
    
    # API文档
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
    
    # API路由
    path('api/announcements/', include('apps.announcements.urls')),
    path('api/users/', include('apps.users.urls')),
    path('api/crawler/', include('apps.crawler.urls')),
    # path('api/alerts/', include('apps.alerts.urls')),
    # path('api/statistics/', include('apps.statistics.urls')),
]

# 开发环境静态文件服务
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
