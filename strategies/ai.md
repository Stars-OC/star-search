---
strategy_id: "ai"
name: "AI/机器学习搜索策略"
description: "面向 AI 和机器学习领域的搜索策略。优先使用内置 Python 搜索引擎执行真实搜索，禁止虚构结果。"
keywords:
  - "AI"
  - "人工智能"
  - "机器学习"
  - "ML"
  - "深度学习"
  - "神经网络"
  - "LLM"
  - "大模型"
  - "GPT"
  - "Transformer"
  - "NLP"
  - "CV"
  - "计算机视觉"
  - "自然语言处理"
  - "强化学习"
  - "模型训练"
  - "推理"
priority_sources:
  - "arxiv.org"
  - "paperswithcode.com"
  - "huggingface.co"
  - "github.com"
  - "openai.com"
  - "deepmind.com"
  - "anthropic.com"
exclude_sources:
  - "*.click"
  - "*.xyz"
  - "csdn.net"
search_operators:
  site: true
  filetype: ["pdf", "md"]
  exact_match: false
  exclude: true
default_time_range: "last_year"
max_results: 5
token_budget: 8000
---

# AI/机器学习搜索策略（AI）

## ⚠️ 重要原则

> **必须执行真实搜索，禁止虚构结果！**
>
> **搜索方式优先级**：
> 1. **内置 Python 搜索引擎**（推荐）— 使用 `search_engines/` 模块
> 2. **WebSearch 工具**（备选）— 当内置引擎不可用时使用
>
> **禁止**：编造不存在的大模型版本、发布日期或 URL

## 适用场景

AI 搜索策略适合以下场景：
- 搜索 AI/机器学习相关的论文、模型、代码
- 查找特定模型的使用方法和实现
- 了解 AI 领域的最新进展
- **搜索最新发布的大语言模型**（必须使用真实搜索）

**典型输入示例**：
- "Transformer 原理详解"
- "LLM 微调方法"
- "最近发布的大语言模型"
- "2025 年新出的 AI 模型"

## 搜索流程

```
步骤 1: 查询构建
  - 主查询：核心主题 + AI 关键词 + 年份限定
  - 学术查询：添加 arxiv 相关词
  - 技术查询：添加 github 相关词

  时效性查询词优化（time_sensitivity = high 时）：
    ① 添加当前月份限定：如 "April 2026" 或 "Q2 2026"
    ② 使用时效关键词："latest" / "new release" / "just launched" / "announced"
    ③ 避免仅使用年份（如 "2025 2026"），DuckDuckGo 对此过滤效果差
    ④ 中文查询使用："最新" / "刚发布" / "新出" / "近期发布"

步骤 2: 搜索执行 ⚠️ 必须执行真实搜索
  方式一（优先）：使用内置 Python 搜索引擎
    - 使用 Bash 执行 Python 代码调用 search_engines/ 模块
    - DuckDuckGo 免费，推荐作为默认引擎

    搜索模式自动选择（基于 time_sensitivity）：
    - time_sensitivity = high:
      ① search_news(query, time_range="month")  ← 新闻搜索
      ② search(query, time_range="month")        ← 普通搜索
      ③ 合并去重，优先保留新闻结果
    - time_sensitivity = medium:
      ① search(query, time_range="year")
    - time_sensitivity = low:
      ① search(query)  ← 无时间限制

  方式二（备选）：使用 WebSearch 工具
    - 当内置引擎因网络/依赖问题失败时使用

  禁止行为：
    - ❌ 编造不存在的大模型版本（如 "Claude 4"、"GPT-5"）
    - ❌ 编造虚假的发布日期
    - ❌ 生成虚构的 URL

步骤 3: 结果处理
  - 去重：相同 URL 只保留一条
  - 过滤：排除低质量来源
  - 排序：学术价值 + 技术实用性

步骤 4: 可信度评估
  - 基于真实来源域名评估可信度
  - 基于真实发布日期评估新鲜度
```

## 使用内置搜索引擎示例

```python
from search_engines import get_engine_from_config

engine = get_engine_from_config()

# 搜索最新 LLM（添加年份限定）
results = engine.search('new LLM models released 2025 2026')

for r in results:
    print(f"标题: {r.title}")
    print(f"URL: {r.url}")
    print(f"来源: {r.source}")
```

## 结果验证 ⚠️

**每次搜索后必须验证**：

| 检查项 | 验证方式 |
|--------|----------|
| 模型版本真实性 | 必须来自真实搜索结果，如 "GPT-4o" 是真实存在的 |
| 发布日期真实性 | 必须来自真实搜索结果，不能编造日期 |
| URL 真实性 | URL 必须来自搜索引擎返回结果 |

**禁止行为**：
- ❌ 编造不存在的大模型版本（如 "Claude 4"、"GPT-5"、"Gemini 3.0"）
- ❌ 编造虚假的发布日期
- ❌ 生成虚构的 URL（如 `https://anthropic.com/news/claude-4-opus-4`）

## 内容提取规则

### L0 层（标题/摘要）

