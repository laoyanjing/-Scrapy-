"""
爬虫控制模块 - 数据模型
"""

from django.db import models
from django.utils import timezone


class CrawlTask(models.Model):
    """爬虫任务模型"""
    
    STATUS_CHOICES = [
        ('pending', '等待中'),
        ('running', '运行中'),
        ('success', '成功'),
        ('failed', '失败'),
        ('stopped', '已停止'),
    ]
    
    task_name = models.CharField(max_length=100, verbose_name='任务名称')
    spider_name = models.CharField(max_length=50, verbose_name='爬虫名称')
    task_params = models.JSONField(null=True, blank=True, verbose_name='任务参数')
    
    # 任务状态
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name='状态',
        db_index=True
    )
    progress = models.IntegerField(default=0, verbose_name='进度百分比')
    
    # 统计信息
    items_crawled = models.IntegerField(default=0, verbose_name='已抓取数量')
    items_saved = models.IntegerField(default=0, verbose_name='已保存数量')
    items_failed = models.IntegerField(default=0, verbose_name='失败数量')
    
    # 时间信息
    start_time = models.DateTimeField(null=True, blank=True, verbose_name='开始时间')
    end_time = models.DateTimeField(null=True, blank=True, verbose_name='结束时间')
    duration = models.IntegerField(default=0, verbose_name='耗时（秒）')
    
    # 错误信息
    error_msg = models.TextField(null=True, blank=True, verbose_name='错误信息')
    error_trace = models.TextField(null=True, blank=True, verbose_name='错误堆栈')
    
    # 系统字段
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    
    class Meta:
        db_table = 'tb_crawl_task'
        verbose_name = '爬虫任务'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['spider_name', 'status']),
        ]
    
    def __str__(self):
        return f'{self.task_name} - {self.get_status_display()}'
    
    def mark_as_running(self):
        """标记为运行中"""
        self.status = 'running'
        self.start_time = timezone.now()
        self.save(update_fields=['status', 'start_time'])
    
    def mark_as_success(self):
        """标记为成功"""
        self.status = 'success'
        self.end_time = timezone.now()
        if self.start_time:
            self.duration = int((self.end_time - self.start_time).total_seconds())
        self.progress = 100
        self.save(update_fields=['status', 'end_time', 'duration', 'progress'])
    
    def mark_as_failed(self, error_msg='', error_trace=''):
        """标记为失败"""
        self.status = 'failed'
        self.end_time = timezone.now()
        if self.start_time:
            self.duration = int((self.end_time - self.start_time).total_seconds())
        self.error_msg = error_msg
        self.error_trace = error_trace
        self.save(update_fields=['status', 'end_time', 'duration', 'error_msg', 'error_trace'])
    
    def update_progress(self, crawled=0, saved=0, failed=0, progress=0):
        """更新进度"""
        if crawled > 0:
            self.items_crawled += crawled
        if saved > 0:
            self.items_saved += saved
        if failed > 0:
            self.items_failed += failed
        if progress > 0:
            self.progress = min(progress, 100)
        self.save(update_fields=['items_crawled', 'items_saved', 'items_failed', 'progress'])
