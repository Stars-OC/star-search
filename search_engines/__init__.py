# Star Search 搜索引擎模块
# 提供多种搜索引擎的统一接口

import logging
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml

from .base import BaseSearchEngine, SearchResult
from .bing import BingEngine
from .duckduckgo import DuckDuckGoEngine
from .fusion import FusionEngine, EngineTraceRecord
from .google import GoogleSerperEngine
from .google_custom import GoogleCustomEngine
from .router import EngineRouter, RoutingRule

logger = logging.getLogger(__name__)

__all__ = [
    "BaseSearchEngine",
    "SearchResult",
    "DuckDuckGoEngine",
    "GoogleSerperEngine",
    "GoogleCustomEngine",
    "BingEngine",
    "FusionEngine",
    "EngineTraceRecord",
    "EngineRouter",
    "RoutingRule",
    "get_engine",
    "get_engine_from_config",
    "get_fusion_engine",
    "load_config",
    "_ensure_config_exists",
    "ROOT_CONFIG_PATH",
    "INTERNAL_CONFIG_PATH",
    "DEFAULT_CONFIG_TEMPLATE",
]

# 搜索引擎注册表
ENGINES = {
    "duckduckgo": DuckDuckGoEngine,
    "google": GoogleSerperEngine,           # Serper API（第三方，默认）
    "google_serper": GoogleSerperEngine,    # Serper API（别名）
    "google_custom": GoogleCustomEngine,    # Google 官方 Custom Search API
    "bing": BingEngine,
    "fusion": FusionEngine,                 # Phase 1 新增
}

# 配置文件路径
# 优先使用项目根目录的 config/user_settings.yaml
# search_engines/__init__.py → star-search → skills → .claude → star-search(项目根)
ROOT_CONFIG_PATH = Path(__file__).parent.parent.parent.parent.parent / "config" / "user_settings.yaml"
# 备选路径：star-search 子目录内的配置
INTERNAL_CONFIG_PATH = Path(__file__).parent.parent / "config" / "user_settings.yaml"

# 默认配置模板
DEFAULT_CONFIG_TEMPLATE = {
    "defaults": {
        "search_strategy": "general",
        "credibility_evaluator": "default",
    },
    "search_engine": {
        "enable_fusion": True,
        "primary_engine": "duckduckgo",
        "fallback_engines": ["google", "bing"],
        "min_results_before_fallback": 3,
        "default": "duckduckgo",
        "max_results": 10,
        "timeout_seconds": 30,
        "retries": 3,
        "proxy": None,
        "duckduckgo": {
            "region": "wt-wt",
            "safesearch": "moderate",
        },
        "google_serper": {
            "api_key": "",
        },
        "google_custom": {
            "api_key": "",
            "cse_id": "",
        },
        "google_alias": "google_serper",  # 默认使用 Serper API
        "bing": {
            "subscription_key": "",
            "endpoint": "https://api.bing.microsoft.com/v7.0/search",
        },
    },
    "search": {
        "max_results": 5,
        "token_budget": 8000,
        "search_depth": "normal",
        "timeout_seconds": 30,
    },
    "logging": {
        "enabled": True,
        "verbose": False,
        "save_to_session": True,
    },
    "credibility": {
        "min_grade": "C",
        "filter_low_credibility": True,
        "show_scores_detail": True,
    },
    "display": {
        "show_credibility_labels": True,
        "show_search_log": True,
        "max_summary_length": 200,
        "date_format": "YYYY-MM-DD",
    },
}


def _ensure_config_exists() -> Path:
    """确保配置文件存在，不存在则初始化创建

    检测顺序：
    1. 项目根目录 config/user_settings.yaml
    2. star-search/config/user_settings.yaml

    如果项目根目录配置不存在，则自动创建默认配置。

    Returns:
        配置文件路径
    """
    # 优先检查项目根目录配置
    if ROOT_CONFIG_PATH.exists():
        logger.info(f"使用项目根目录配置: {ROOT_CONFIG_PATH}")
        return ROOT_CONFIG_PATH

    # 检查内部配置（star-search 子目录）
    if INTERNAL_CONFIG_PATH.exists():
        logger.info(f"使用内部配置: {INTERNAL_CONFIG_PATH}")
        return INTERNAL_CONFIG_PATH

    # 项目根目录配置不存在，初始化创建
    config_dir = ROOT_CONFIG_PATH.parent
    if not config_dir.exists():
        config_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"创建配置目录: {config_dir}")

    # 写入默认配置
    try:
        with open(ROOT_CONFIG_PATH, "w", encoding="utf-8") as f:
            yaml.dump(DEFAULT_CONFIG_TEMPLATE, f, default_flow_style=False, allow_unicode=True)
        logger.info(f"初始化创建默认配置文件: {ROOT_CONFIG_PATH}")
    except Exception as e:
        logger.error(f"创建默认配置失败: {e}")

    return ROOT_CONFIG_PATH


def load_config(config_path: Optional[Path] = None, auto_init: bool = True) -> Dict[str, Any]:
    """加载配置文件

    Args:
        config_path: 配置文件路径，默认自动检测（优先项目根目录）
        auto_init: 如果配置不存在，是否自动初始化创建默认配置

    Returns:
        配置字典
    """
    # 自动检测配置路径
    if config_path is None:
        if auto_init:
            config_path = _ensure_config_exists()
        else:
            # 不自动初始化，按优先顺序检测
            if ROOT_CONFIG_PATH.exists():
                config_path = ROOT_CONFIG_PATH
            elif INTERNAL_CONFIG_PATH.exists():
                config_path = INTERNAL_CONFIG_PATH
            else:
                logger.warning("配置文件不存在，返回默认配置")
                return DEFAULT_CONFIG_TEMPLATE

    if not config_path.exists():
        logger.warning(f"配置文件不存在: {config_path}")
        if auto_init:
            return DEFAULT_CONFIG_TEMPLATE
        return {}

    try:
        with open(config_path, "r", encoding="utf-8") as f:
            config = yaml.safe_load(f) or {}
        logger.info(f"成功加载配置文件: {config_path}")
        return config
    except Exception as e:
        logger.error(f"加载配置文件失败: {e}")
        return DEFAULT_CONFIG_TEMPLATE


