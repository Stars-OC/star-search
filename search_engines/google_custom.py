# Google Custom Search JSON API 实现
# Google 官方搜索 API，需要 API Key + Search Engine ID (cx)

import logging
import os
from typing import List, Optional
from urllib.parse import urlencode

from .base import BaseSearchEngine, SearchResult

logger = logging.getLogger(__name__)


class GoogleCustomEngine(BaseSearchEngine):
    """Google Custom Search 搜索引擎（官方 API）

    使用 Google Custom Search JSON API 进行搜索。
    官方文档: https://developers.google.com/custom-search/v1/overview

    特点:
    - Google 官方 API
    - 稳定可靠
    - 每天免费 100 次搜索

    获取配置:
        1. 创建 API Key:
           - 访问 https://console.cloud.google.com/apis/credentials
           - 创建 API Key（启用 Custom Search API）

        2. 创建 Custom Search Engine (CSE):
           - 访问 https://programmablesearchengine.google.com/controlpanel/all
           - 创建新的搜索引擎
           - 选择「搜索整个网络」以获取全网搜索能力
           - 获取 Search Engine ID (cx)

        3. 设置环境变量:
           - GOOGLE_API_KEY: API Key
           - GOOGLE_CSE_ID: Search Engine ID (cx)

           或在配置文件中指定:
           google_custom:
             api_key: "YOUR_API_KEY"
             cse_id: "YOUR_SEARCH_ENGINE_ID"

    安装:
        pip install requests

    注意:
        - 免费额度：每天 100 次搜索
        - 超过免费额度需付费：$5/1000 次查询
        - 如需更大额度，建议使用 Serper API（2500 次/月免费）
    """

    API_URL = "https://www.googleapis.com/customsearch/v1"

    def __init__(
        self,
        max_results: int = 10,
        timeout: int = 30,
        api_key: Optional[str] = None,
        cse_id: Optional[str] = None,
        proxy: Optional[str] = None,
        **kwargs,
    ):
        """初始化 Google Custom Search 搜索引擎

        Args:
            max_results: 最大返回结果数
            timeout: 请求超时时间
            api_key: Google API Key（也可通过环境变量 GOOGLE_API_KEY 设置）
            cse_id: Custom Search Engine ID（也可通过环境变量 GOOGLE_CSE_ID 设置）
            proxy: 代理地址
        """
        super().__init__(max_results, timeout, **kwargs)
        self.api_key = api_key or os.getenv("GOOGLE_API_KEY")
        self.cse_id = cse_id or os.getenv("GOOGLE_CSE_ID")
        self.proxy = proxy or os.getenv("HTTP_PROXY") or os.getenv("HTTPS_PROXY")

        if not self.api_key:
            logger.warning(
                "未设置 Google API Key。"
                "请通过参数 api_key 或环境变量 GOOGLE_API_KEY 设置。"
            )

        if not self.cse_id:
            logger.warning(
                "未设置 Google Custom Search Engine ID (cx)。"
                "请通过参数 cse_id 或环境变量 GOOGLE_CSE_ID 设置。"
            )

    def search(
        self,
        query: str,
        max_results: Optional[int] = None,
        time_range: Optional[str] = None,
        **kwargs,
    ) -> List[SearchResult]:
        """执行 Google Custom Search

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
                "Google API Key 未设置。"
                "请通过参数 api_key 或环境变量 GOOGLE_API_KEY 设置。"
            )

        if not self.cse_id:
            raise ValueError(
                "Google Custom Search Engine ID 未设置。"
                "请通过参数 cse_id 或环境变量 GOOGLE_CSE_ID 设置。"
            )

        try:
            import requests
        except ImportError:
            raise ImportError("请安装 requests: pip install requests")

        max_results = max_results or self.max_results
        results = []

        try:
            params = {
                "key": self.api_key,
                "cx": self.cse_id,
                "q": query,
                "num": min(max_results, 10),  # Google CSE 单次最多返回 10 条
            }

            # 时间范围支持
            # Google Custom Search API 使用 dateRestrict 参数
            # 格式: d[天数], w[周数], m[月数], y[年数]
            if time_range:
                date_restrict_mapping = {
                    "day": "d1",
                    "week": "w1",
                    "month": "m1",
                    "year": "y1",
                }
                if time_range.lower() in date_restrict_mapping:
                    params["dateRestrict"] = date_restrict_mapping[time_range.lower()]

            proxies = None
            if self.proxy:
                proxies = {
                    "http": self.proxy,
                    "https": self.proxy,
                }

            response = requests.get(
                self.API_URL,
                params=params,
                timeout=self.timeout,
                proxies=proxies,
            )
            response.raise_for_status()
            data = response.json()

            # 解析搜索结果
            items = data.get("items", [])
            for i, item in enumerate(items):
                result = SearchResult(
                    title=item.get("title", ""),
                    url=item.get("link", ""),
                    snippet=item.get("snippet", ""),
                    source=item.get("displayLink", ""),
                    rank=i + 1,
                    engine_name="google_custom",    # 标识为官方 API
                    query_used=query,
                    search_type="web",
                )

                # 提取富文本摘要（如有）
                pagemap = item.get("pagemap", {})
                metatags = pagemap.get("metatags", [])
                if metatags:
                    # 尝试提取发布日期
                    for meta in metatags:
                        if "date" in meta:
                            result.publish_date = meta.get("date")
                            break

                results.append(result)

            # 如果需要更多结果（超过 10 条），执行分页
            remaining = max_results - 10
            start_index = 11
            while remaining > 0 and len(results) < max_results:
                params["start"] = start_index
                params["num"] = min(remaining, 10)

                response = requests.get(
                    self.API_URL,
                    params=params,
                    timeout=self.timeout,
                    proxies=proxies,
                )

                if response.status_code != 200:
                    break

                data = response.json()
                items = data.get("items", [])
                if not items:
                    break

                for i, item in enumerate(items):
                    if len(results) >= max_results:
                        break
                    result = SearchResult(
                        title=item.get("title", ""),
                        url=item.get("link", ""),
                        snippet=item.get("snippet", ""),
                        source=item.get("displayLink", ""),
                        rank=len(results) + 1,
                        engine_name="google_custom",
                        query_used=query,
                        search_type="web",
                    )
                    results.append(result)

                remaining -= 10
                start_index += 10

        except Exception as e:
            logger.error(f"Google Custom Search 搜索失败: {e}")
            raise

        return results

    def search_news(
        self,
        query: str,
        max_results: Optional[int] = None,
    ) -> List[SearchResult]:
        """搜索新闻

        注意：Google Custom Search API 不有专门的新闻接口，
        但可以通过配置 CSE 为新闻源或使用特定参数模拟。

        Args:
            query: 搜索查询
            max_results: 最大结果数

        Returns:
            新闻搜索结果
        """
        # 使用时间限制 + 关键词优化来获取新闻类结果
        return self.search(
            query,
            max_results=max_results,
            time_range="week",  # 默认一周内的结果
        )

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
    # 需要设置环境变量 GOOGLE_API_KEY 和 GOOGLE_CSE_ID
    engine = GoogleCustomEngine()
    results = engine.search("Python asyncio 教程")
    for r in results:
        print(f"[{r.rank}] {r.title}")
        print(f"    URL: {r.url}")
        print(f"    摘要: {r.snippet[:100]}...")
        print()