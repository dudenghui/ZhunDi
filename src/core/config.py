import os
from typing import Dict, Any

# MySQL数据库配置
MYSQL_CONFIG: Dict[str, Any] = {
    'host': os.getenv('MYSQL_HOST', 'localhost'),
    'port': int(os.getenv('MYSQL_PORT', '3304')),
    'user': os.getenv('MYSQL_USER', 'root'),
    'password': os.getenv('MYSQL_PASSWORD', 'Cetc54@123456'),
    'database': os.getenv('MYSQL_DATABASE', 'education_news'),
    'charset': 'utf8mb4'
}

# API配置
API_CONFIG: Dict[str, Any] = {
    'openai_api_key': os.getenv('OPENAI_API_KEY', 'sk-deb62e7162f740ba93e2f2f6c1976d58'),
    'openai_base_url': os.getenv('OPENAI_BASE_URL', 'https://dashscope.aliyuncs.com/compatible-mode/v1'),
    'openai_model': os.getenv('OPENAI_MODEL', 'qwen-flash')
}