def get_engine_from_config(
    engine_name: Optional[str] = None,
    config_path: Optional[Path] = None,
    **kwargs,
) -> BaseSearchEngine:
    """从配置文件创建搜索引擎实例

    自动读取 user_settings.yaml 中的搜索引擎配置，包括代理设置。

    Args:
        engine_name: 搜索引擎名称，默认使用配置文件中的默认引擎
            支持的引擎: duckduckgo, google, bing, fusion
        config_path: 配置文件路径
        **kwargs: 额外参数，会覆盖配置文件中的设置

    Returns:
        搜索引擎实例

    Example:
        # 使用默认配置创建引擎
        engine = get_engine_from_config()

        # 指定引擎类型
        engine = get_engine_from_config("duckduckgo")

        # 创建融合引擎（Phase 1）
        engine = get_engine_from_config("fusion")

        # 覆盖配置
        engine = get_engine_from_config(max_results=20)
    """
    # 如果请求 fusion 引擎，使用专门的工厂方法
    if engine_name == "fusion":
        return get_fusion_engine(config_path=config_path, **kwargs)

    config = load_config(config_path)
    se_config = config.get("search_engine", {})

    # 确定引擎名称
    engine_name = engine_name or se_config.get("default", "duckduckgo")

    if engine_name not in ENGINES:
        raise ValueError(
            f"不支持的搜索引擎: {engine_name}. "
            f"支持的引擎: {list(ENGINES.keys())}"
        )

    # 构建引擎参数
    engine_args = {
        "max_results": se_config.get("max_results", 10),
        "timeout": se_config.get("timeout_seconds", 30),
        "proxy": se_config.get("proxy"),
    }

    # 添加引擎特定配置
    engine_specific = se_config.get(engine_name, {})
    engine_args.update(engine_specific)

    # 添加重试次数
    if "retries" in se_config:
        engine_args["retries"] = se_config["retries"]

    # 用户提供的参数覆盖配置文件
    engine_args.update(kwargs)

    # 过滤 None 值
    engine_args = {k: v for k, v in engine_args.items() if v is not None}

    logger.info(f"创建搜索引擎: {engine_name}, 参数: {engine_args}")

    return ENGINES[engine_name](**engine_args)


def get_engine(engine_name: str, **kwargs) -> BaseSearchEngine:
    """获取搜索引擎实例

    这是一个简化的工厂方法，直接创建引擎实例。
    如果需要从配置文件读取设置，请使用 get_engine_from_config()。

    Args:
        engine_name: 搜索引擎名称 (duckduckgo, google, bing)
        **kwargs: 传递给搜索引擎的参数

    Returns:
        搜索引擎实例

    Raises:
        ValueError: 不支持的搜索引擎
    """
    if engine_name not in ENGINES:
        raise ValueError(
            f"不支持的搜索引擎: {engine_name}. "
            f"支持的引擎: {list(ENGINES.keys())}"
        )
    return ENGINES[engine_name](**kwargs)


def get_fusion_engine(
    config_path: Optional[Path] = None,
    **kwargs,
) -> FusionEngine:
    """从配置文件创建融合搜索引擎实例

    Phase 1 新增：专门用于创建 FusionEngine 的工厂方法。
    自动读取 user_settings.yaml 中的融合配置。

    Args:
        config_path: 配置文件路径
        **kwargs: 额外参数，会覆盖配置文件中的设置

    Returns:
        FusionEngine 实例

    Example:
        # 使用默认配置创建融合引擎
        engine = get_fusion_engine()

        # 自定义主引擎和备选引擎
        engine = get_fusion_engine(
            primary_engine="bing",
            fallback_engines=["google", "duckduckgo"],
        )
    """
    config = load_config(config_path)
    se_config = config.get("search_engine", {})

    # 融合引擎配置（Phase 1 新增）
    fusion_config = {
        "primary_engine": se_config.get("primary_engine", "duckduckgo"),
        "fallback_engines": se_config.get("fallback_engines", ["google", "bing"]),
        "max_results": se_config.get("max_results", 10),
        "timeout": se_config.get("timeout_seconds", 30),
        "min_results_before_fallback": se_config.get("min_results_before_fallback", 3),
    }

    # 收集各引擎的独立配置
    engine_configs = {}
    for engine_name in ["duckduckgo", "google_serper", "google_custom", "bing"]:
        if engine_name in se_config:
            engine_configs[engine_name] = se_config[engine_name]

    # 添加全局配置
    if "proxy" in se_config:
        for engine_name in engine_configs:
            engine_configs[engine_name]["proxy"] = se_config["proxy"]
        # 融合引擎本身也需要代理配置
        fusion_config["proxy"] = se_config["proxy"]

    if "retries" in se_config:
        fusion_config["retries"] = se_config["retries"]

    fusion_config["engine_configs"] = engine_configs

    # 用户提供的参数覆盖配置文件
    fusion_config.update(kwargs)

    # 过滤 None 值
    fusion_config = {k: v for k, v in fusion_config.items() if v is not None}

    logger.info(f"创建融合搜索引擎，配置: {fusion_config}")

    return FusionEngine(**fusion_config)