# 搜索引擎路由器
# Phase 2: 按意图/策略/评估器选择引擎

import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import yaml

logger = logging.getLogger(__name__)


@dataclass
class RoutingRule:
    """路由规则定义"""

    intent_type: str           # 意图类型 (news / dev / academic / general)
    primary_engine: str        # 主引擎
    fallback_engines: List[str] = field(default_factory=list)  # 回退引擎列表
    search_type: str = "web"   # 搜索类型 (web / news)
    time_range_default: Optional[str] = None  # 默认时间范围
    description: str = ""

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "intent_type": self.intent_type,
            "primary_engine": self.primary_engine,
            "fallback_engines": self.fallback_engines,
            "search_type": self.search_type,
            "time_range_default": self.time_range_default,
            "description": self.description,
        }


class EngineRouter:
    """搜索引擎路由器

    Phase 2 实现：根据意图类型、搜索策略、评估器选择合适的引擎组合。

    路由规则来源：
    1. 配置文件 engine_routing.yaml（推荐）
    2. 内置默认规则（作为后备）

    推荐默认路由：
    | 场景      | 主引擎     | 回退引擎          | 说明               |
    |-----------|------------|-------------------|--------------------|
    | news      | bing       | google, duckduckgo| Bing 新闻适配度高   |
    | dev       | google     | duckduckgo        | 技术资料相关性好    |
    | academic  | google     | duckduckgo        | 学术主题优先 Google|
    | general   | duckduckgo | google            | 免费、低门槛        |

    使用示例：
        router = EngineRouter()

        # 根据意图选择引擎
        rule = router.route(intent_type="news")
        print(f"主引擎: {rule.primary_engine}, 回退: {rule.fallback_engines}")

        # 获取新闻搜索配置
        config = router.get_search_config(intent_type="news")
        # config = {"primary": "bing", "fallback": ["google"], "search_type": "news"}
    """

    # 内置默认路由规则
    DEFAULT_RULES = {
        "news": RoutingRule(
            intent_type="news",
            primary_engine="bing",
            fallback_engines=["google", "duckduckgo"],
            search_type="news",
            time_range_default="week",
            description="新闻场景优先 Bing，时效性重要",
        ),
        "dev": RoutingRule(
            intent_type="dev",
            primary_engine="google",
            fallback_engines=["duckduckgo"],
            search_type="web",
            description="开发场景优先 Google，技术资料相关性好",
        ),
        "academic": RoutingRule(
            intent_type="academic",
            primary_engine="google",
            fallback_engines=["duckduckgo"],
            search_type="web",
            description="学术场景优先 Google，学术结果更丰富",
        ),
        "general": RoutingRule(
            intent_type="general",
            primary_engine="duckduckgo",
            fallback_engines=["google"],
            search_type="web",
            description="通用场景默认 DuckDuckGo，免费无门槛",
        ),
    }

    def __init__(
        self,
        config_path: Optional[Path] = None,
        custom_rules: Optional[Dict[str, RoutingRule]] = None,
    ):
        """初始化路由器

        Args:
            config_path: 路由配置文件路径（默认使用 config/engine_routing.yaml）
            custom_rules: 自定义路由规则（覆盖默认规则）
        """
        self.config_path = config_path or Path(__file__).parent.parent / "config" / "engine_routing.yaml"
        self.custom_rules = custom_rules or {}

        # 加载路由规则
        self._rules: Dict[str, RoutingRule] = {}
        self._load_rules()

    def _load_rules(self):
        """加载路由规则

        加载顺序（优先级从高到低）：
        1. 自定义规则 (custom_rules)
        2. 配置文件规则 (engine_routing.yaml)
        3. 内置默认规则 (DEFAULT_RULES)
        """
        # 1. 加载内置默认规则
        self._rules = dict(self.DEFAULT_RULES)

        # 2. 加载配置文件规则（覆盖默认）
        if self.config_path.exists():
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    config = yaml.safe_load(f) or {}

                for intent_type, rule_config in config.get("routing_rules", {}).items():
                    self._rules[intent_type] = RoutingRule(
                        intent_type=intent_type,
                        primary_engine=rule_config.get("primary_engine", "duckduckgo"),
                        fallback_engines=rule_config.get("fallback_engines", []),
                        search_type=rule_config.get("search_type", "web"),
                        time_range_default=rule_config.get("time_range_default"),
                        description=rule_config.get("description", ""),
                    )
                logger.info(f"从 {self.config_path} 加载路由规则")
            except Exception as e:
                logger.warning(f"加载路由配置失败: {e}, 使用默认规则")

        # 3. 应用自定义规则（最高优先级）
        for intent_type, rule in self.custom_rules.items():
            self._rules[intent_type] = rule
            logger.info(f"应用自定义路由规则: {intent_type} -> {rule.primary_engine}")

    def route(
        self,
        intent_type: str,
        search_strategy: Optional[str] = None,
        evaluator: Optional[str] = None,
    ) -> RoutingRule:
        """根据意图选择引擎

        Args:
            intent_type: 意图类型 (news / dev / academic / general)
            search_strategy: 搜索策略（可选，用于细化路由）
            evaluator: 评估器类型（可选，用于细化路由）

        Returns:
            RoutingRule: 路由规则
        """
        # 标准化意图类型
        intent_normalized = self._normalize_intent(intent_type)

        # 查找匹配的规则
        if intent_normalized in self._rules:
            rule = self._rules[intent_normalized]
            logger.info(
                f"路由决策: intent={intent_type} -> "
                f"primary={rule.primary_engine}, fallback={rule.fallback_engines}"
            )
            return rule

        # 未找到匹配规则，使用通用规则
        logger.warning(f"未找到意图 {intent_type} 的路由规则，使用通用规则")
        return self._rules["general"]

    def _normalize_intent(self, intent_type: str) -> str:
        """标准化意图类型

        将各种意图别名映射到标准类型
        """
        intent_mapping = {
            # 新闻相关
            "news": "news",
            "新闻": "news",
            "资讯": "news",
            "latest": "news",
            "最新": "news",

            # 开发相关
            "dev": "dev",
            "开发": "dev",
            "技术": "dev",
            "tutorial": "dev",
            "教程": "dev",
            "troubleshooting": "dev",
            "reference": "dev",

            # 学术相关
            "academic": "academic",
            "学术": "academic",
            "论文": "academic",
            "研究": "academic",
            "research": "academic",

            # 通用
            "general": "general",
            "通用": "general",
            "default": "general",
        }

        return intent_mapping.get(intent_type.lower(), "general")

    def get_search_config(
        self,
        intent_type: str,
        time_range: Optional[str] = None,
    ) -> Dict[str, Any]:
        """获取搜索配置

        根据意图类型返回完整的搜索配置，包括：
        - 主引擎和回退引擎
        - 搜索类型（web / news）
        - 时间范围

        Args:
            intent_type: 意图类型
            time_range: 时间范围（可选，覆盖默认）

        Returns:
            搜索配置字典
        """
        rule = self.route(intent_type)

        config = {
            "primary_engine": rule.primary_engine,
            "fallback_engines": rule.fallback_engines,
            "search_type": rule.search_type,
            "time_range": time_range or rule.time_range_default,
            "intent_type": intent_type,
        }

        return config

    def get_available_intents(self) -> List[str]:
        """获取支持的意图类型列表"""
        return list(self._rules.keys())

    def get_rule(self, intent_type: str) -> Optional[RoutingRule]:
        """获取指定意图的路由规则"""
        intent_normalized = self._normalize_intent(intent_type)
        return self._rules.get(intent_normalized)

    def add_rule(self, rule: RoutingRule):
        """添加或更新路由规则"""
        self._rules[rule.intent_type] = rule
        logger.info(f"添加路由规则: {rule.intent_type} -> {rule.primary_engine}")

    def to_dict(self) -> Dict[str, Any]:
        """将所有规则转换为字典格式"""
        return {
            "rules": {k: v.to_dict() for k, v in self._rules.items()},
            "config_path": str(self.config_path),
        }

    def __repr__(self) -> str:
        return f"EngineRouter(rules={len(self._rules)}, intents={self.get_available_intents()})"


# 使用示例
if __name__ == "__main__":
    router = EngineRouter()

    print(f"支持的意图类型: {router.get_available_intents()}")

    # 测试各意图的路由
    for intent in ["news", "dev", "academic", "general"]:
        rule = router.route(intent)
        print(f"\n[{intent}]")
        print(f"  主引擎: {rule.primary_engine}")
        print(f"  回退引擎: {rule.fallback_engines}")
        print(f"  搜索类型: {rule.search_type}")
        print(f"  时间范围: {rule.time_range_default}")

    # 获取完整搜索配置
    config = router.get_search_config("news", time_range="day")
    print(f"\n新闻搜索配置: {config}")