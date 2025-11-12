import json
from typing import Dict, Any
from langchain_core.output_parsers import JsonOutputParser


class CustomJSONOutputParser(JsonOutputParser):
    """自定义JSON输出解析器"""

    def parse(self, text: str) -> Dict[str, Any]:
        try:
            # 清理文本，提取JSON部分
            text = text.strip()
            if "```json" in text:
                text = text.split("```json")[1].split("```")[0]
            elif "```" in text:
                text = text.split("```")[1].split("```")[0]

            return json.loads(text)
        except json.JSONDecodeError as e:
            print(f"JSON解析错误: {e}")
            print(f"原始文本: {text}")
            return {
                "summary": "",
                "label_1_class": "未知级别",
                "label_1_area": "未知区域",
                "label_2": "未知学段",
                "label_3": "未知场景",
                "filtrate": "不感兴趣"
            }