from typing import Dict, Any, Optional
from dataclasses import dataclass, asdict
from datetime import datetime


@dataclass
class Article:
    """文章数据模型"""
    title: str = ""
    content: str = ""
    summary: str = ""
    label_1_class: str = ""
    label_1_area: str = ""
    label_2: str = ""
    label_3: str = ""
    published_time: str = ""
    url: str = ""
    source: str = ""
    filtrate: str = "不感兴趣"
    content_markdown: str = ""

    # 评分信息
    scoring: Optional[Dict[str, Any]] = None

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Article':
        """从字典创建文章对象"""
        return cls(**data)


@dataclass
class ArticleScore:
    """文章评分模型"""
    timeliness_score: int = 0
    importance_score: int = 0
    category_score: int = 0
    quality_score: int = 0
    authority_score: int = 0
    total_score: int = 0

    def to_dict(self) -> Dict[str, int]:
        """转换为字典"""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, int]) -> 'ArticleScore':
        """从字典创建评分对象"""
        return cls(**data)