---
strategy_id: "academic"
name: "学术搜索策略"
description: "面向学术研究的搜索策略。优先使用内置 Python 搜索引擎执行真实搜索，禁止虚构论文或引用数据。"
keywords:
  - "论文"
  - "研究"
  - "学术"
  - "arxiv"
  - "文献"
  - "学者"
  - "期刊"
  - "会议"
  - "引用"
  - "综述"
  - "理论"
  - "方法"
priority_sources:
  - "arxiv.org"
  - "scholar.google.com"
  - "dl.acm.org"
  - "ieeexplore.ieee.org"
  - "sciencedirect.com"
  - "nature.com"
  - "springer.com"
  - "paperswithcode.com"
exclude_sources:
  - "*.click"
  - "*.xyz"
  - "content_farms.com"
search_operators:
  site: true
  filetype: ["pdf"]
  exact_match: false
  exclude: true
default_time_range: "last_year"
max_results: 5
token_budget: 8000
---

# 学术搜索策略（Academic）

## ⚠️ 重要原则

> **必须执行真实搜索，禁止虚构结果！**
>
> **搜索方式优先级**：
> 1. **内置 Python 搜索引擎**（推荐）— 使用 `search_engines/` 模块
> 2. **WebSearch 工具**（备选）— 当内置引擎不可用时使用
>
> **禁止**：虚构论文标题、作者、arXiv ID 或 DOI

## 适用场景

学术搜索策略适合以下场景：
- 搜索学术论文、研究文献
- 查找领域综述和最新研究进展
- 查找特定学者或机构的研究成果

**典型输入示例**：
- "大语言模型最新论文"
- "深度学习综述"
- "Transformer 原理论文"
- "NeurIPS 2024 论文"

## 搜索流程

```
步骤 1: 查询构建
  - 主查询：核心主题 + 学术关键词 + 年份
  - 站点限定：优先学术数据库
  - 时间限定：根据领域发展速度

步骤 2: 搜索执行 ⚠️ 必须执行真实搜索
  方式一（优先）：使用内置 Python 搜索引擎

  方式二（备选）：使用 WebSearch 工具

步骤 3: 结果处理
  - 去重、过滤、排序

步骤 4: 可信度评估
  - 基于真实来源评估可信度
```

## 使用内置搜索引擎示例

```python
from search_engines import get_engine_from_config

engine = get_engine_from_config()

# 搜索 arXiv 论文
results = engine.search('large language model arxiv 2025')

for r in results:
    print(f"标题: {r.title}")
    print(f"URL: {r.url}")
```

## 结果验证 ⚠️

| 检查项 | 验证方式 |
|--------|----------|
| arXiv ID 真实性 | URL 必须来自搜索结果 |
| 论文标题真实性 | 标题必须来自搜索片段 |

**禁止**：虚构 arXiv URL、论文标题、作者或 DOI

## 内容提取规则

### L0 层（标题/摘要）

**提取内容**：
- 论文标题
- 作者列表
- 来源（期刊/会议/arXiv）
- 发表年份
- 摘要（搜索引擎 snippet）
- DOI（如有）

**Token 估算**：每条结果约 80 Token

### L1 层（正文片段）

**触发条件**：
- L0 相关性评分 > 70
- 来源为学术数据库

**提取内容**：
- 摘要全文
- 关键方法描述
- 引用数量（如有）
- 论文链接

**Token 限制**：每页约 400 Token

### L2 层（全文）

**触发条件**：
- 用户明确需要详细内容
- intent_type = reference 且 L1 评分高

**提取内容**：
- 论文正文片段（方法部分）
- 关键图表说明

**Token 限制**：总量不超过 token_budget

## 过滤排序规则

### 过滤规则

| 规则 | 条件 | 处理 |
|---|---|---|
| 去重 | 标题相同 | 保留评分最高 |
| 非学术 | 来源不在学术列表 | 过滤或降权 |
| 过时 | 发表年份超过阈值 | 根据领域调整权重 |
| 低引用 | 引用数 < 10（可选） | 降权 |

