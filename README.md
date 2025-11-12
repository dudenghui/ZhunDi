# 教育资讯每日观察系统

这是一个基于大语言模型的教育资讯处理和分析系统，能够自动抓取微信公众号教育相关文章，进行智能分析、分类、评分，并生成每日教育观察报告。

## 📁 项目结构

```
.
├── src/                    # 源代码目录
│   ├── core/              # 核心模块
│   │   ├── config.py      # 配置文件
│   │   └── news_generator.py  # 新闻生成器
│   ├── models/            # 数据模型
│   │   └── article.py     # 文章数据模型
│   ├── processors/        # 处理器模块
│   │   └── article_processor.py  # 文章处理器
│   ├── scrapers/          # 爬虫模块
│   │   └── wechat_scraper.py     # 微信爬虫
│   ├── database/          # 数据库模块
│   │   └── mysql_saver.py        # MySQL保存器
│   ├── utils/             # 工具模块
│   │   ├── parsers.py     # 解析器
│   │   └── helpers.py     # 辅助函数
│   └── main.py            # 主程序入口
├── processed_articles/    # 处理后的文章存储目录
├── reports/               # 生成的教育资讯报告目录
├── tests/                 # 测试目录
│   ├── test_article_processor.py
│   ├── test_mysql_saver.py
│   ├── test_scoring.py
│   └── run_tests.py
├── db_config.py           # 数据库配置文件
├── pyproject.toml         # 项目依赖配置
└── README.md              # 项目说明文件
```

## 🚀 功能特性

1. **微信公众号文章抓取**：自动抓取指定教育类微信公众号的最新文章
2. **智能内容分析**：利用大语言模型对文章进行摘要生成和分类标记
3. **多维度评分**：基于时效性、重要性、分类价值等维度对文章进行评分
4. **去重与筛选**：智能去重并筛选最有价值的文章
5. **每日报告生成**：自动生成结构化的HTML格式每日教育观察报告
6. **数据持久化**：支持将处理后的文章保存到JSON文件和MySQL数据库

## 🛠️ 技术栈

- **编程语言**：Python 3.13+
- **AI框架**：LangChain 1.0
- **大语言模型**：通义千问（Qwen）
- **数据库**：MySQL
- **依赖管理**：Poetry

## 📦 安装依赖

```bash
poetry install
```

## ⚙️ 配置

1. **数据库配置**：在 `db_config.py` 文件中配置MySQL数据库连接信息
2. **API密钥**：设置环境变量 `OPENAI_API_KEY` 为您的通义千问API密钥

## ▶️ 运行程序

```bash
python src/main.py
```

## 🧪 测试

项目包含多个测试脚本，可用于测试各个模块的功能：

- `tests/test_scoring.py`：测试文章评分功能
- `tests/test_mysql_saver.py`：测试MySQL数据库保存功能
- `tests/test_article_processor.py`：测试文章处理器功能

### 运行所有测试

```bash
python tests/run_tests.py
```

### 运行单个测试

```bash
python tests/test_scoring.py
python tests/test_mysql_saver.py
python tests/test_article_processor.py
```

## 📝 工作流程

1. 从指定API获取微信公众号列表
2. 抓取各公众号的最新文章
3. 使用大语言模型分析文章内容，生成摘要和分类标签
4. 对文章进行多维度评分
5. 筛选感兴趣的文章并去重
6. 生成每日教育观察报告
7. 将处理结果保存到文件和数据库

## 📊 数据模型

文章数据包含以下字段：
- `title`：文章标题
- `content`：文章内容
- `summary`：文章摘要
- `label_1_class`：一级分类（国家级/省级/市级/校级）
- `label_1_area`：区域信息
- `label_2`：二级分类（小学/初中/高中/全学段）
- `label_3`：三级分类（升学/政策/招生/招聘/素质教育）
- `filtrate`：是否感兴趣
- `scoring`：评分信息

## 🔐 安全性

- API密钥通过环境变量配置，避免硬编码
- 数据库密码从配置文件读取
- 支持通过环境变量覆盖默认配置

## 🤝 贡献

欢迎提交Issue和Pull Request来改进这个项目。

## 📄 许可证

本项目采用MIT许可证。