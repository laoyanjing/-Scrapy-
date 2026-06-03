"""
公告模块 - 视图
"""
from apps.users.authentication import CsrfExemptSessionAuthentication
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.db.models import Q, Count, Sum, Avg
from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from datetime import timedelta
import requests
import json
import logging

from .models import Announcement, AlertRule, AlertRecord
from .serializers import (
    AnnouncementListSerializer,
    AnnouncementDetailSerializer,
    AnnouncementCreateSerializer,
    AnnouncementSearchSerializer,
    AlertRuleSerializer,
    AlertRecordSerializer,
)

logger = logging.getLogger(__name__)


class AnnouncementViewSet(viewsets.ModelViewSet):
    """公告视图集"""

    queryset = Announcement.objects.filter(is_deleted=False)
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    search_fields = ['title', 'content']
    ordering_fields = ['publish_time', 'budget_amount', 'view_count', 'created_at']
    ordering = ['-publish_time']

    def get_serializer_class(self):
        if self.action == 'list':
            return AnnouncementListSerializer
        elif self.action == 'create':
            return AnnouncementCreateSerializer
        return AnnouncementDetailSerializer

    def get_queryset(self):
        queryset = super().get_queryset()

        region = self.request.query_params.get('region')
        if region:
            queryset = queryset.filter(region=region)

        procurement_type = self.request.query_params.get('procurement_type')
        if procurement_type:
            queryset = queryset.filter(procurement_type=procurement_type)

        min_budget = self.request.query_params.get('min_budget')
        if min_budget:
            queryset = queryset.filter(budget_amount__gte=min_budget)

        max_budget = self.request.query_params.get('max_budget')
        if max_budget:
            queryset = queryset.filter(budget_amount__lte=max_budget)

        start_date = self.request.query_params.get('start_date')
        if start_date:
            queryset = queryset.filter(publish_time__gte=start_date)

        end_date = self.request.query_params.get('end_date')
        if end_date:
            queryset = queryset.filter(publish_time__lte=end_date)

        only_active = self.request.query_params.get('only_active')
        if only_active == 'true':
            queryset = queryset.filter(bidding_deadline__gte=timezone.now())

        return queryset

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.increment_view_count()
        serializer = self.get_serializer(instance)
        return Response(serializer.data)

    @action(detail=False, methods=['post'])
    def search(self, request):
        serializer = AnnouncementSearchSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        queryset = self.get_queryset()

        keyword = serializer.validated_data.get('keyword')
        if keyword:
            queryset = queryset.filter(Q(title__icontains=keyword) | Q(content__icontains=keyword))

        region = serializer.validated_data.get('region')
        if region:
            queryset = queryset.filter(region=region)

        procurement_type = serializer.validated_data.get('procurement_type')
        if procurement_type:
            queryset = queryset.filter(procurement_type=procurement_type)

        min_budget = serializer.validated_data.get('min_budget')
        if min_budget:
            queryset = queryset.filter(budget_amount__gte=min_budget)

        max_budget = serializer.validated_data.get('max_budget')
        if max_budget:
            queryset = queryset.filter(budget_amount__lte=max_budget)

        start_date = serializer.validated_data.get('start_date')
        if start_date:
            queryset = queryset.filter(publish_time__date__gte=start_date)

        end_date = serializer.validated_data.get('end_date')
        if end_date:
            queryset = queryset.filter(publish_time__date__lte=end_date)

        only_active = serializer.validated_data.get('only_active')
        if only_active:
            queryset = queryset.filter(bidding_deadline__gte=timezone.now())

        ordering = serializer.validated_data.get('ordering', '-publish_time')
        queryset = queryset.order_by(ordering)

        page = self.paginate_queryset(queryset)
        if page is not None:
            result_serializer = AnnouncementListSerializer(page, many=True)
            return self.get_paginated_response(result_serializer.data)

        result_serializer = AnnouncementListSerializer(queryset, many=True)
        return Response(result_serializer.data)

    @action(detail=False, methods=['get'])
    def statistics(self, request):
        queryset = self.get_queryset()

        total_count = queryset.count()
        total_budget = queryset.aggregate(Sum('budget_amount'))['budget_amount__sum'] or 0
        avg_budget = queryset.aggregate(Avg('budget_amount'))['budget_amount__avg'] or 0

        # 今日新增
        today = timezone.now().date()
        today_count = queryset.filter(publish_time__date=today).count()

        type_distribution = list(queryset.values('procurement_type').annotate(
            count=Count('id'), total_budget=Sum('budget_amount')
        ).order_by('-count'))

        region_distribution = list(queryset.values('region').annotate(
            count=Count('id'), total_budget=Sum('budget_amount')
        ).order_by('-count')[:10])

        budget_ranges = [
            {'range': '0-50万', 'min': 0, 'max': 50},
            {'range': '50-100万', 'min': 50, 'max': 100},
            {'range': '100-500万', 'min': 100, 'max': 500},
            {'range': '500-1000万', 'min': 500, 'max': 1000},
            {'range': '1000万以上', 'min': 1000, 'max': None},
        ]
        budget_distribution = []
        for br in budget_ranges:
            q = queryset.filter(budget_amount__gte=br['min'])
            if br['max']:
                q = q.filter(budget_amount__lt=br['max'])
            budget_distribution.append({'range': br['range'], 'count': q.count()})

        # 近30天趋势
        daily_trend = []
        for i in range(29, -1, -1):
            date = today - timedelta(days=i)
            count = queryset.filter(publish_time__date=date).count()
            daily_trend.append({'date': date.strftime('%Y-%m-%d'), 'count': count})

        return Response({
            'total_count': total_count,
            'total_budget': round(float(total_budget), 2),
            'avg_budget': round(float(avg_budget), 2),
            'today_count': today_count,
            'type_distribution': type_distribution,
            'region_distribution': region_distribution,
            'budget_distribution': budget_distribution,
            'daily_trend': daily_trend,
        })

    @action(detail=True, methods=['post'])
    def parse_with_llm(self, request, pk=None):
        """调用GLM-4-Flash解析公告"""
        from django.conf import settings
        announcement = self.get_object()

        if announcement.llm_parsed:
            return Response({
                'message': '该公告已完成LLM解析',
                'data': {
                    'procurement_type': announcement.procurement_type,
                    'budget_amount': str(announcement.budget_amount) if announcement.budget_amount else None,
                    'qualification': announcement.qualification,
                    'bidding_deadline': str(announcement.bidding_deadline) if announcement.bidding_deadline else None,
                    'contact_person': announcement.contact_person,
                    'contact_phone': announcement.contact_phone,
                    'contact_email': announcement.contact_email,
                }
            })

        # 调用智谱AI
        api_key = getattr(settings, 'ZHIPU_API_KEY', '')
        if not api_key:
            return Response({'error': '未配置API Key'}, status=400)

        prompt = """你是一个专业的政府采购公告信息提取助手。
请从以下政府采购公告文本中提取关键信息，以JSON格式返回，不要包含任何其他文字。

需要提取的字段：
- procurement_type: 采购类别，只能是"货物"、"服务"或"工程"之一，无法判断则返回null
- budget_amount: 预算金额，统一换算为万元的数值，无则返回null
- qualification: 资质要求描述，无则返回null
- bidding_deadline: 投标截止时间，格式YYYY-MM-DD HH:MM:SS，无则返回null
- contact_person: 联系人姓名，无则返回null
- contact_phone: 联系电话，无则返回null
- contact_email: 联系邮箱，无则返回null

公告内容：
"""
        content = (announcement.title + '\n' + (announcement.content or ''))[:3000]

        try:
            resp = requests.post(
                'https://open.bigmodel.cn/api/paas/v4/chat/completions',
                headers={
                    'Content-Type': 'application/json',
                    'Authorization': f'Bearer {api_key}',
                },
                json={
                    'model': 'glm-4-flash',
                    'messages': [
                        {'role': 'system', 'content': '你是信息提取助手，只返回JSON，不返回其他内容。'},
                        {'role': 'user', 'content': prompt + content}
                    ],
                    'temperature': 0.1,
                    'max_tokens': 1000,
                },
                timeout=30
            )
            result = resp.json()
            text = result['choices'][0]['message']['content'].strip()
            # 去除可能的markdown代码块
            text = text.replace('```json', '').replace('```', '').strip()
            parsed = json.loads(text)

            # 更新数据库
            if parsed.get('procurement_type') in ['货物', '服务', '工程']:
                announcement.procurement_type = parsed['procurement_type']
            if parsed.get('budget_amount'):
                try:
                    announcement.budget_amount = float(parsed['budget_amount'])
                except:
                    pass
            if parsed.get('qualification'):
                announcement.qualification = parsed['qualification']
            if parsed.get('contact_person'):
                announcement.contact_person = parsed['contact_person']
            if parsed.get('contact_phone'):
                announcement.contact_phone = parsed['contact_phone']
            if parsed.get('contact_email'):
                announcement.contact_email = parsed['contact_email']
            if parsed.get('bidding_deadline'):
                try:
                    from datetime import datetime
                    announcement.bidding_deadline = datetime.strptime(
                        parsed['bidding_deadline'], '%Y-%m-%d %H:%M:%S'
                    )
                except:
                    pass

            announcement.mark_as_parsed()

            return Response({
                'message': '解析成功',
                'data': parsed
            })

        except Exception as e:
            logger.error(f'LLM解析失败: {e}')
            return Response({'error': f'解析失败: {str(e)}'}, status=500)

    @action(detail=False, methods=['get'])
    def hot_announcements(self, request):
        limit = int(request.query_params.get('limit', 10))
        queryset = self.get_queryset().order_by('-view_count')[:limit]
        return Response(AnnouncementListSerializer(queryset, many=True).data)

    @action(detail=False, methods=['get'])
    def latest_announcements(self, request):
        limit = int(request.query_params.get('limit', 10))
        queryset = self.get_queryset().order_by('-publish_time')[:limit]
        return Response(AnnouncementListSerializer(queryset, many=True).data)

    @action(detail=False, methods=['get'])
    def high_value_announcements(self, request):
        limit = int(request.query_params.get('limit', 10))
        queryset = self.get_queryset().filter(budget_amount__isnull=False).order_by('-budget_amount')[:limit]
        return Response(AnnouncementListSerializer(queryset, many=True).data)