### 排序权重

| 因素 | 权重 | 说明 |
|---|---|---|
| 相关性 | 30% | 与意图关键词的匹配度 |
| 可信度 | 35% | 来源可信度（期刊级别） |
| 新鲜度 | 20% | 发表时间 |
| 引用影响 | 15% | 引用数量和引用质量 |

### 来源优先级

| 来源类型 | 可信度基准 | 说明 |
|---|---|---|
|顶级期刊 | 95-100 | Nature, Science, Cell |
|顶级会议 | 90-95 | NeurIPS, ICML, CVPR |
|一级期刊/会议 | 80-90 | ACL, AAAI, ICLR |
|预印本平台 | 70-80 | arXiv, bioRxiv |
|开放获取期刊 | 60-75 | PLOS ONE 等 |
|论文聚合平台 | 50-70 | Papers With Code |
|非学术来源 | < 40 | 博客、新闻等 |

## 特殊处理

### 领域时间敏感度调整

不同学术领域对新鲜度要求不同：

| 领域 | 时间敏感度 | 时间范围 |
|---|---|---|
| AI/机器学习 | 极高 | 近 1 年 |
| 计算机科学 | 高 | 近 2 年 |
| 生物医学 | 中 | 近 3 年 |
| 数学/物理 | 低 | 近 5 年或不限 |

### 期刊/会议识别

从 URL 和内容识别来源级别：

```json
{
  "venue_type": "conference",
  "venue_name": "NeurIPS",
  "venue_level": "top",
  "year": 2024
}
```

## 示例

### 输入示例

用户输入：`大语言模型最新论文`

### 意图解析结果

```json
{
  "core_topic": "large language model",
  "intent_type": "news",
  "constraints": {
    "time_range": "recent",
    "content_type": "paper"
  },
  "suggested_keywords": ["LLM", "large language model", "论文", "paper", "2024"],
  "time_sensitivity": "high",
  "depth_requirement": "intermediate"
}
```

### 查询生成

```json
{
  "queries": [
    {
      "type": "primary",
      "query": "large language model paper 2024"
    },
    {
      "type": "site_limit",
      "query": "site:arxiv.org large language model 2024"
    },
    {
      "type": "site_limit",
      "query": "site:paperswithcode.com large language model"
    },
    {
      "type": "expansion",
      "query": "LLM survey review 2024"
    },
    {
      "type": "expansion",
      "query": "large language model state of the art"
    }
  ],
  "query_count": 5
}
```

### 执行结果

```json
{
  "raw_results": 25,
  "after_dedup": 20,
  "after_filter": 15,
  "final_results": [
    {
      "title": "A Survey of Large Language Models",
      "url": "https://arxiv.org/abs/2303.18223",
      "domain": "arxiv.org",
      "source_type": "preprint",
      "authors": ["Wayne Xin Zhao", "et al."],
      "year": 2024,
      "summary": "本文对大语言模型进行全面综述...",
      "citation_count": 500,
      "relevance_score": 95,
      "credibility_base": 75
    },
    {
      "title": "Attention Is All You Need",
      "url": "https://arxiv.org/abs/1706.03762",
      "domain": "arxiv.org",
      "source_type": "preprint",
      "authors": ["Ashish Vaswani", "et al."],
      "year": 2017,
      "venue": "NeurIPS 2017",
      "summary": "Transformer 架构开创性论文...",
      "citation_count": 50000,
      "relevance_score": 80,
      "credibility_base": 90
    },
    ...
  ]
}
```

## 与可信度评估器的配合

学术搜索策略适合与以下评估器配合：

| 评估器 | 配合场景 |
|---|---|---|
| `academic` | 默认组合，使用学术可信度标准 |
| `default` | 不需要特殊学术验证时 |

---

> 此策略适合学术研究场景。关键词匹配自动触发，优先学术数据库。