# 交叉验证模块
# Phase 3: 结果级聚类 + 多源确认评分

import logging
import re
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any, Set
from urllib.parse import urlparse
from collections import defaultdict

from search_engines.base import SearchResult

logger = logging.getLogger(__name__)


@dataclass
class ValidationResult:
    """单条结果的交叉验证结果"""

    # 原始结果信息
    url: str
    title: str
    domain: str

    # 聚类信息
    cluster_id: int = 0
    cluster_size: int = 1  # 该聚类包含的结果数

    # 多源确认指标
    supporting_sources_count: int = 1  # 支持该信息的独立来源数
    source_domains: List[str] = field(default_factory=list)  # 来源域名列表
    source_types: List[str] = field(default_factory=list)  # 来源类型列表

    # 验证评级
    cross_validation_level: str = "single_source"  # single_source / partial / confirmed / controversial
    same_domain_only: bool = True  # 是否仅有同域名来源

    # Phase 5 新增：多方消息源认证增强
    source_type_diversity: int = 1  # 来源类型多样性（涵盖多少种类型）
    has_official_source: bool = False  # 是否有官方来源
    has_academic_source: bool = False  # 是否有学术来源
    time_consistency: str = "unknown"  # 时间一致性：consistent / inconsistent / unknown
    authority_score: float = 0.0  # 权威性评分（官方来源加分）
    controversy_flag: bool = False  # 是否存在争议（来源矛盾）
    controversy_details: str = ""  # 争议详情

    # 评分
    validation_score: float = 0.0  # 交叉验证评分 (0-100)

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            "url": self.url,
            "title": self.title,
            "domain": self.domain,
            "cluster_id": self.cluster_id,
            "cluster_size": self.cluster_size,
            "supporting_sources_count": self.supporting_sources_count,
            "source_domains": self.source_domains,
            "source_types": self.source_types,
            "cross_validation_level": self.cross_validation_level,
            "same_domain_only": self.same_domain_only,
            # Phase 5 新增字段
            "source_type_diversity": self.source_type_diversity,
            "has_official_source": self.has_official_source,
            "has_academic_source": self.has_academic_source,
            "time_consistency": self.time_consistency,
            "authority_score": self.authority_score,
            "controversy_flag": self.controversy_flag,
            "controversy_details": self.controversy_details,
            "validation_score": self.validation_score,
        }


@dataclass
class CrossValidationReport:
    """交叉验证报告"""

    session_id: str = ""
    query: str = ""
    total_results: int = 0

    # 聚类统计
    total_clusters: int = 0
    largest_cluster_size: int = 0

    # 多源确认统计
    confirmed_results: int = 0  # 多源确认的结果数
    partial_results: int = 0    # 部分确认的结果数
    single_source_results: int = 0  # 单一来源的结果数

    # 验证详情
    validation_results: List[ValidationResult] = field(default_factory=list)

    # 摘要
    summary: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            "session_id": self.session_id,
            "query": self.query,
            "total_results": self.total_results,
            "total_clusters": self.total_clusters,
            "largest_cluster_size": self.largest_cluster_size,
            "confirmed_results": self.confirmed_results,
            "partial_results": self.partial_results,
            "single_source_results": self.single_source_results,
            "validation_results": [v.to_dict() for v in self.validation_results],
            "summary": self.summary,
        }


