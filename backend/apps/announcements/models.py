"""
公告模块 - 数据模型
"""

from django.db import models
from django.utils import timezone


class Announcement(models.Model):
    """政府采购公告模型"""

    PROCUREMENT_TYPE_CHOICES = [
        ('货物', '货物'),
        ('服务', '服务'),
        ('工程', '工程'),
    ]

    # 基本信息
    title = models.CharField(max_length=500, verbose_name='公告标题')
    url = models.CharField(max_length=500, unique=True, verbose_name='公告链接')
    source = models.CharField(max_length=100, verbose_name='来源网站')
    region = models.CharField(max_length=50, default='广东省', verbose_name='所属地区', db_index=True)
    publish_time = models.DateTimeField(verbose_name='发布时间', db_index=True)
    content = models.TextField(verbose_name='公告内容')

    # LLM提取的结构化字段
    procurement_type = models.CharField(
        max_length=20, choices=PROCUREMENT_TYPE_CHOICES,
        null=True, blank=True, verbose_name='采购类别', db_index=True
    )
    budget_amount = models.DecimalField(
        max_digits=15, decimal_places=2,
        null=True, blank=True, verbose_name='预算金额（万元）', db_index=True
    )
    qualification = models.TextField(null=True, blank=True, verbose_name='资质要求')
    bidding_deadline = models.DateTimeField(null=True, blank=True, verbose_name='投标截止时间', db_index=True)
    contact_person = models.CharField(max_length=100, null=True, blank=True, verbose_name='联系人')
    contact_phone = models.CharField(max_length=50, null=True, blank=True, verbose_name='联系电话')
    contact_email = models.EmailField(null=True, blank=True, verbose_name='联系邮箱')

    # 系统字段
    llm_parsed = models.BooleanField(default=False, verbose_name='是否已LLM解析', db_index=True)
    llm_parse_time = models.DateTimeField(null=True, blank=True, verbose_name='LLM解析时间')
    view_count = models.IntegerField(default=0, verbose_name='浏览次数')
    is_deleted = models.BooleanField(default=False, verbose_name='是否删除')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间', db_index=True)
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'tb_announcement'
        verbose_name = '政府采购公告'
        verbose_name_plural = verbose_name
        ordering = ['-publish_time']
        indexes = [
            models.Index(fields=['region', '-publish_time']),
            models.Index(fields=['procurement_type', 'budget_amount']),
        ]

    def __str__(self):
        return self.title

    def increment_view_count(self):
        self.view_count += 1
        self.save(update_fields=['view_count'])

    def mark_as_parsed(self):
        self.llm_parsed = True
        self.llm_parse_time = timezone.now()
        self.save(update_fields=['llm_parsed', 'llm_parse_time'])

    @property
    def is_bidding_active(self):
        if not self.bidding_deadline:
            return None
        return timezone.now() < self.bidding_deadline

    @property
    def days_until_deadline(self):
        if not self.bidding_deadline:
            return None
        delta = self.bidding_deadline - timezone.now()
        return delta.days if delta.days > 0 else 0


class AlertRule(models.Model):
    """商机预警规则"""
    user = models.ForeignKey(
        'users.User', on_delete=models.CASCADE,
        verbose_name='用户', related_name='alert_rules'
    )
    name = models.CharField(max_length=100, verbose_name='规则名称')
    keywords = models.JSONField(default=list, verbose_name='关键词列表')
    regions = models.JSONField(default=list, verbose_name='关注地区')
    procurement_types = models.JSONField(default=list, verbose_name='采购类别')
    min_budget = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True, verbose_name='最小预算（万元）')
    max_budget = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True, verbose_name='最大预算（万元）')
    is_active = models.BooleanField(default=True, verbose_name='是否启用')
    trigger_count = models.IntegerField(default=0, verbose_name='触发次数')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'tb_alert_rule'
        verbose_name = '预警规则'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.username} - {self.name}'

    def match(self, announcement):
        """检查公告是否匹配该规则"""
        # 关键词匹配（任一匹配即可）
        if self.keywords:
            matched = any(kw in announcement.title or kw in (announcement.content or '')
                         for kw in self.keywords)
            if not matched:
                return False

        # 地区匹配
        if self.regions and announcement.region not in self.regions:
            return False

        # 采购类别匹配
        if self.procurement_types and announcement.procurement_type not in self.procurement_types:
            return False

        # 预算范围匹配
        if announcement.budget_amount:
            if self.min_budget and announcement.budget_amount < self.min_budget:
                return False
            if self.max_budget and announcement.budget_amount > self.max_budget:
                return False

        return True


class AlertRecord(models.Model):
    """预警触发记录"""
    rule = models.ForeignKey(AlertRule, on_delete=models.CASCADE, verbose_name='触发规则', related_name='records')
    announcement = models.ForeignKey(Announcement, on_delete=models.CASCADE, verbose_name='匹配公告')
    match_reason = models.CharField(max_length=200, null=True, blank=True, verbose_name='匹配原因')
    is_read = models.BooleanField(default=False, verbose_name='是否已读')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='触发时间')

    class Meta:
        db_table = 'tb_alert_record'
        verbose_name = '预警记录'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
        unique_together = [('rule', 'announcement')]

    def __str__(self):
        return f'{self.rule.name} - {self.announcement.title}'
