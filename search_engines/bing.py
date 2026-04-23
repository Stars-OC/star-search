# Bing 搜索引擎实现
# 需要 Microsoft Azure 订阅密钥

import logging
import os
from typing import List, Optional

from .base import BaseSearchEngine, SearchResult

logger = logging.getLogger(__name__)


class BingEngine(BaseSearchEngine):
    """Bing 搜索引擎

    使用 Microsoft Bing Search API 进行搜索。

    特点:
    - 微软官方 API
    - 高质量搜索结果
    - 需要订阅密钥（Azure）

    获取 API Key:
        1. 访问 https://azure.microsoft.com/services/cognitive-services/bing-web-search-api/
        2. 创建 Bing Search v7 资源
        3. 获取订阅密钥 (Subscription Key)
        4. 设置环境变量 BING_SUBSCRIPTION_KEY 或在配置中指定

    安装:
        pip install requests
    """

    API_ENDPOINT = "https://api.bing.microsoft.com/v7.0/search"

    def __init__(
        self,
        max_results: int = 10,
        timeout: int = 30,
        subscription_key: Optional[str] = None,
        endpoint: Optional[str] = None,
        proxy: Optional[str] = None,
        **kwargs,
    ):
        """初始化 Bing 搜索引擎

        Args:
            max_results: 最大返回结果数
            timeout: 请求超时时间
            subscription_key: Bing 订阅密钥
            endpoint: API 端点 URL
            proxy: 代理地址
        """
        super().__init__(max_results, timeout, **kwargs)
        self.subscription_key = subscription_key or os.getenv("BING_SUBSCRIPTION_KEY")
        self.endpoint = endpoint or os.getenv("BING_ENDPOINT", self.API_ENDPOINT)
        self.proxy = proxy or os.getenv("HTTP_PROXY") or os.getenv("HTTPS_PROXY")

        if not self.subscription_key:
            logger.warning(
                "未设置 Bing 订阅密钥。"
                "请通过参数 subscription_key 或环境变量 BING_SUBSCRIPTION_KEY 设置。"
            )

    def search(
        self,
        query: str,
        max_results: Optional[int] = None,
        time_range: Optional[str] = None,
        **kwargs,
    ) -> List[SearchResult]:
        """执行 Bing 搜索

        Args:
            query: 搜索查询
            max_results: 本次搜索最大结果数
            time_range: 时间范围 (day / week / month / year)
            **kwargs: 额外参数

        Returns:
            搜索结果列表
        """
        if not self.subscription_key:
            raise ValueError(
                "Bing 订阅密钥未设置。"
                "请通过参数 subscription_key 或环境变量 BING_SUBSCRIPTION_KEY 设置。"
            )

        try:
            import requests
        except ImportError:
            raise ImportError("请安装 requests: pip install requests")

        max_results = max_results or self.max_results
        results = []

        try:
            headers = {
                "Ocp-Apim-Subscription-Key": self.subscription_key,
            }

            params = {
                "q": query,
                "count": max_results,
                "responseFilter": "Webpages",
                "mkt": "zh-CN",  # 中文市场
            }

            # Phase 2: 支持 time_range 参数
            # Bing API 使用 freshness 参数进行时间过滤
            if time_range:
                freshness_mapping = {
                    "day": "Day",
                    "week": "Week",
                    "month": "Month",
                }
                if time_range.lower() in freshness_mapping:
                    params["freshness"] = freshness_mapping[time_range.lower()]

            proxies = None
            if self.proxy:
                proxies = {
                    "http": self.proxy,
                    "https": self.proxy,
                }

            response = requests.get(
                self.endpoint,
                headers=headers,
                params=params,
                timeout=self.timeout,
                proxies=proxies,
            )
            response.raise_for_status()
            data = response.json()

            # 解析网页搜索结果（Phase 1: 填充 engine_name 和 query_used）
            web_pages = data.get("webPages", {}).get("value", [])
            for i, item in enumerate(web_pages):
                result = SearchResult(
                    title=item.get("name", ""),
                    url=item.get("url", ""),
                    snippet=item.get("snippet", ""),
                    source=self._extract_domain(item.get("url", "")),
                    publish_date=item.get("dateLastCrawled", ""),
                    rank=i + 1,
                    engine_name="bing",        # Phase 1 新增
                    query_used=query,          # Phase 1 新增
                    search_type="web",         # Phase 1 新增
                )
                results.append(result)

        except Exception as e:
            logger.error(f"Bing 搜索失败: {e}")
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
        if not self.subscription_key:
            raise ValueError("Bing 订阅密钥未设置")

        try:
            import requests
        except ImportError:
            raise ImportError("请安装 requests: pip install requests")

        max_results = max_results or self.max_results
        results = []

        try:
            headers = {
                "Ocp-Apim-Subscription-Key": self.subscription_key,
            }

            params = {
                "q": query,
                "count": max_results,
                "responseFilter": "News",
                "mkt": "zh-CN",
            }

            proxies = None
            if self.proxy:
                proxies = {
                    "http": self.proxy,
                    "https": self.proxy,
                }

            # 使用 News Search 端点
            news_endpoint = self.endpoint.replace("/search", "/news/search")
            response = requests.get(
                news_endpoint,
                headers=headers,
                params=params,
                timeout=self.timeout,
                proxies=proxies,
            )
            response.raise_for_status()
            data = response.json()

            news = data.get("news", {}).get("value", [])
            for i, item in enumerate(news):
                result = SearchResult(
                    title=item.get("name", ""),
                    url=item.get("url", ""),
                    snippet=item.get("description", ""),
                    source=item.get("provider", [{}])[0].get("name", ""),
                    publish_date=item.get("datePublished", ""),
                    rank=i + 1,
                    engine_name="bing",        # Phase 1 新增
                    query_used=query,          # Phase 1 新增
                    search_type="news",        # Phase 1 新增
                )
                results.append(result)

        except Exception as e:
            logger.error(f"Bing 新闻搜索失败: {e}")
            raise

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
    # 需要设置环境变量 BING_SUBSCRIPTION_KEY
    engine = BingEngine()
    results = engine.search("Python asyncio 教程")
    for r in results:
        print(f"[{r.rank}] {r.title}")
        print(f"    URL: {r.url}")
        print(f"    摘要: {r.snippet[:100]}...")
        print()