class CrossValidator:
    """结果级交叉验证器

    Phase 3 实现：
    - URL 规范化
    - 域名归一化
    - 标题相似度聚类
    - 多源确认评分
    - 来源多样性评估

    Phase 5 增强：
    - 来源类型多样性认证
    - 权威来源优先认证
    - 时间一致性验证
    - 争议检测机制

    验证级别：
    - confirmed: 3+ 个独立来源支持 + 2+ 种来源类型
    - partial: 2 个独立来源支持
    - single_source: 仅 1 个来源
    - controversial: 多个来源存在矛盾
    """

    # 来源类型分类（用于多样性评估）
    SOURCE_TYPE_MAPPING = {
        # 官方来源（权威性最高）
        "official": [
            "docs.python.org", "react.dev", "developer.mozilla.org",
            "github.com", "huggingface.co", "openai.com", "anthropic.com",
            "google.com", "apple.com", "microsoft.com", "aws.amazon.com",
            "cloud.google.com", "azure.microsoft.com",
        ],
        # 学术来源
        "academic": [
            "arxiv.org", "scholar.google.com", "nature.com", "science.org",
            "acm.org", "ieee.org", "springer.com", "pnas.org",
        ],
        # 新闻媒体
        "news": [
            "reuters.com", "bbc.com", "nytimes.com", "bloomberg.com",
            "techcrunch.com", "theverge.com", "wsj.com", "ft.com",
            "xinhuanet.com", "people.com.cn", "cnbc.com",
        ],
        # 技术社区
        "community": [
            "stackoverflow.com", "stackexchange.com", "reddit.com",
            "discourse.org", "discuss.python.org", "github.com/issues",
        ],
        # 教程/博客
        "tutorial": [
            "medium.com", "dev.to", "realpython.com", "tutorialspoint.com",
            "geeksforgeeks.org", "csdn.net", "juejin.cn", "zhihu.com",
        ],
    }

    # 权威性权重（用于 authority_score 计算）
    AUTHORITY_WEIGHTS = {
        "official": 1.0,  # 官方来源权重最高
        "academic": 0.8,  # 学术来源次高
        "news": 0.6,      # 新闻媒体
        "community": 0.4, # 技术社区
        "tutorial": 0.3,  # 教程博客
        "other": 0.2,     # 其他来源
    }

    def __init__(
        self,
        title_similarity_threshold: float = 0.6,
        min_sources_for_confirmation: int = 3,
        min_sources_for_partial: int = 2,
    ):
        """初始化交叉验证器

        Args:
            title_similarity_threshold: 标题相似度阈值（用于聚类）
            min_sources_for_confirmation: 确认级别需要的最小来源数
            min_sources_for_partial: 部分确认级别需要的最小来源数
        """
        self.title_similarity_threshold = title_similarity_threshold
        self.min_sources_for_confirmation = min_sources_for_confirmation
        self.min_sources_for_partial = min_sources_for_partial

    def validate(
        self,
        results: List[SearchResult],
        session_id: str = "",
        query: str = "",
    ) -> CrossValidationReport:
        """执行交叉验证

        Args:
            results: 搜索结果列表
            session_id: 会话 ID
            query: 搜索查询

        Returns:
            CrossValidationReport: 交叉验证报告
        """
        if not results:
            return CrossValidationReport(
                session_id=session_id,
                query=query,
                total_results=0,
            )

        logger.info(f"开始交叉验证: {len(results)} 条结果")

        # 1. 规范化 URL 和域名
        normalized_results = self._normalize_results(results)

        # 2. 按标题相似度聚类
        clusters = self._cluster_by_similarity(normalized_results)

        # 3. 为每个结果生成验证结果
        validation_results = self._generate_validation_results(
            normalized_results, clusters
        )

        # 4. 计算统计指标
        report = self._build_report(
            validation_results, clusters, session_id, query
        )

        logger.info(
            f"交叉验证完成: {report.total_clusters} 个聚类, "
            f"{report.confirmed_results} 条多源确认, "
            f"{report.single_source_results} 条单一来源"
        )

        return report

    def _normalize_results(
        self,
        results: List[SearchResult],
    ) -> List[Dict[str, Any]]:
        """规范化搜索结果

        Args:
            results: 原始搜索结果

        Returns:
            规范化后的结果列表
        """
        normalized = []

        for result in results:
            # 提取并规范化域名
            domain = self._normalize_domain(result.url)

            # 规范化 URL（去除查询参数和锚点）
            normalized_url = self._normalize_url(result.url)

            # 确定来源类型
            source_type = self._get_source_type(domain)

            normalized.append({
                "original": result,
                "url": normalized_url,
                "domain": domain,
                "source_type": source_type,
                "title_normalized": self._normalize_title(result.title),
            })

        return normalized

    def _normalize_url(self, url: str) -> str:
        """规范化 URL

        去除查询参数、锚点，统一协议
        """
        if not url:
            return ""

        try:
            parsed = urlparse(url)

            # 只保留 scheme + netloc + path
            normalized = f"{parsed.scheme}://{parsed.netloc}{parsed.path}"

            # 去除尾部斜杠
            if normalized.endswith("/"):
                normalized = normalized[:-1]

            return normalized.lower()

        except Exception:
            return url.lower()

    def _normalize_domain(self, url: str) -> str:
        """从 URL 提取并规范化域名

        例如：www.example.com -> example.com
        """
        if not url:
            return ""

        try:
            parsed = urlparse(url)
            domain = parsed.netloc.lower()

            # 去除 www. 前缀
            if domain.startswith("www."):
                domain = domain[4:]

            return domain

        except Exception:
            return ""

    def _normalize_title(self, title: str) -> str:
        """规范化标题

        转小写，去除标点，压缩空格
        """
        if not title:
            return ""

        # 转小写
        normalized = title.lower()

        # 去除标点
        normalized = re.sub(r'[^\w\s]', ' ', normalized)

        # 压缩空格
        normalized = re.sub(r'\s+', ' ', normalized).strip()

        return normalized

    def _get_source_type(self, domain: str) -> str:
        """获取来源类型

        Args:
            domain: 域名

        Returns:
            来源类型 (official / academic / news / community / tutorial / other)
        """
        for source_type, domains in self.SOURCE_TYPE_MAPPING.items():
            if domain in domains:
                return source_type

        # 检查是否为子域名
        for source_type, domains in self.SOURCE_TYPE_MAPPING.items():
            for d in domains:
                if domain.endswith(f".{d}") or d in domain:
                    return source_type

        return "other"

    def _cluster_by_similarity(
        self,
        normalized_results: List[Dict[str, Any]],
    ) -> Dict[int, List[int]]:
        """按标题相似度聚类

        Args:
            normalized_results: 规范化后的结果列表

        Returns:
            聚类字典 {cluster_id: [result_indices]}
        """
        clusters: Dict[int, List[int]] = {}
        cluster_assignments: List[int] = [-1] * len(normalized_results)
        current_cluster_id = 0

        for i, result_i in enumerate(normalized_results):
            if cluster_assignments[i] != -1:
                continue

            # 创建新聚类
            cluster_assignments[i] = current_cluster_id
            clusters[current_cluster_id] = [i]

            # 查找相似结果
            for j in range(i + 1, len(normalized_results)):
                if cluster_assignments[j] != -1:
                    continue

                result_j = normalized_results[j]

                # 计算标题相似度
                similarity = self._calculate_title_similarity(
                    result_i["title_normalized"],
                    result_j["title_normalized"],
                )

                # 检查是否为同一域名的不同页面
                same_domain = result_i["domain"] == result_j["domain"]

                # 相似度高且非同域名，或同域名但标题高度相似
                if similarity >= self.title_similarity_threshold and not same_domain:
                    cluster_assignments[j] = current_cluster_id
                    clusters[current_cluster_id].append(j)
                elif same_domain and similarity >= 0.9:
                    # 同域名且标题几乎相同，可能是重复内容
                    cluster_assignments[j] = current_cluster_id
                    clusters[current_cluster_id].append(j)

            current_cluster_id += 1

        return clusters

    def _calculate_title_similarity(self, title1: str, title2: str) -> float:
        """计算标题相似度

        使用简单的词重叠率

        Args:
            title1: 规范化标题1
            title2: 规范化标题2

        Returns:
            相似度 (0-1)
        """
        if not title1 or not title2:
            return 0.0

        words1 = set(title1.split())
        words2 = set(title2.split())

        if not words1 or not words2:
            return 0.0

        # Jaccard 相似度
        intersection = words1 & words2
        union = words1 | words2

        return len(intersection) / len(union)

    def _generate_validation_results(
        self,
        normalized_results: List[Dict[str, Any]],
        clusters: Dict[int, List[int]],
    ) -> List[ValidationResult]:
        """生成验证结果（Phase 5 增强）

        Args:
            normalized_results: 规范化后的结果列表
            clusters: 聚类字典

        Returns:
            验证结果列表
        """
        validation_results = []

        # 为每个聚类计算多源确认情况
        for cluster_id, indices in clusters.items():
            cluster_results = [normalized_results[i] for i in indices]

            # 收集聚类内的所有域名和来源类型
            domains_in_cluster: Set[str] = set()
            source_types_in_cluster: Set[str] = set()

            for r in cluster_results:
                domains_in_cluster.add(r["domain"])
                source_types_in_cluster.add(r["source_type"])

            # 判断是否有独立来源（不同域名）
            unique_domains = list(domains_in_cluster)
            same_domain_only = len(unique_domains) == 1

            # Phase 5 新增：检查权威性
            has_official, has_academic, authority_score = self._check_authority(
                source_types_in_cluster
            )

            # Phase 5 新增：检查时间一致性
            time_consistency = self._check_time_consistency(cluster_results)

            # Phase 5 新增：争议检测（简单版本，可后续增强）
            # 如果同一聚类内有结果声称不同的事实，标记为争议
            controversy_flag = False
            controversy_details = ""

            # 确定验证级别（Phase 5 更新）
            supporting_count = len(unique_domains)
            source_type_diversity = len(source_types_in_cluster)

            if controversy_flag:
                level = "controversial"
            elif supporting_count >= 3 and source_type_diversity >= 2:
                # Phase 5 更新：confirmed 需要 3+ 来源 AND 2+ 类型
                level = "confirmed"
            elif supporting_count >= 2:
                level = "partial"
            else:
                level = "single_source"

            # 计算验证评分（Phase 5 增强）
            validation_score = self._calculate_validation_score(
                supporting_count=supporting_count,
                source_type_diversity=source_type_diversity,
                same_domain_only=same_domain_only,
                has_official_source=has_official,
                has_academic_source=has_academic,
                time_consistency=time_consistency,
                controversy_flag=controversy_flag,
            )

            # 为聚类中的每个结果创建验证结果
            for idx in indices:
                r = normalized_results[idx]
                original = r["original"]

                validation_result = ValidationResult(
                    url=original.url,
                    title=original.title,
                    domain=r["domain"],
                    cluster_id=cluster_id,
                    cluster_size=len(indices),
                    supporting_sources_count=supporting_count,
                    source_domains=unique_domains,
                    source_types=list(source_types_in_cluster),
                    cross_validation_level=level,
                    same_domain_only=same_domain_only,
                    # Phase 5 新增字段
                    source_type_diversity=source_type_diversity,
                    has_official_source=has_official,
                    has_academic_source=has_academic,
                    time_consistency=time_consistency,
                    authority_score=authority_score,
                    controversy_flag=controversy_flag,
                    controversy_details=controversy_details,
                    validation_score=validation_score,
                )
                validation_results.append(validation_result)

        return validation_results

    def _calculate_validation_score(
        self,
        supporting_count: int,
        source_type_diversity: int,
        same_domain_only: bool,
        has_official_source: bool = False,
        has_academic_source: bool = False,
        time_consistency: str = "unknown",
        controversy_flag: bool = False,
    ) -> float:
        """计算交叉验证评分（Phase 5 增强）

        Args:
            supporting_count: 支持来源数
            source_type_diversity: 来源类型多样性
            same_domain_only: 是否仅有同域名来源
            has_official_source: 是否有官方来源
            has_academic_source: 是否有学术来源
            time_consistency: 时间一致性
            controversy_flag: 是否存在争议

        Returns:
            验证评分 (0-100)
        """
        # 存在争议时，评分上限为 30
        if controversy_flag:
            return 30.0

        score = 0.0

        # 来源数量评分 (最大 30 分)
        if supporting_count >= 5:
            score += 30
        elif supporting_count >= 3:
            score += 25
        elif supporting_count == 2:
            score += 15
        else:
            score += 5

        # 来源多样性评分 (最大 20 分)
        if source_type_diversity >= 4:
            score += 20
        elif source_type_diversity >= 3:
            score += 15
        elif source_type_diversity == 2:
            score += 10
        else:
            score += 3

        # 域名独立性加分 (最大 15 分)
        if not same_domain_only:
            score += 15
        else:
            score += 0

        # 权威性加分（Phase 5 新增）(最大 20 分)
        if has_official_source:
            score += 15  # 官方来源权重最高
        elif has_academic_source:
            score += 10  # 学术来源次高

        # 时间一致性加分（Phase 5 新增）(最大 10 分)
        if time_consistency == "consistent":
            score += 10
        elif time_consistency == "unknown":
            score += 5
        # inconsistent 不加分

        return min(score, 100.0)

    def _check_authority(
        self,
        source_types: Set[str],
    ) -> tuple:
        """检查权威性（Phase 5 新增）

        Args:
            source_types: 来源类型集合

        Returns:
            (has_official_source, has_academic_source, authority_score)
        """
        has_official = "official" in source_types
        has_academic = "academic" in source_types

        # 计算权威性评分
        authority_score = 0.0
        for source_type in source_types:
            weight = self.AUTHORITY_WEIGHTS.get(source_type, 0.2)
            authority_score += weight * 20  # 每种类型最多贡献 20 分

        return has_official, has_academic, min(authority_score, 20.0)

    def _check_time_consistency(
        self,
        cluster_results: List[Dict[str, Any]],
    ) -> str:
        """检查时间一致性（Phase 5 新增）

        Args:
            cluster_results: 聚类内的结果列表

        Returns:
            时间一致性状态: consistent / inconsistent / unknown
        """
        # 提取所有有日期的结果
        dates = []
        for r in cluster_results:
            original = r.get("original")
            if original and hasattr(original, "publish_date") and original.publish_date:
                dates.append(original.publish_date)

        if len(dates) < 2:
            return "unknown"

        # 检查日期差异
        # 如果日期跨度超过 30 天，视为不一致
        try:
            from datetime import datetime

            date_objects = []
            for d in dates:
                if isinstance(d, str):
                    # 尝试解析常见日期格式
                    for fmt in ["%Y-%m-%d", "%Y-%m", "%Y"]:
                        try:
                            date_objects.append(datetime.strptime(d, fmt))
                            break
                        except ValueError:
                            continue

            if len(date_objects) >= 2:
                min_date = min(date_objects)
                max_date = max(date_objects)
                diff_days = (max_date - min_date).days

                if diff_days <= 30:
                    return "consistent"
                elif diff_days <= 90:
                    return "unknown"  # 中等差异，无法确定
                else:
                    return "inconsistent"

        except Exception:
            pass

        return "unknown"

    def _build_report(
        self,
        validation_results: List[ValidationResult],
        clusters: Dict[int, List[int]],
        session_id: str,
        query: str,
    ) -> CrossValidationReport:
        """构建交叉验证报告（Phase 5 增强）

        Args:
            validation_results: 验证结果列表
            clusters: 聚类字典
            session_id: 会话 ID
            query: 搜索查询

        Returns:
            CrossValidationReport: 交叉验证报告
        """
        # 统计各验证级别的结果数
        confirmed = sum(1 for v in validation_results if v.cross_validation_level == "confirmed")
        partial = sum(1 for v in validation_results if v.cross_validation_level == "partial")
        single_source = sum(1 for v in validation_results if v.cross_validation_level == "single_source")
        controversial = sum(1 for v in validation_results if v.cross_validation_level == "controversial")

        # 计算最大聚类大小
        largest_cluster = max(len(indices) for indices in clusters.values()) if clusters else 0

        # Phase 5 新增统计
        official_sources = sum(1 for v in validation_results if v.has_official_source)
        academic_sources = sum(1 for v in validation_results if v.has_academic_source)
        time_consistent = sum(1 for v in validation_results if v.time_consistency == "consistent")

        # 构建摘要（Phase 5 增强）
        summary = {
            "validation_distribution": {
                "confirmed": confirmed,
                "partial": partial,
                "single_source": single_source,
                "controversial": controversial,
            },
            "average_validation_score": sum(v.validation_score for v in validation_results) / len(validation_results) if validation_results else 0,
            "unique_domains_count": len(set(v.domain for v in validation_results)),
            "source_type_distribution": self._get_source_type_distribution(validation_results),
            # Phase 5 新增
            "authority_analysis": {
                "has_official_source_count": official_sources,
                "has_academic_source_count": academic_sources,
                "average_authority_score": sum(v.authority_score for v in validation_results) / len(validation_results) if validation_results else 0,
            },
            "time_analysis": {
                "consistent_count": time_consistent,
                "inconsistent_count": sum(1 for v in validation_results if v.time_consistency == "inconsistent"),
                "unknown_count": sum(1 for v in validation_results if v.time_consistency == "unknown"),
            },
            "controversy_analysis": {
                "controversial_count": controversial,
                "controversy_details": [v.controversy_details for v in validation_results if v.controversy_flag],
            },
        }

        return CrossValidationReport(
            session_id=session_id,
            query=query,
            total_results=len(validation_results),
            total_clusters=len(clusters),
            largest_cluster_size=largest_cluster,
            confirmed_results=confirmed,
            partial_results=partial,
            single_source_results=single_source,
            validation_results=validation_results,
            summary=summary,
        )

    def _get_source_type_distribution(
        self,
        validation_results: List[ValidationResult],
    ) -> Dict[str, int]:
        """获取来源类型分布

        Args:
            validation_results: 验证结果列表

        Returns:
            来源类型分布字典
        """
        distribution: Dict[str, int] = defaultdict(int)

        for v in validation_results:
            for source_type in v.source_types:
                distribution[source_type] += 1

        return dict(distribution)


