"""
爬虫控制模块 - 序列化器
"""

from rest_framework import serializers
from .models import CrawlTask


class CrawlTaskSerializer(serializers.ModelSerializer):
    """爬虫任务序列化器"""
    
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = CrawlTask
        fields = '__all__'
        read_only_fields = [
            'id', 'status', 'progress', 'items_crawled', 'items_saved',
            'items_failed', 'start_time', 'end_time', 'duration',
            'error_msg', 'error_trace', 'created_at', 'updated_at'
        ]


class CrawlTaskCreateSerializer(serializers.ModelSerializer):
    """创建爬虫任务序列化器"""
    
    class Meta:
        model = CrawlTask
        fields = ['task_name', 'spider_name', 'task_params']


class StartCrawlSerializer(serializers.Serializer):
    """启动爬虫参数序列化器"""
    
    spider_name = serializers.CharField(help_text='爬虫名称')
    task_name = serializers.CharField(required=False, help_text='任务名称（可选）')
    start_date = serializers.DateField(required=False, help_text='开始日期（可选）')
    end_date = serializers.DateField(required=False, help_text='结束日期（可选）')
    region = serializers.CharField(required=False, help_text='指定地区（可选）')
