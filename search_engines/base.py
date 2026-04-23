# 搜索引擎基类定义

from dataclasses import dataclass, field
from typing import List, Optional
from abc import ABC, abstractmethod


@dataclass
class SearchResult:
    """搜索结果数据类

    Phase 1 扩展：添加引擎追踪字段，支持多引擎融合场景下的来源追踪。
    """

    title: str
    url: str
    snippet: str
    source: Optional[str] = None
    publish_date: Optional[str] = None
    author: Optional[str] = None
    rank: int = 0
    relevance_score: float = 0.0

    # Phase 1 新增：引擎追踪字段
    engine_name: Optional[str] = None  # 结果来源引擎 (duckduckgo / google / bing)
    query_used: Optional[str] = None   # 生成该结果的查询词
    search_type: Optional[str] = None  # 搜索类型 (web / news)

    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            "title": self.title,
            "url": self.url,
            "snippet": self.snippet,
            "source": self.source,
            "publish_date": self.publish_date,
            "author": self.author,
            "rank": self.rank,
            "relevance_score": self.relevance_score,
            "engine_name": self.engine_name,
            "query_used": self.query_used,
            "search_type": self.search_type,
        }


class BaseSearchEngine(ABC):
    """搜索引擎基类

    所有搜索引擎实现必须继承此类并实现 search 方法。
    """

    def __init__(
        self,
        max_results: int = 10,
        timeout: int = 30,
        **kwargs,
    ):
        """初始化搜索引擎

        Args:
            max_results: 最大返回结果数
            timeout: 请求超时时间（秒）
            **kwargs: 其他引擎特定参数
        """
        self.max_results = max_results
        self.timeout = timeout
        self.config = kwargs

    @abstractmethod
    def search(self, query: str, **kwargs) -> List[SearchResult]:
        """执行搜索

        Args:
            query: 搜索查询
            **kwargs: 搜索参数

        Returns:
            搜索结果列表
        """
        pass

    def search_multiple(self, queries: List[str], **kwargs) -> List[SearchResult]:
        """执行多个查询并合并结果

        Args:
            queries: 查询列表
            **kwargs: 搜索参数

        Returns:
            合并后的搜索结果列表
        """
        all_results = []
        seen_urls = set()

        for i, query in enumerate(queries):
            results = self.search(query, **kwargs)
            for result in results:
                if result.url not in seen_urls:
                    seen_urls.add(result.url)
                    all_results.append(result)

        return all_results[: self.max_results]

    def apply_operators(
        self,
        query: str,
        site: Optional[str] = None,
        exclude_sites: Optional[List[str]] = None,
        filetype: Optional[str] = None,
        exact_match: bool = False,
        time_range: Optional[str] = None,
    ) -> str:
        """应用搜索运算符

        Args:
            query: 原始查询
            site: 站点限定 (site:xxx)
            exclude_sites: 排除站点列表 (-site:xxx)
            filetype: 文件类型限定 (filetype:xxx)
            exact_match: 是否精确匹配
            time_range: 时间范围

        Returns:
            处理后的查询字符串
        """
        processed = query

        # 精确匹配
        if exact_match:
            processed = f'"{processed}"'

        # 站点限定
        if site:
            processed = f"site:{site} {processed}"

        # 排除站点
        if exclude_sites:
            for ex_site in exclude_sites:
                processed = f"{processed} -site:{ex_site}"

        # 文件类型
        if filetype:
            processed = f"{processed} filetype:{filetype}"

        return processed

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(max_results={self.max_results})"