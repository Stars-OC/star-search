# Google Serper 搜索引擎实现
# 需要 API Key (https://serper.dev)

import logging
import os
from typing import List, Optional

from .base import BaseSearchEngine, SearchResult

logger = logging.getLogger(__name__)


class GoogleSerperEngine(BaseSearchEngine):
    """Google Serper 搜索引擎

    使用 Serper API 进行 Google 搜索。
    免费额度：每月 2500 次搜索。

    特点:
    - 返回 Google 搜索结果
    - 高质量、高相关性
    - 需要 API Key

    获取 API Key:
        1. 访问 https://serper.dev
        2. 注册账号
        3. 获取 API Key
        4. 设置环境变量: WEB_SEARCH_API_KEY

    安装:
        pip install requests
    """

    API_URL = "https://google.serper.dev/search"

    def __init__(
        self,
        max_results: int = 10,
        timeout: int = 30,
        api_key: Optional[str] = None,
        **kwargs,
    ):
        """初始化 Google Serper 搜索引擎

        Args:
            max_results: 最大返回结果数
            timeout: 请求超时时间
            api_key: Serper API Key（也可通过环境变量 WEB_SEARCH_API_KEY 设置）
        """
        super().__init__(max_results, timeout, **kwargs)
        self.api_key = api_key or os.getenv("WEB_SEARCH_API_KEY")

        if not self.api_key:
            logger.warning(
                "未设置 Serper API Key。"
                "请通过参数 api_key 或环境变量 WEB_SEARCH_API_KEY 设置。"
            )

    def search(
        self,
        query: str,
        max_results: Optional[int] = None,
        time_range: Optional[str] = None,
        **kwargs,
    ) -> List[SearchResult]:
        """执行 Google 搜索

        Args:
            query: 搜索查询
            max_results: 本次搜索最大结果数
            time_range: 时间范围 (day / week / month / year)
            **kwargs: 额外参数

        Returns:
            搜索结果列表
        """
        if not self.api_key:
            raise ValueError(
                "Serper API Key 未设置。"
                "请通过参数 api_key 或环境变量 WEB_SEARCH_API_KEY 设置。"
            )

        try:
            import requests
        except ImportError:
            raise ImportError("请安装 requests: pip install requests")

        max_results = max_results or self.max_results
        results = []

        try:
            headers = {
                "X-API-KEY": self.api_key,
                "Content-Type": "application/json",
            }

            payload = {
                "q": query,
                "num": max_results,
            }

            # Phase 2: 支持 time_range 参数
            # Serper API 使用 tbs 参数进行时间过滤
            if time_range:
                tbs_mapping = {
                    "day": "qdr:d",
                    "week": "qdr:w",
                    "month": "qdr:m",
                    "year": "qdr:y",
                }
                if time_range.lower() in tbs_mapping:
                    payload["tbs"] = tbs_mapping[time_range.lower()]

            response = requests.post(
                self.API_URL,
                headers=headers,
                json=payload,
                timeout=self.timeout,
            )
            response.raise_for_status()
            data = response.json()

            # 解析有机搜索结果（Phase 1: 填充 engine_name 和 query_used）
            organic = data.get("organic", [])
            for i, item in enumerate(organic):
                result = SearchResult(
                    title=item.get("title", ""),
                    url=item.get("link", ""),
                    snippet=item.get("snippet", ""),
                    source=item.get("displayedLink", ""),
                    rank=i + 1,
                    engine_name="google",      # Phase 1 新增
                    query_used=query,          # Phase 1 新增
                    search_type="web",         # Phase 1 新增
                )
                results.append(result)

        except Exception as e:
            logger.error(f"Google Serper 搜索失败: {e}")
            raise

        return results

    def search_news(
        self,
        query: str,
        max_results: Optional[int] = None,
    ) -> List[SearchResult]:
        """搜索新闻

        Args:
            query: 搜索查询
            max_results: 最大结果数

        Returns:
            新闻搜索结果
        """
        if not self.api_key:
            raise ValueError("Serper API Key 未设置")

        try:
            import requests
        except ImportError:
            raise ImportError("请安装 requests: pip install requests")

        max_results = max_results or self.max_results
        results = []

        try:
            headers = {
                "X-API-KEY": self.api_key,
                "Content-Type": "application/json",
            }

            payload = {
                "q": query,
                "type": "news",
                "num": max_results,
            }

            response = requests.post(
                self.API_URL,
                headers=headers,
                json=payload,
                timeout=self.timeout,
            )
            response.raise_for_status()
            data = response.json()

            news = data.get("news", [])
            for i, item in enumerate(news):
                result = SearchResult(
                    title=item.get("title", ""),
                    url=item.get("link", ""),
                    snippet=item.get("snippet", ""),
                    source=item.get("source", ""),
                    publish_date=item.get("date", ""),
                    rank=i + 1,
                    engine_name="google",      # Phase 1 新增
                    query_used=query,          # Phase 1 新增
                    search_type="news",        # Phase 1 新增
                )
                results.append(result)

        except Exception as e:
            logger.error(f"Google Serper 新闻搜索失败: {e}")
            raise

        return results


# 使用示例
if __name__ == "__main__":
    # 需要设置环境变量 WEB_SEARCH_API_KEY
    engine = GoogleSerperEngine()
    results = engine.search("Python asyncio 教程")
    for r in results:
        print(f"[{r.rank}] {r.title}")
        print(f"    URL: {r.url}")
        print(f"    摘要: {r.snippet[:100]}...")
        print()