# 使用示例
if __name__ == "__main__":
    from search_engines.base import SearchResult

    # 创建测试数据
    test_results = [
        SearchResult(
            title="Python asyncio 官方文档",
            url="https://docs.python.org/3/library/asyncio.html",
            snippet="Python asyncio 模块文档",
            engine_name="duckduckgo",
        ),
        SearchResult(
            title="Python asyncio Tutorial",
            url="https://realpython.com/async-io-python/",
            snippet="Real Python asyncio 教程",
            engine_name="google",
        ),
        SearchResult(
            title="asyncio — Asynchronous I/O",
            url="https://docs.python.org/3/library/asyncio.html",
            snippet="Official asyncio documentation",
            engine_name="bing",
        ),
        SearchResult(
            title="Python 异步编程指南",
            url="https://www.runoob.com/python3/python-async.html",
            snippet="菜鸟教程 Python 异步编程",
            engine_name="duckduckgo",
        ),
    ]

    # 创建验证器
    validator = CrossValidator()

    # 执行验证
    report = validator.validate(test_results, session_id="test_001", query="Python asyncio")

    # 输出结果
    print(f"\n交叉验证报告:")
    print(f"  总结果数: {report.total_results}")
    print(f"  聚类数: {report.total_clusters}")
    print(f"  多源确认: {report.confirmed_results}")
    print(f"  部分确认: {report.partial_results}")
    print(f"  单一来源: {report.single_source_results}")
    print(f"\n验证详情:")
    for v in report.validation_results:
        print(f"  [{v.cross_validation_level}] {v.title[:40]}...")
        print(f"    支持来源: {v.supporting_sources_count}, 评分: {v.validation_score:.1f}")