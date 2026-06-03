"""
公告模块 - Admin管理后台
"""

from django.contrib import admin
from .models import Announcement


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'title', 'source', 'region', 'procurement_type',
        'budget_amount', 'publish_time', 'llm_parsed', 'view_count'
    ]
    list_filter = ['source', 'region', 'procurement_type', 'llm_parsed', 'publish_time']
    search_fields = ['title', 'content']
    readonly_fields = ['created_at', 'updated_at', 'view_count', 'llm_parse_time']
    date_hierarchy = 'publish_time'
    
    fieldsets = (
        ('基本信息', {
            'fields': ('title', 'url', 'source', 'region', 'publish_time', 'content')
        }),
        ('结构化信息', {
            'fields': (
                'procurement_type', 'budget_amount', 'qualification',
                'bidding_deadline', 'contact_person', 'contact_phone', 'contact_email'
            )
        }),
        ('系统信息', {
            'fields': ('llm_parsed', 'llm_parse_time', 'view_count', 'is_deleted', 'created_at', 'updated_at')
        }),
    )
    
    actions = ['mark_as_parsed', 'mark_as_not_parsed']
    
    def mark_as_parsed(self, request, queryset):
        """批量标记为已解析"""
        queryset.update(llm_parsed=True)
        self.message_user(request, f'已标记 {queryset.count()} 条公告为已解析')
    mark_as_parsed.short_description = '标记为已LLM解析'
    
    def mark_as_not_parsed(self, request, queryset):
        """批量标记为未解析"""
        queryset.update(llm_parsed=False)
        self.message_user(request, f'已标记 {queryset.count()} 条公告为未解析')
    mark_as_not_parsed.short_description = '标记为未LLM解析'
