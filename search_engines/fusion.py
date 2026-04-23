# 多引擎融合搜索引擎
# Phase 1: 实现主引擎 + 备选回退策略
# Phase 2: 添加意图路由和时间范围支持

import logging
import time
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any

from .base import BaseSearchEngine, SearchResult
from .duckduckgo import DuckDuckGoEngine
from .google import GoogleSerperEngine
from .bing import BingEngine
from .router import EngineRouter, RoutingRule

logger = logging.getLogger(__name__)


@dataclass
class EngineTraceRecord:
    """引擎执行轨迹记录（Phase 1 新增）

    用于记录每个引擎的执行情况，便于会话归档和审计。
    """

    engine_name: str
    query_used: str
    search_type: str = "web"
    results_count: int = 0
    execution_time_ms: float = 0.0
    status: str = "success"  # success / failed / timeout
    error_message: Optional[str] = None
    timestamp: str = ""

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            "engine_name": self.engine_name,
            "query_used": self.query_used,
            "search_type": self.search_type,
            "results_count": self.results_count,
            "execution_time_ms": self.execution_time_ms,
            "status": self.status,
            "error_message": self.error_message,
            "timestamp": self.timestamp,
        }


class FusionEngine(BaseSearchEngine):
    """多引擎融合搜索引擎

    Phase 1 实现：主引擎 + 备选回退策略
    - 根据配置选择主引擎
    - 主引擎失败或结果不足时，调用备选引擎
    - 记录每个引擎的执行轨迹

    配置示例（user_settings.yaml）：
        search_engine:
          primary_engine: "duckduckgo"
          fallback_engines: ["google", "bing"]
          enable_fusion: true
          min_results_before_fallback: 3
    """

    def __init__(
        self,
        primary_engine: str = "duckduckgo",
        fallback_engines: List[str] = ["google", "bing"],
        max_results: int = 10,
        timeout: int = 30,
        min_results_before_fallback: int = 3,
        engine_configs: Optional[Dict[str, Dict]] = None,
        **kwargs,
    ):
        """初始化融合搜索引擎

        Args:
            primary_engine: 主引擎名称 (duckduckgo / google / bing)
            fallback_engines: 备选引擎列表（按顺序回退）
            max_results: 最大返回结果数
            timeout: 请求超时时间
            min_results_before_fallback: 主引擎结果少于该值时触发回退
            engine_configs: 各引擎的独立配置
            **kwargs: 其他参数
        """
        super().__init__(max_results, timeout, **kwargs)
        self.primary_engine = primary_engine
        self.fallback_engines = fallback_engines
        self.min_results_before_fallback = min_results_before_fallback
        self.engine_configs = engine_configs or {}

        # 执行轨迹记录
        self._trace_records: List[EngineTraceRecord] = []

        # 创建引擎实例
        self._engines: Dict[str, BaseSearchEngine] = {}
        self._init_engines()

    def _init_engines(self):
        """初始化各搜索引擎实例"""
        all_engine_names = [self.primary_engine] + self.fallback_engines

        for engine_name in all_engine_names:
            if engine_name not in self._engines:
                try:
                    engine_config = self.engine_configs.get(engine_name, {})
                    self._engines[engine_name] = self._create_engine(
                        engine_name, engine_config
                    )
                    logger.info(f"融合引擎初始化: {engine_name}")
                except Exception as e:
                    logger.warning(f"引擎初始化失败 {engine_name}: {e}")

    def _create_engine(
        self,
        engine_name: str,
        config: Dict[str, Any],
    ) -> BaseSearchEngine:
        """创建单个搜索引擎实例

        Args:
            engine_name: 引擎名称
            config: 引擎配置

        Returns:
            搜索引擎实例
        """
        engine_classes = {
            "duckduckgo": DuckDuckGoEngine,
            "google": GoogleSerperEngine,
            "bing": BingEngine,
        }

        if engine_name not in engine_classes:
            raise ValueError(f"不支持的引擎: {engine_name}")

        engine_class = engine_classes[engine_name]

        # 合并配置
        engine_args = {
            "max_results": self.max_results,
            "timeout": self.timeout,
        }
        engine_args.update(config)
        engine_args.update(self.config)  # 融合引擎的全局配置

        # 过滤 None 值
        engine_args = {k: v for k, v in engine_args.items() if v is not None}

        return engine_class(**engine_args)

    def search(
        self,
        query: str,
        max_results: Optional[int] = None,
        time_range: Optional[str] = None,
        intent_type: Optional[str] = None,
        **kwargs,
    ) -> List[SearchResult]:
        """执行融合搜索

        执行流程（主备回退策略）：
        1. 调用主引擎
        2. 主引擎失败或结果不足时，依次调用备选引擎
        3. 合并结果并去重
        4. 记录执行轨迹

        Args:
            query: 搜索查询
            max_results: 本次搜索最大结果数
            time_range: 时间范围 (day / week / month / year)，Phase 2 新增
            intent_type: 意图类型，用于日志记录
            **kwargs: 额外参数（传递给各引擎）

        Returns:
            搜索结果列表
        """
        max_results = max_results or self.max_results
        self._trace_records = []  # 清空轨迹记录

        # Phase 2: 如果指定了 time_range，确保传递给各引擎
        if time_range:
            kwargs["time_range"] = time_range

        all_results = []
        seen_urls = set()

        # 按顺序执行引擎：主引擎 -> 备选引擎
        engine_order = [self.primary_engine] + self.fallback_engines

        for engine_name in engine_order:
            # 检查是否已有足够结果
            if len(all_results) >= max_results:
                logger.info(f"已获取足够结果 {len(all_results)}，停止后续引擎调用")
                break

            # 检查主引擎是否已返回足够结果（备选引擎的触发条件）
            if engine_name != self.primary_engine:
                if len(all_results) >= self.min_results_before_fallback:
                    logger.info(
                        f"主引擎已返回 {len(all_results)} 条结果，"
                        f"超过阈值 {self.min_results_before_fallback}，跳过备选引擎"
                    )
                    break

            # 执行搜索
            results = self._execute_single_engine(
                engine_name, query, max_results, **kwargs
            )

            # 去重并合并
            for result in results:
                if result.url not in seen_urls:
                    seen_urls.add(result.url)
                    all_results.append(result)

            logger.info(
                f"引擎 {engine_name} 返回 {len(results)} 条结果，"
                f"累计 {len(all_results)} 条"
            )

        # 截取最大结果数
        final_results = all_results[:max_results]

        logger.info(
            f"融合搜索完成: 查询 '{query}'，"
            f"调用引擎 {len(self._trace_records)} 个，"
            f"最终结果 {len(final_results)} 条"
        )

        return final_results

    def _execute_single_engine(
        self,
        engine_name: str,
        query: str,
        max_results: int,
        **kwargs,
    ) -> List[SearchResult]:
        """执行单个引擎的搜索

        Args:
            engine_name: 引擎名称
            query: 搜索查询
            max_results: 最大结果数
            **kwargs: 额外参数

        Returns:
            搜索结果列表
        """
        if engine_name not in self._engines:
            logger.warning(f"引擎 {engine_name} 未初始化，跳过")
            return []

        engine = self._engines[engine_name]
        start_time = time.time()
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")

        trace_record = EngineTraceRecord(
            engine_name=engine_name,
            query_used=query,
            search_type=kwargs.get("search_type", "web"),
            timestamp=timestamp,
        )

        try:
            # 执行搜索
            results = engine.search(query, max_results=max_results, **kwargs)

            # 计算执行时间
            execution_time = (time.time() - start_time) * 1000

            # 更新轨迹记录
            trace_record.results_count = len(results)
            trace_record.execution_time_ms = execution_time
            trace_record.status = "success"

            logger.debug(
                f"引擎 {engine_name} 执行成功: "
                f"{len(results)} 条结果，耗时 {execution_time:.2f}ms"
            )

        except Exception as e:
            execution_time = (time.time() - start_time) * 1000

            trace_record.execution_time_ms = execution_time
            trace_record.status = "failed"
            trace_record.error_message = str(e)

            logger.error(f"引擎 {engine_name} 执行失败: {e}")

            results = []

        # 记录轨迹
        self._trace_records.append(trace_record)

        return results

    def search_news(
        self,
        query: str,
        max_results: Optional[int] = None,
        **kwargs,
    ) -> List[SearchResult]:
        """执行新闻搜索（融合模式）

        Args:
            query: 搜索查询
            max_results: 最大结果数
            **kwargs: 额外参数

        Returns:
            新闻搜索结果
        """
        # 新闻搜索使用 search_type="news"
        kwargs["search_type"] = "news"
        return self.search(query, max_results=max_results, **kwargs)

    def get_trace_records(self) -> List[EngineTraceRecord]:
        """获取引擎执行轨迹记录

        Returns:
            执行轨迹列表
        """
        return self._trace_records

    def get_trace_dict(self) -> List[Dict[str, Any]]:
        """获取引擎执行轨迹的字典格式（便于 JSON 序列化）

        Returns:
            轨迹字典列表
        """
        return [record.to_dict() for record in self._trace_records]

    def get_available_engines(self) -> List[str]:
        """获取可用的引擎列表

        Returns:
            已成功初始化的引擎名称列表
        """
        return list(self._engines.keys())

    def search_with_intent(
        self,
        query: str,
        intent_type: str,
        max_results: Optional[int] = None,
        time_range: Optional[str] = None,
        router: Optional[EngineRouter] = None,
        **kwargs,
    ) -> List[SearchResult]:
        """根据意图类型自动路由并执行搜索

        Phase 2 新增：根据意图类型自动选择引擎和搜索参数。

        Args:
            query: 搜索查询
            intent_type: 意图类型 (news / dev / academic / general)
            max_results: 最大结果数
            time_range: 时间范围 (day / week / month / year)
            router: 自定义路由器（可选，默认使用内置路由器）
            **kwargs: 额外参数

        Returns:
            搜索结果列表

        Example:
            # 新闻搜索
            results = engine.search_with_intent("AI 最新动态", intent_type="news")

            # 开发搜索
            results = engine.search_with_intent("Python asyncio", intent_type="dev")
        """
        # 获取路由器
        if router is None:
            router = EngineRouter()

        # 获取搜索配置
        config = router.get_search_config(intent_type, time_range=time_range)

        logger.info(
            f"意图路由: intent={intent_type} -> "
            f"primary={config['primary_engine']}, "
            f"fallback={config['fallback_engines']}, "
            f"search_type={config['search_type']}"
        )

        # 检查是否需要切换引擎配置
        current_primary = self.primary_engine
        target_primary = config["primary_engine"]

        # 如果路由建议的引擎与当前配置不同，临时调整
        if target_primary != current_primary and target_primary in self._engines:
            logger.info(f"路由切换: {current_primary} -> {target_primary}")
            # 临时调整引擎顺序（不修改实例属性）
            temp_primary = target_primary
            temp_fallback = [e for e in [current_primary] + self.fallback_engines
                           if e != target_primary]
        else:
            temp_primary = current_primary
            temp_fallback = self.fallback_engines

        # 执行搜索
        search_type = config.get("search_type", "web")
        effective_time_range = time_range or config.get("time_range")

        # 根据搜索类型选择方法
        if search_type == "news":
            # 新闻搜索：使用各引擎的新闻接口
            kwargs["search_type"] = "news"
            return self._search_with_engine_order(
                query, temp_primary, temp_fallback,
                max_results, effective_time_range, **kwargs
            )
        else:
            # 网页搜索
            return self._search_with_engine_order(
                query, temp_primary, temp_fallback,
                max_results, effective_time_range, **kwargs
            )

    def _search_with_engine_order(
        self,
        query: str,
        primary: str,
        fallback: List[str],
        max_results: Optional[int],
        time_range: Optional[str],
        **kwargs,
    ) -> List[SearchResult]:
        """按指定引擎顺序执行搜索

        Args:
            query: 搜索查询
            primary: 主引擎
            fallback: 回退引擎列表
            max_results: 最大结果数
            time_range: 时间范围
            **kwargs: 额外参数

        Returns:
            搜索结果列表
        """
        max_results = max_results or self.max_results
        self._trace_records = []

        if time_range:
            kwargs["time_range"] = time_range

        all_results = []
        seen_urls = set()
        engine_order = [primary] + fallback

        for engine_name in engine_order:
            if len(all_results) >= max_results:
                break

            if engine_name != primary and len(all_results) >= self.min_results_before_fallback:
                break

            if engine_name not in self._engines:
                continue

            results = self._execute_single_engine(
                engine_name, query, max_results, **kwargs
            )

            for result in results:
                if result.url not in seen_urls:
                    seen_urls.add(result.url)
                    all_results.append(result)

        return all_results[:max_results]

    def __repr__(self) -> str:
        available = self.get_available_engines()
        return (
            f"FusionEngine("
            f"primary={self.primary_engine}, "
            f"fallback={self.fallback_engines}, "
            f"available={available})"
        )


# 使用示例
if __name__ == "__main__":
    # 创建融合引擎（使用默认配置）
    engine = FusionEngine(
        primary_engine="duckduckgo",
        fallback_engines=["google"],
        max_results=5,
        min_results_before_fallback=3,
    )

    print(f"可用引擎: {engine.get_available_engines()}")

    # 执行搜索
    results = engine.search("Python asyncio 教程")

    print(f"\n搜索结果 ({len(results)} 条):")
    for r in results:
        print(f"  [{r.engine_name}] {r.title}")
        print(f"    URL: {r.url}")

    # 查看执行轨迹
    print(f"\n执行轨迹:")
    for trace in engine.get_trace_dict():
        print(f"  {trace['engine_name']}: {trace['results_count']} 条结果, "
              f"耗时 {trace['execution_time_ms']:.2f}ms, 状态 {trace['status']}")