---
strategy_id: "general"
name: "通用搜索策略"
description: "适合大多数场景的通用搜索策略。优先使用内置 Python 搜索引擎执行真实搜索，禁止虚构结果。"
keywords: []
priority_sources: []
exclude_sources:
  - "*.click"
  - "*.xyz"
  - "spam_sites.com"
search_operators:
  site: false
  filetype: []
  exact_match: false
  exclude: true
default_time_range: "any"
max_results: 5
token_budget: 8000
---

# 通用搜索策略（General）

## ⚠️ 重要原则

> **必须执行真实搜索，禁止虚构结果！**
>
> **搜索方式优先级**：
> 1. **内置 Python 搜索引擎**（推荐）— 使用 `search_engines/` 模块
> 2. **WebSearch 工具**（备选）— 当内置引擎不可用时使用
>
> **禁止**：使用模型知识虚构搜索结果、URL 或内容

## 适用场景

通用搜索策略适合以下场景：
- 搜索意图类型不明确或跨领域
- 用户没有指定特定的搜索偏好
- 默认策略，其他策略不匹配时使用

**典型输入示例**：
- "Python 基础教程"
- "最近 AI 领域的发展"
- "如何选择适合自己的编程语言"

## 搜索流程

```
步骤 1: 查询构建
  - 主查询：直接使用用户核心主题
  - 扩展查询：添加同义词和相关词
  - 排除查询：排除低质量来源（在搜索词中添加 -site:*.click）

步骤 2: 搜索执行 ⚠️ 必须执行真实搜索
  方式一（优先）：使用内置 Python 搜索引擎
    - 使用 Bash 执行 Python 代码调用 search_engines/ 模块
    - DuckDuckGo 免费，推荐作为默认引擎

  方式二（备选）：使用 WebSearch 工具
    - 当内置引擎因网络/依赖问题失败时使用

  禁止行为：
    - ❌ 虚构 URL
    - ❌ 使用模型知识替代搜索结果

步骤 3: 结果处理
  - 去重：相同 URL 只保留一条
  - 过滤：排除低质量来源
  - 排序：相关性优先

步骤 4: 可信度评估
  - 基于真实来源域名评估可信度
  - 基于真实发布日期评估新鲜度
```

## 使用内置搜索引擎示例

通过 Bash 工具执行 Python 代码：

```python
# 导入搜索引擎模块
from search_engines import get_engine_from_config

# 从配置文件加载引擎（自动读取代理设置）
engine = get_engine_from_config()

# 执行搜索
results = engine.search('Python asyncio 教程')

# 输出结果
for r in results:
    print(f"标题: {r.title}")
    print(f"URL: {r.url}")
    print(f"摘要: {r.snippet}")
    print(f"来源: {r.source}")
```

## 结果验证

**每次搜索后必须验证**：

| 检查项 | 验证方式 |
|--------|----------|
| URL 真实性 | URL 必须来自搜索引擎返回结果 |
| 内容真实性 | 摘要必须基于搜索片段 |
| 来源存在 | 域名必须真实存在 |

**禁止行为**：
- ❌ 生成虚构的 URL（如 `https://example.com/fake-page`）
- ❌ 使用模型知识替代搜索结果
- ❌ 编造不存在的产品版本或发布日期

## 示例

### 输入示例

用户输入：`Python 基础教程`

### 意图解析结果

```json
{
  "core_topic": "Python 基础教程",
  "intent_type": "tutorial",
  "suggested_keywords": ["Python", "教程", "基础", "入门", "tutorial"],
  "time_sensitivity": "low",
  "depth_requirement": "beginner"
}
```

### 查询生成

```json
{
  "queries": [
    {
      "type": "primary",
      "query": "Python 基础教程"
    },
    {
      "type": "expansion",
      "query": "Python 入门教程"
    },
    {
      "type": "expansion",
      "query": "Python tutorial beginner"
    },
    {
      "type": "exclude",
      "query": "Python 基础教程 -site:*.click -site:*.xyz"
    }
  ],
  "query_count": 4
}
```

### 执行结果

```json
{
  "raw_results": 15,
  "after_dedup": 12,
  "after_filter": 8,
  "final_results": [
    {
      "title": "Python 基础教程 - 菜鸟教程",
      "url": "https://www.runoob.com/python/python-tutorial.html",
      "domain": "runoob.com",
      "summary": "Python 基础教程包括 Python 介绍、环境搭建、基础语法...",
      "relevance_score": 85
    },
    {
      "title": "Python 官方教程",
      "url": "https://docs.python.org/3/tutorial/",
      "domain": "docs.python.org",
      "summary": "Python 官方提供的入门教程...",
      "relevance_score": 90
    },
    ...
  ]
}
```

## 与可信度评估器的配合

通用搜索策略适合与以下评估器配合：

| 评估器 | 配合场景 |
|---|---|---|
| `default` | 默认组合，适合大多数场景 |
| `news` | 搜索最新动态时 |
| `academic` | 搜索需要学术验证的内容时 |

---

> 此策略是默认策略，无需特定关键词触发。当其他策略不匹配时自动使用。