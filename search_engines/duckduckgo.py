# DuckDuckGo 搜索引擎实现
# 免费、无需 API Key

import logging
import os
import time
from typing import List, Optional

from .base import BaseSearchEngine, SearchResult

logger = logging.getLogger(__name__)


class DuckDuckGoEngine(BaseSearchEngine):
    """DuckDuckGo 搜索引擎

    使用 ddgs/duckduckgo_search 库进行搜索，免费且无需 API Key。

    特点:
    - 完全免费
    - 无需 API Key
    - 支持多种搜索类型（文本、新闻、图片）
    - 有请求频率限制
    - 支持代理配置

    安装:
        pip install ddgs 或 pip install duckduckgo_search

    代理配置:
        通过环境变量 HTTP_PROXY/HTTPS_PROXY 设置，或通过 proxy 参数传入
        例如: proxy="http://127.0.0.1:7890"
    """

    def __init__(
        self,
        max_results: int = 10,
        timeout: int = 30,
        region: str = "wt-wt",  # 全球，避免地区限制
        safesearch: str = "moderate",
        retries: int = 3,
        proxy: Optional[str] = None,
        **kwargs,
    ):
        """初始化 DuckDuckGo 搜索引擎

        Args:
            max_results: 最大返回结果数
            timeout: 请求超时时间
            region: 地区设置 (wt-wt: 全球, cn-zh: 中国, us-en: 美国)
            safesearch: 安全搜索级别 (on, moderate, off)
            retries: 重试次数
            proxy: 代理地址 (如 http://127.0.0.1:7890)
                   也可通过环境变量 HTTP_PROXY/HTTPS_PROXY 设置
        """
        super().__init__(max_results, timeout, **kwargs)
        self.region = region
        self.safesearch = safesearch
        self.retries = retries
        # 从参数或环境变量获取代理
        self.proxy = proxy or os.getenv("HTTP_PROXY") or os.getenv("HTTPS_PROXY")

    def _get_ddgs(self):
        """获取 DDGS 实例，支持代理配置"""
        try:
            from ddgs import DDGS
            # ddgs 库支持 proxy 参数
            return DDGS(proxy=self.proxy, timeout=self.timeout)
        except ImportError:
            try:
                from duckduckgo_search import DDGS
                return DDGS(timeout=self.timeout, proxy=self.proxy)
            except ImportError:
                raise ImportError(
                    "请安装搜索引擎库: pip install ddgs 或 pip install duckduckgo_search"
                )

    def search(
        self,
        query: str,
        max_results: Optional[int] = None,
        time_range: Optional[str] = None,
        **kwargs,
    ) -> List[SearchResult]:
        """执行 DuckDuckGo 搜索

        Args:
            query: 搜索查询
            max_results: 本次搜索最大结果数（覆盖默认值）
            time_range: 时间范围 (day, week, month, year)
            **kwargs: 额外参数

        Returns:
            搜索结果列表
        """
        max_results = max_results or self.max_results
        results = []

        for attempt in range(self.retries):
            try:
                ddgs = self._get_ddgs()

                # 新版 ddgs 库使用 query 参数
                # 执行搜索
                ddg_results = list(ddgs.text(
                    query=query,
                    max_results=max_results,
                    safesearch=self.safesearch,
                    region=self.region,
                    timelimit=time_range if time_range else None,
                ))

                # 转换结果（Phase 1: 填充 engine_name 和 query_used）
                for i, item in enumerate(ddg_results):
                    result = SearchResult(
                        title=item.get("title", ""),
                        url=item.get("href", "") or item.get("url", ""),
                        snippet=item.get("body", "") or item.get("snippet", ""),
                        source=self._extract_domain(item.get("href", "") or item.get("url", "")),
                        publish_date=item.get("published", "") or item.get("date", ""),
                        rank=i + 1,
                        engine_name="duckduckgo",  # Phase 1 新增
                        query_used=query,          # Phase 1 新增
                        search_type="web",         # Phase 1 新增
                    )
                    results.append(result)

                # 成功获取结果，跳出重试循环
                if results:
                    break

            except Exception as e:
                logger.warning(f"DuckDuckGo 搜索尝试 {attempt + 1} 失败: {e}")
                if attempt < self.retries - 1:
                    time.sleep(2 ** attempt)  # 指数退避
                else:
                    logger.error(f"DuckDuckGo 搜索最终失败: {e}")
                    # 返回空结果而不是抛出异常
                    return []

        return results

    def search_news(
        self,
        query: str,
        max_results: Optional[int] = None,
        time_range: Optional[str] = None,
    ) -> List[SearchResult]:
        """搜索新闻

        Args:
            query: 搜索查询
            max_results: 最大结果数
            time_range: 时间范围

        Returns:
            新闻搜索结果
        """
        max_results = max_results or self.max_results
        results = []

        for attempt in range(self.retries):
            try:
                ddgs = self._get_ddgs()  # 复用已有的代理配置

                search_params = {
                    "query": query,
                    "max_results": max_results,
                    "safesearch": self.safesearch,
                    "region": self.region,
                }

                if time_range:
                    search_params["timelimit"] = time_range

                ddg_results = list(ddgs.news(**search_params))

                for i, item in enumerate(ddg_results):
                    result = SearchResult(
                        title=item.get("title", ""),
                        url=item.get("url", ""),
                        snippet=item.get("body", ""),
                        source=item.get("source", ""),
                        publish_date=item.get("date", ""),
                        rank=i + 1,
                        engine_name="duckduckgo",
                        query_used=query,
                        search_type="news",
                    )
                    results.append(result)

                # 成功获取结果，跳出重试循环
                if results:
                    break

            except Exception as e:
                logger.warning(f"DuckDuckGo 新闻搜索尝试 {attempt + 1} 失败: {e}")
                if attempt < self.retries - 1:
                    time.sleep(2 ** attempt)  # 指数退避
                else:
                    logger.error(f"DuckDuckGo 新闻搜索最终失败: {e}")
                    return []

        return results

    def _extract_domain(self, url: str) -> str:
        """从 URL 提取域名"""
        if not url:
            return ""
        try:
            from urllib.parse import urlparse

            parsed = urlparse(url)
            return parsed.netloc
        except Exception:
            return ""


# 使用示例
if __name__ == "__main__":
    engine = DuckDuckGoEngine(max_results=5)
    results = engine.search("Python asyncio 教程")
    for r in results:
        print(f"[{r.rank}] {r.title}")
        print(f"    URL: {r.url}")
        print(f"    摘要: {r.snippet[:100]}...")
        print()