**提取内容**：
- 标题
- 来源类型（论文/代码/文档）
- 摘要
- 模型/框架名称
- GitHub stars（如有）

**Token 估算**：每条结果约 70 Token

### L1 层（正文片段）

**触发条件**：
- L0 相关性评分 > 65

**提取内容**：
- 摘要全文（论文）
- README 摘要（代码）
- 模型说明（Hugging Face）
- 更新时间

**Token 限制**：每页约 500 Token

### L2 层（全文）

**触发条件**：
- intent_type = tutorial 或 reference
- L1 评分 > 75

**提取内容**：
- 论文方法部分
- 代码示例
- API 文档

## 过滤排序规则

### 过滤规则

| 规则 | 条件 | 处理 |
|---|---|---|
| 去重 | 标题相同 | 保留评分最高 |
| 过时 | 发表年份 > 2 年（AI 领域） | 降权 |
| 低活跃 | GitHub stars < 100 | 降权 |
| 非相关 | 来源类型与意图不符 | 降权 |

### 排序权重

| 因素 | 权重 | 说明 |
|---|---|---|
| 相关性 | 30% | 与意图关键词的匹配度 |
| 可信度 | 30% | 来源可信度 |
| 新鲜度 | 25% | AI 领域时间敏感度高 |
| 技术影响力 | 15% | GitHub stars / 论文引用 |

### 来源优先级

| 来源类型 | 可信度基准 | 说明 |
|---|---|---|
|顶级 AI 会议 | 90-100 | NeurIPS, ICML, ICLR, CVPR |
|预印本平台 | 75-85 | arXiv |
|官方 AI 公司 | 80-90 | OpenAI, Anthropic, DeepMind |
|模型平台 | 70-85 | Hugging Face |
|代码仓库（高活跃） | 65-80 | GitHub（stars > 1000） |
|代码仓库（中等） | 50-65 | GitHub（stars 100-1000） |
|技术博客 | 40-55 | Medium, 个人博客 |

## 特殊处理

### 意图类型分流

AI 领域搜索需要区分意图类型：

| intent_type | 优先来源 | 处理 |
|---|---|---|
| `news` | arXiv, Papers With Code | 最新论文 |
| `tutorial` | GitHub, Hugging Face, 官方文档 | 实践教程 |
| `reference` | arXiv, 官方文档 | 论文 + API |
| `troubleshooting` | GitHub Issues, Stack Overflow | 问题解决 |

### 模型版本匹配

当用户指定模型版本时：

```json
{
  "constraints": {
    "model": "GPT-4",
    "version": "turbo"
  }
}
```

**查询调整**：
- 添加版本限定：`GPT-4 turbo`
- 过滤不匹配版本

## 示例

### 输入示例

用户输入：`LLM 微调方法`

### 意图解析结果

```json
{
  "core_topic": "LLM fine-tuning",
  "intent_type": "tutorial",
  "constraints": {
    "domain": "AI",
    "content_type": "method"
  },
  "suggested_keywords": ["LLM", "fine-tuning", "微调", "LoRA", "PEFT", "instruction tuning"],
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
      "query": "LLM fine-tuning methods 2024"
    },
    {
      "type": "academic",
      "query": "site:arxiv.org LLM fine-tuning 2024"
    },
    {
      "type": "technical",
      "query": "site:huggingface.co fine-tuning LLM"
    },
    {
      "type": "technical",
      "query": "site:github.com LLM fine-tuning LoRA"
    },
    {
      "type": "expansion",
      "query": "PEFT LoRA instruction tuning"
    }
  ],
  "query_count": 5
}
```

### 执行结果

```json
{
  "raw_results": 30,
  "after_dedup": 25,
  "after_filter": 15,
  "final_results": [
    {
      "title": "LoRA: Low-Rank Adaptation of Large Language Models",
      "url": "https://arxiv.org/abs/2106.09685",
      "domain": "arxiv.org",
      "source_type": "paper",
      "authors": ["Edward Hu", "et al."],
      "year": 2021,
      "citation_count": 3000,
      "summary": "LoRA 低秩适应方法...",
      "relevance_score": 90,
      "credibility_base": 80
    },
    {
      "title": "Hugging Face PEFT Documentation",
      "url": "https://huggingface.co/docs/peft",
      "domain": "huggingface.co",
      "source_type": "docs",
      "summary": "PEFT 参数高效微调文档...",
      "relevance_score": 85,
      "credibility_base": 80
    },
    {
      "title": "LoRA Implementation",
      "url": "https://github.com/microsoft/LoRA",
      "domain": "github.com",
      "source_type": "code",
      "stars": 5000,
      "summary": "LoRA 官方实现...",
      "relevance_score": 80,
      "credibility_base": 75
    },
    ...
  ]
}
```

## 与可信度评估器的配合

AI 搜索策略适合与以下评估器配合：

| 评估器 | 配合场景 |
|---|---|---|
| `academic` | 搜索论文时，使用学术可信度标准 |
| `dev` | 搜索代码和实现时 |
| `default` | 综合场景 |

---

> 此策略适合 AI/机器学习领域。关键词匹配自动触发，结合学术和技术资源。