"""
公告模块 - 序列化器
"""

from rest_framework import serializers
from .models import Announcement, AlertRule, AlertRecord


class AnnouncementListSerializer(serializers.ModelSerializer):
    is_bidding_active = serializers.BooleanField(read_only=True)
    days_until_deadline = serializers.IntegerField(read_only=True)

    class Meta:
        model = Announcement
        fields = [
            'id', 'title', 'source', 'region', 'publish_time',
            'procurement_type', 'budget_amount', 'bidding_deadline',
            'is_bidding_active', 'days_until_deadline', 'view_count',
            'llm_parsed', 'created_at'
        ]


class AnnouncementDetailSerializer(serializers.ModelSerializer):
    is_bidding_active = serializers.BooleanField(read_only=True)
    days_until_deadline = serializers.IntegerField(read_only=True)

    class Meta:
        model = Announcement
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at', 'view_count', 'llm_parsed', 'llm_parse_time']


class AnnouncementCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Announcement
        fields = [
            'title', 'url', 'source', 'region', 'publish_time', 'content',
            'procurement_type', 'budget_amount', 'qualification',
            'bidding_deadline', 'contact_person', 'contact_phone', 'contact_email'
        ]

    def validate_url(self, value):
        if Announcement.objects.filter(url=value, is_deleted=False).exists():
            raise serializers.ValidationError("该公告URL已存在")
        return value


class AnnouncementSearchSerializer(serializers.Serializer):
    keyword = serializers.CharField(required=False)
    region = serializers.CharField(required=False)
    procurement_type = serializers.ChoiceField(
        choices=['货物', '服务', '工程'], required=False
    )
    min_budget = serializers.DecimalField(max_digits=15, decimal_places=2, required=False)
    max_budget = serializers.DecimalField(max_digits=15, decimal_places=2, required=False)
    start_date = serializers.DateField(required=False)
    end_date = serializers.DateField(required=False)
    only_active = serializers.BooleanField(default=False)
    ordering = serializers.ChoiceField(
        choices=['-publish_time', 'publish_time', '-budget_amount', 'budget_amount'],
        default='-publish_time'
    )


class AlertRuleSerializer(serializers.ModelSerializer):
    class Meta:
        model = AlertRule
        fields = [
            'id', 'name', 'keywords', 'regions', 'procurement_types',
            'min_budget', 'max_budget', 'is_active', 'trigger_count',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'trigger_count', 'created_at', 'updated_at']


class AlertRecordSerializer(serializers.ModelSerializer):
    rule_name = serializers.CharField(source='rule.name', read_only=True)
    announcement_title = serializers.CharField(source='announcement.title', read_only=True)
    announcement_region = serializers.CharField(source='announcement.region', read_only=True)
    announcement_budget = serializers.DecimalField(
        source='announcement.budget_amount',
        max_digits=15, decimal_places=2, read_only=True
    )
    announcement_type = serializers.CharField(source='announcement.procurement_type', read_only=True)
    announcement_publish_time = serializers.DateTimeField(source='announcement.publish_time', read_only=True)

    class Meta:
        model = AlertRecord
        fields = [
            'id', 'rule', 'rule_name', 'announcement', 'announcement_title',
            'announcement_region', 'announcement_budget', 'announcement_type',
            'announcement_publish_time', 'match_reason', 'is_read', 'created_at'
        ]
        read_only_fields = ['id', 'rule', 'announcement', 'created_at']
