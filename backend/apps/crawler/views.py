"""
爬虫控制模块 - 视图
"""

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser
from django.conf import settings

from .models import CrawlTask
from .serializers import (
    CrawlTaskSerializer,
    CrawlTaskCreateSerializer,
    StartCrawlSerializer
)
from .tasks import run_spider_task, batch_parse_unparsed_announcements


class CrawlTaskViewSet(viewsets.ModelViewSet):
    """爬虫任务视图集"""
    
    queryset = CrawlTask.objects.all()
    serializer_class = CrawlTaskSerializer
    permission_classes = [IsAdminUser]  # 只有管理员可以操作
    filterset_fields = ['status', 'spider_name']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        """根据action返回不同的序列化器"""
        if self.action == 'create':
            return CrawlTaskCreateSerializer
        return CrawlTaskSerializer
    
    @action(detail=False, methods=['post'])
    def start_crawl(self, request):
        """
        启动爬虫任务
        POST /api/crawler/start_crawl/
        """
        serializer = StartCrawlSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        spider_name = serializer.validated_data['spider_name']
        task_name = serializer.validated_data.get('task_name', f'手动爬取 - {spider_name}')
        
        # 构建任务参数
        task_params = {}
        if 'start_date' in serializer.validated_data:
            task_params['start_date'] = str(serializer.validated_data['start_date'])
        if 'end_date' in serializer.validated_data:
            task_params['end_date'] = str(serializer.validated_data['end_date'])
        if 'region' in serializer.validated_data:
            task_params['region'] = serializer.validated_data['region']
        
        # 创建任务
        task = CrawlTask.objects.create(
            task_name=task_name,
            spider_name=spider_name,
            task_params=task_params if task_params else None
        )
        
        # 异步执行
        celery_task = run_spider_task.delay(task.id)
        
        return Response({
            'message': '爬虫任务已启动',
            'task_id': task.id,
            'celery_task_id': celery_task.id
        }, status=status.HTTP_201_CREATED)
    
    @action(detail=True, methods=['post'])
    def stop(self, request, pk=None):
        """
        停止爬虫任务
        POST /api/crawler/{id}/stop/
        """
        task = self.get_object()
        
        if task.status != 'running':
            return Response({
                'error': '只能停止运行中的任务'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # 这里应该实现停止爬虫的逻辑
        # 实际部署时需要通过scrapyd API或其他方式停止
        task.status = 'stopped'
        task.save(update_fields=['status'])
        
        return Response({
            'message': '任务已停止',
            'task': CrawlTaskSerializer(task).data
        })
    
    @action(detail=False, methods=['get'])
    def available_spiders(self, request):
        """
        获取可用的爬虫列表
        GET /api/crawler/available_spiders/
        """
        sources = settings.CRAWLER_CONFIG.get('SOURCES', [])
        spiders = [
            {
                'name': source['spider'],
                'display_name': source['name'],
                'url': source['url']
            }
            for source in sources
        ]
        
        return Response(spiders)
    
    @action(detail=False, methods=['post'])
    def batch_parse_llm(self, request):
        """
        批量LLM解析
        POST /api/crawler/batch_parse_llm/
        """
        limit = int(request.data.get('limit', 50))
        
        # 异步执行批量解析
        task = batch_parse_unparsed_announcements.delay(limit)
        
        return Response({
            'message': f'已提交批量解析任务（最多{limit}条）',
            'celery_task_id': task.id
        }, status=status.HTTP_202_ACCEPTED)
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """
        爬虫任务统计
        GET /api/crawler/statistics/
        """
        from django.db.models import Count, Sum
        
        stats = {
            'total_tasks': CrawlTask.objects.count(),
            'success_tasks': CrawlTask.objects.filter(status='success').count(),
            'failed_tasks': CrawlTask.objects.filter(status='failed').count(),
            'running_tasks': CrawlTask.objects.filter(status='running').count(),
            'total_items_crawled': CrawlTask.objects.aggregate(
                total=Sum('items_crawled')
            )['total'] or 0,
            'total_items_saved': CrawlTask.objects.aggregate(
                total=Sum('items_saved')
            )['total'] or 0,
        }
        
        # 各爬虫任务统计
        spider_stats = CrawlTask.objects.values('spider_name').annotate(
            task_count=Count('id'),
            items_crawled=Sum('items_crawled'),
            items_saved=Sum('items_saved')
        )
        
        stats['spider_stats'] = list(spider_stats)
        
        return Response(stats)
