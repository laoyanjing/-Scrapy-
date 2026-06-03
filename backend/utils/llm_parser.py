"""
LLM解析工具 - 智谱AI集成
"""

import json
import re
from datetime import datetime
from zhipuai import ZhipuAI
from django.conf import settings
import logging

logger = logging.getLogger(__name__)


class LLMParser:
    """LLM解析器"""
    
    def __init__(self):
        """初始化智谱AI客户端"""
        self.client = ZhipuAI(api_key=settings.ZHIPU_API_KEY)
        self.model = settings.ZHIPU_MODEL
    
    def parse_announcement_content(self, content):
        """
        解析公告内容，提取结构化信息
        
        Args:
            content: 公告文本内容
            
        Returns:
            dict: 提取的结构化数据
        """
        try:
            prompt = self._build_extraction_prompt(content)
            
            # 调用智谱AI API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "你是一个政府采购信息分析专家，擅长从公告文本中提取关键信息。"
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.1,  # 降低随机性，提高准确性
            )
            
            # 获取回复内容
            result_text = response.choices[0].message.content
            
            # 解析JSON结果
            parsed_data = self._parse_llm_response(result_text)
            
            # 数据验证和清洗
            validated_data = self._validate_and_clean(parsed_data)
            
            logger.info(f'LLM解析成功，提取字段: {list(validated_data.keys())}')
            return validated_data
            
        except Exception as e:
            logger.error(f'LLM解析失败: {str(e)}')
            return None
    
    def _build_extraction_prompt(self, content):
        """构建提取Prompt"""
        prompt = f"""
请从以下政府采购公告中提取关键信息，并以JSON格式返回。

公告内容：
{content[:2000]}  # 限制长度避免超过token限制

请提取以下字段（如果文本中没有明确说明，该字段值为null）：

1. procurement_type: 采购类别，必须是以下之一：["货物", "服务", "工程"]
2. budget_amount: 预算金额，提取数字并转换为万元（小数）
3. qualification: 资质要求（字符串，原文摘录关键部分）
4. bidding_deadline: 投标截止时间（格式：YYYY-MM-DD HH:MM:SS）
5. contact_person: 联系人姓名
6. contact_phone: 联系电话
7. contact_email: 联系邮箱

输出格式（严格的JSON，不要有任何多余内容）：
{{
    "procurement_type": "货物/服务/工程",
    "budget_amount": 123.45,
    "qualification": "具备...",
    "bidding_deadline": "2025-03-20 17:00:00",
    "contact_person": "张三",
    "contact_phone": "020-12345678",
    "contact_email": "example@gov.cn"
}}
"""
        return prompt
    
    def _parse_llm_response(self, response_text):
        """解析LLM返回的JSON"""
        try:
            # 尝试直接解析JSON
            return json.loads(response_text)
        except json.JSONDecodeError:
            # 如果失败，尝试提取JSON部分
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                try:
                    return json.loads(json_match.group())
                except:
                    pass
            
            logger.warning(f'无法解析LLM响应为JSON: {response_text}')
            return {}
    
    def _validate_and_clean(self, data):
        """验证和清洗数据"""
        validated = {}
        
        # 验证采购类别
        procurement_type = data.get('procurement_type')
        if procurement_type in ['货物', '服务', '工程']:
            validated['procurement_type'] = procurement_type
        
        # 验证预算金额
        budget = data.get('budget_amount')
        if budget is not None:
            try:
                validated['budget_amount'] = float(budget)
            except (ValueError, TypeError):
                pass
        
        # 验证投标截止时间
        deadline = data.get('bidding_deadline')
        if deadline:
            parsed_deadline = self._parse_datetime(deadline)
            if parsed_deadline:
                validated['bidding_deadline'] = parsed_deadline
        
        # 其他字段直接保留（如果非空）
        for field in ['qualification', 'contact_person', 'contact_phone', 'contact_email']:
            value = data.get(field)
            if value and str(value).strip():
                validated[field] = str(value).strip()
        
        return validated
    
    def _parse_datetime(self, datetime_str):
        """解析日期时间字符串"""
        formats = [
            '%Y-%m-%d %H:%M:%S',
            '%Y-%m-%d %H:%M',
            '%Y-%m-%d',
            '%Y年%m月%d日 %H:%M:%S',
            '%Y年%m月%d日 %H时%M分',
            '%Y年%m月%d日',
        ]
        
        for fmt in formats:
            try:
                dt = datetime.strptime(str(datetime_str).strip(), fmt)
                return dt.strftime('%Y-%m-%d %H:%M:%S')
            except ValueError:
                continue
        
        return None


# 全局解析器实例
_parser_instance = None

def get_llm_parser():
    """获取LLM解析器单例"""
    global _parser_instance
    if _parser_instance is None:
        _parser_instance = LLMParser()
    return _parser_instance


def parse_announcement_content(content):
    """
    便捷函数：解析公告内容
    
    Args:
        content: 公告文本内容
        
    Returns:
        dict: 提取的结构化数据
    """
    parser = get_llm_parser()
    return parser.parse_announcement_content(content)
