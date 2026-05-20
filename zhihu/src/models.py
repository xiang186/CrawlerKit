from dataclasses import dataclass


@dataclass
class ArticleRecord:
    title: str
    author: str
    url: str
    heat: str = ""          # 热度，如 "550 万热度"
    answer_count: int = 0   # 回答数
    follower_count: int = 0 # 关注数
    publish_date: str = ""
