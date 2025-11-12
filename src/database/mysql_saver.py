import pymysql
from pymysql.err import OperationalError
from typing import List, Dict, Any
from src.core.config import MYSQL_CONFIG


class MySQLArticleSaver:
    """MySQL文章保存器"""

    def __init__(self, host=None, port=None, user=None, password=None, database=None):
        # 使用配置或传入的参数
        self.host = host or MYSQL_CONFIG['host']
        self.port = port or MYSQL_CONFIG['port']
        self.user = user or MYSQL_CONFIG['user']
        self.password = password or MYSQL_CONFIG['password']
        self.database = database or MYSQL_CONFIG['database']
        self.connection = None

    def connect(self):
        """连接到MySQL数据库"""
        try:
            self.connection = pymysql.connect(
                host=self.host,
                port=self.port,
                user=self.user,
                password=self.password,
                database=self.database,
                charset='utf8mb4',
                cursorclass=pymysql.cursors.DictCursor
            )
            print(f"成功连接到MySQL数据库: {self.database}")
            return True
        except OperationalError as e:
            print(f"连接MySQL数据库失败: {e}")
            return False

    def create_table(self):
        """创建文章表"""
        if not self.connection:
            print("数据库未连接")
            return False

        try:
            with self.connection.cursor() as cursor:
                # 创建文章表
                create_table_sql = """
                CREATE TABLE IF NOT EXISTS articles (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    title VARCHAR(255) NOT NULL,
                    content LONGTEXT,
                    summary TEXT,
                    label_1_class VARCHAR(50),
                    label_1_area VARCHAR(100),
                    label_2 VARCHAR(50),
                    label_3 VARCHAR(50),
                    published_time DATETIME,
                    url VARCHAR(500),
                    source VARCHAR(100),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                    UNIQUE KEY unique_title (title)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                """
                cursor.execute(create_table_sql)
                self.connection.commit()
                print("文章表创建成功或已存在")
                return True
        except Exception as e:
            print(f"创建文章表失败: {e}")
            return False

    def save_article(self, article: Dict) -> bool:
        """保存单篇文章到数据库"""
        if not self.connection:
            print("数据库未连接")
            return False

        try:
            with self.connection.cursor() as cursor:
                # 插入或更新文章
                insert_sql = """
                INSERT INTO articles
                (title, content, summary, label_1_class, label_1_area, label_2, label_3, published_time, url, source)
                VALUES
                (%(title)s, %(content)s, %(summary)s, %(label_1_class)s, %(label_1_area)s, %(label_2)s, %(label_3)s, %(published_time)s, %(url)s, %(source)s)
                ON DUPLICATE KEY UPDATE
                content=VALUES(content),
                summary=VALUES(summary),
                label_1_class=VALUES(label_1_class),
                label_1_area=VALUES(label_1_area),
                label_2=VALUES(label_2),
                label_3=VALUES(label_3),
                published_time=VALUES(published_time),
                url=VALUES(url),
                source=VALUES(source),
                updated_at=CURRENT_TIMESTAMP
                """

                # 准备数据
                article_data = {
                    'title': article.get('title', ''),
                    'content': article.get('content', ''),
                    'summary': article.get('summary', ''),
                    'label_1_class': article.get('label_1_class', ''),
                    'label_1_area': article.get('label_1_area', ''),
                    'label_2': article.get('label_2', ''),
                    'label_3': article.get('label_3', ''),
                    'published_time': article.get('created', ''),
                    'url': article.get('link', ''),
                    'source': article.get('biz_name', '')
                }

                cursor.execute(insert_sql, article_data)
                self.connection.commit()
                print(f"文章保存成功: {article.get('title', '')}")
                return True
        except Exception as e:
            print(f"保存文章失败: {e}")
            return False

    def save_articles(self, articles: List[Dict]) -> int:
        """批量保存文章到数据库"""
        if not self.connection:
            print("数据库未连接")
            return 0

        success_count = 0
        for article in articles:
            if self.save_article(article):
                success_count += 1

        print(f"批量保存完成，成功保存 {success_count}/{len(articles)} 篇文章")
        return success_count

    def close(self):
        """关闭数据库连接"""
        if self.connection:
            self.connection.close()
            print("数据库连接已关闭")