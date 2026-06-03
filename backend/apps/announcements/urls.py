from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AnnouncementViewSet, AlertRuleViewSet, AlertRecordViewSet

router = DefaultRouter()
router.register(r"alert-rules", AlertRuleViewSet, basename="alert-rule")
router.register(r"alert-records", AlertRecordViewSet, basename="alert-record")
router.register(r"", AnnouncementViewSet, basename="announcement")

urlpatterns = [
    path("", include(router.urls)),
]
