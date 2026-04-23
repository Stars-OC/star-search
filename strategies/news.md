---
strategy_id: "news"
name: "新闻/时效性搜索策略"
description: "面向最新资讯和新闻报道的搜索策略，强调时效性。优先使用内置 Python 搜索引擎执行真实搜索，禁止虚构结果。"
keywords:
  - "新闻"
  - "最新"
  - "资讯"
  - "发布"
  - "动态"
  - "报道"
  - "announcement"
  - "release"
  - "latest"
  - "new"
  - "刚刚"
  - "今天"
  - "近期"
default_time_range: "month"
default_search_mode: "news"
max_results: 10
---

# 新闻/时效性搜索策略（News）

## ⚠️ 重要原则

> **必须执行真实搜索，禁止虚构结果！**
>
> **时效性查询必须使用 time_range 参数！**
>
> **新闻搜索必须使用 search_news() 方法！**

## 适用场景

新闻搜索策略适合以下场景：
- 搜索最新发布的资讯、新闻
- 查找近期发生的事件或动态
- 了解行业的最新发展趋势
- **搜索最新发布的大模型、软件版本等**

**典型输入示例**：
- "最新大语言模型"
- "2026 年 AI 新模型"
- "最近发布的 AI 新闻"
- "刚刚发布的 GPT"

## 搜索模式

本策略默认同时执行两种搜索：

1. **新闻搜索**（`search_news()`）— 获取新闻类结果
2. **普通搜索**（`search()`）— 补充非新闻来源（如官方博客）

结果按发布时间降序排列，优先展示最新内容。

### 搜索模式自动选择

```python
# 基于意图解析结果的 time_sensitivity 选择搜索模式

if time_sensitivity == "high":
    # 高时效性：同时执行新闻搜索和普通搜索
    news_results = engine.search_news(query, time_range="month")
    web_results = engine.search(query, time_range="month")
    # 合并去重，新闻结果优先
    results = merge_and_deduplicate(news_results, web_results)

elif time_sensitivity == "medium":
    # 中等时效性：仅普通搜索，限制一年内
    results = engine.search(query, time_range="year")

else:
    # 低时效性：不限时间
    results = engine.search(query)
```

## 搜索词优化

### 时间限定词

- 添加当前年月限定：`{topic} {current_month} {current_year}`
- 例如：`LLM models April 2026` 或 `AI Q2 2026`

### 时效关键词

| 语言 | 关键词 |
|------|--------|
| 英文 | latest / new / released / announced / launched / just released |
| 中文 | 最新 / 刚发布 / 新出 / 发布 / 近期 / 最近 |

### 搜索词优化示例

| 用户输入 | 优化后搜索词 |
|----------|-------------|
| "最新大模型" | `latest LLM models released April 2026` |
| "最近 AI 新闻" | `AI news announced Q2 2026` |
| "新出的 GPT" | `new GPT model launched 2026` |

## time_range 选择规则

| 用户表达 | time_range | 说明 |
|----------|------------|------|
| "最新" / "刚出" / "今天" / "刚刚" | `day` 或 `week` | 极高时效性 |
| "最近" / "近期" / "最近一个月" | `month` | 高时效性（默认） |
| "今年" / "2026 年" / "最近一年" | `year` | 中等时效性 |
| 无时间词 | `month` | 默认使用月级别 |

## 使用内置搜索引擎示例

```python
from search_engines import get_engine_from_config

engine = get_engine_from_config()

# 高时效性查询：同时执行新闻搜索和普通搜索
query = "latest LLM models released April 2026"

# 1. 新闻搜索
news_results = engine.search_news(query, time_range="month")

# 2. 普通搜索补充
web_results = engine.search(query, time_range="month")

# 3. 合并去重
all_results = merge_and_deduplicate(news_results, web_results)

for r in all_results:
    print(f"[{r.publish_date}] {r.title}")
    print(f"    URL: {r.url}")
```

## 结果处理

### 时效性过滤

- 超过 90 天的结果：可信度降权 20%
- 超过 180 天的结果：可信度降权 40%
- 无日期的结果：标注「⚠️ 无法确认时效」

### 排序规则

| 因素 | 权重 | 说明 |
|---|---|---|
| 发布时间 | 40% | 越新越高 |
| 来源可信度 | 30% | 权威媒体优先 |
| 相关性 | 20% | 与查询匹配度 |
| 内容质量 | 10% | 深度报道优先 |

## 与可信度评估器的配合

新闻搜索策略推荐与 `news` 评估器配合使用：

```yaml
# module_selection.json
{
  "strategy": "news",
  "evaluator": "news",
  "reason": "时效性查询使用新闻评估器，强调发布时间和来源权威性"
}
```

## 结果验证 ⚠️

**每次搜索后必须验证**：

| 检查项 | 验证方式 |
|--------|----------|
| 发布日期真实性 | 必须来自真实搜索结果，不能编造日期 |
| 新闻来源真实性 | URL 必须来自搜索引擎返回结果 |
| 时效性达标 | ≥60% 的结果来自最近 30 天 |

**禁止行为**：
- ❌ 编造虚假的发布日期
- ❌ 使用过时（超过 180 天）的内容作为"最新资讯"
- ❌ 生成虚构的 URL

---

> 此策略适合新闻资讯场景，强调时效性。关键词匹配自动触发。