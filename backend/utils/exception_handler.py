"""
自定义异常处理器
"""

from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status
import logging

logger = logging.getLogger(__name__)


def custom_exception_handler(exc, context):
    """
    自定义DRF异常处理器
    统一返回格式：
    {
        "error": "错误信息",
        "detail": "详细信息"  (可选)
    }
    """
    # 调用DRF默认的异常处理
    response = exception_handler(exc, context)
    
    if response is not None:
        # 统一错误响应格式
        custom_response_data = {
            'error': '请求处理失败',
        }
        
        # 获取详细错误信息
        if isinstance(response.data, dict):
            # 提取第一个错误信息
            for key, value in response.data.items():
                if isinstance(value, list):
                    custom_response_data['error'] = value[0] if value else str(exc)
                else:
                    custom_response_data['error'] = str(value)
                break
        elif isinstance(response.data, list):
            custom_response_data['error'] = response.data[0] if response.data else str(exc)
        else:
            custom_response_data['error'] = str(response.data)
        
        response.data = custom_response_data
        
        # 记录错误日志
        logger.warning(
            f'API错误 - {context["request"].method} {context["request"].path} - '
            f'{response.status_code} - {custom_response_data["error"]}'
        )
    else:
        # 处理未被DRF捕获的异常
        logger.error(f'服务器错误: {str(exc)}', exc_info=True)
        response = Response(
            {'error': '服务器内部错误，请联系管理员'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
    
    return response