class AlertRuleViewSet(viewsets.ModelViewSet):
    """预警规则视图集"""
    authentication_classes = [CsrfExemptSessionAuthentication]
    serializer_class = AlertRuleSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return AlertRule.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=False, methods=['post'])
    def check_new(self, request):
        """手动触发预警检查（检查最近100条公告）"""
        rules = AlertRule.objects.filter(user=request.user, is_active=True)
        recent = Announcement.objects.filter(is_deleted=False).order_by('-publish_time')[:100]
        created = 0
        for rule in rules:
            for ann in recent:
                if rule.match(ann):
                    _, is_new = AlertRecord.objects.get_or_create(
                        rule=rule,
                        announcement=ann,
                        defaults={'match_reason': f'匹配规则：{rule.name}'}
                    )
                    if is_new:
                        created += 1
                        rule.trigger_count += 1
            rule.save(update_fields=['trigger_count'])
        return Response({'message': f'检查完成，新增 {created} 条预警记录'})


class AlertRecordViewSet(viewsets.ModelViewSet):
    """预警记录视图集"""
    serializer_class = AlertRecordSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return AlertRecord.objects.filter(rule__user=self.request.user).select_related('rule', 'announcement')

    @action(detail=False, methods=['post'])
    def mark_all_read(self, request):
        AlertRecord.objects.filter(rule__user=request.user, is_read=False).update(is_read=True)
        return Response({'message': '已全部标记为已读'})
