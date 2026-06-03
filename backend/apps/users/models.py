"""
用户模块 - 数据模型
"""

from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    """扩展用户模型"""
    phone = models.CharField(max_length=20, null=True, blank=True, verbose_name='手机号')
    real_name = models.CharField(max_length=50, null=True, blank=True, verbose_name='真实姓名')
    company_name = models.CharField(max_length=200, null=True, blank=True, verbose_name='所属公司')

    class Meta:
        db_table = 'tb_user'
        verbose_name = '用户'
        verbose_name_plural = verbose_name

    def __str__(self):
        return self.username


class BrowseHistory(models.Model):
    """用户浏览历史"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='用户')
    announcement = models.ForeignKey(
        'announcements.Announcement',
        on_delete=models.CASCADE,
        verbose_name='公告'
    )
    browse_duration = models.IntegerField(default=0, verbose_name='浏览时长（秒）')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='浏览时间')

    class Meta:
        db_table = 'tb_browse_history'
        verbose_name = '浏览历史'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', '-created_at']),
        ]

    def __str__(self):
        return f'{self.user.username} - {self.announcement.title}'


class Favorite(models.Model):
    """用户收藏"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='用户', related_name='favorites')
    announcement = models.ForeignKey(
        'announcements.Announcement',
        on_delete=models.CASCADE,
        verbose_name='公告',
        related_name='favorited_by'
    )
    note = models.CharField(max_length=200, null=True, blank=True, verbose_name='备注')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='收藏时间')

    class Meta:
        db_table = 'tb_favorite'
        verbose_name = '收藏'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
        unique_together = [('user', 'announcement')]  # 同一用户不能重复收藏
        indexes = [
            models.Index(fields=['user', '-created_at']),
        ]

    def __str__(self):
        return f'{self.user.username} 收藏了 {self.announcement.title}'
