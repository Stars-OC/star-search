---
strategy_id: "dev"
name: "开发搜索策略"
description: "面向开发者的技术文档搜索策略。优先使用内置 Python 搜索引擎执行真实搜索，禁止虚构结果。"
keywords:
  - "代码"
  - "开发"
  - "教程"
  - "API"
  - "文档"
  - "框架"
  - "库"
  - "编程"
  - "bug"
  - "报错"
  - "调试"
  - "实现"
priority_sources:
  - "docs.*.org"
  - "developer.*.com"
  - "github.com"
  - "stackoverflow.com"
  - "medium.com"
  - "dev.to"
exclude_sources:
  - "csdn.net"
  - "click.*.com"
search_operators:
  site: true
  filetype: ["md", "pdf"]
  exact_match: false
  exclude: true
default_time_range: "last_year"
max_results: 5
token_budget: 8000
---

# 开发搜索策略（Dev）

## ⚠️ 重要原则

> **必须执行真实搜索，禁止虚构结果！**
>
> **搜索方式优先级**：
> 1. **内置 Python 搜索引擎**（推荐）— 使用 `search_engines/` 模块
> 2. **WebSearch 工具**（备选）— 当内置引擎不可用时使用

## 适用场景

开发搜索策略适合以下场景：
- 搜索开发相关文档、教程、API 参考
- 解决编程问题、查找解决方案
- 查找框架、库的使用方法

**典型输入示例**：
- "Python asyncio 使用教程"
- "React hooks 怎么用"
- "Spring Boot 配置文件"
- "如何解决 asyncio 报错"

## 搜索流程

```
步骤 1: 查询构建
  - 主查询：核心主题 + 技术关键词
  - 站点限定：优先官方文档站点
  - 扩展查询：添加相关技术关键词
  - 排除查询：排除低质量技术博客

步骤 2: 搜索执行 ⚠️ 必须执行真实搜索
  方式一（优先）：使用内置 Python 搜索引擎
    - 使用 Bash 执行 Python 代码调用 search_engines/ 模块

  方式二（备选）：使用 WebSearch 工具
    - 当内置引擎因网络/依赖问题失败时使用

步骤 3: 结果处理
  - 去重、过滤、排序

步骤 4: 可信度评估
  - 基于真实来源域名评估可信度
```

## 使用内置搜索引擎示例

```python
from search_engines import get_engine_from_config

engine = get_engine_from_config()

# 搜索 Python asyncio 教程
results = engine.search('Python asyncio tutorial docs.python.org')

for r in results:
    print(f"标题: {r.title}")
    print(f"URL: {r.url}")
```

## 结果验证

| 检查项 | 验证方式 |
|--------|----------|
| URL 真实性 | URL 必须来自搜索引擎返回结果 |
| 内容真实性 | 摘要必须基于搜索片段 |

**禁止**：虚构 URL 或使用模型知识替代搜索结果

## 内容提取规则

### L0 层（标题/摘要）

**提取内容**：
- 页面标题
- URL
- 搜索结果摘要
- 技术栈识别（框架、语言、版本）
- 来源类型（官方/社区/个人）

**Token 估算**：每条结果约 60 Token

### L1 层（正文片段）

**触发条件**：
- L0 相关性评分 > 65
- 来源为官方或高可信社区

**提取内容**：
- 页面首段（前 300 字）
- 代码片段（如有）
- 版本信息
- 更新时间

**Token 限制**：每页约 600 Token

### L2 层（全文）

**触发条件**：
- intent_type = tutorial 或 troubleshooting
- L1 评分 > 75 且包含代码

**提取内容**：
- 完整代码示例
- 详细说明文档
- API 参数说明

**Token 限制**：总量不超过 token_budget

## 过滤排序规则

### 过滤规则

| 规则 | 条件 | 处理 |
|---|---|---|
| 去重 | URL 相同 | 保留评分最高 |
| 低质量 | 来源在 exclude_sources | 过滤 |
| 版本不匹配 | 版本与约束不符 | 降权 |
| 无代码 | intent_type=tutorial 但无代码 | 降权 |

### 排序权重

| 因素 | 权重 | 说明 |
|---|---|---|
| 相关性 | 35% | 与意图关键词的匹配度 |
| 可信度 | 35% | 来源可信度评分（官方优先） |
| 新鲜度 | 15% | 技术文档时效性 |
| 信息密度 | 15% | 代码示例和详细程度 |

### 来源优先级

| 来源类型 | 可信度基准 | 说明 |
|---|---|---|
| 官方文档 | 90-100 | docs.python.org, react.dev 等 |
| GitHub 官方仓库 | 85-95 | 官方仓库 README |
| Stack Overflow | 75-85 | 高赞答案 |
| GitHub 个人仓库 | 60-75 | 活跃维护的项目 |
| 技术博客（知名） | 55-70 | Medium, Dev.to |
| 技术博客（普通） | 40-55 | 个人博客 |
| 低质量来源 | < 30 | CSDN 等内容农场 |

## 特殊处理

### 版本约束处理

当用户指定版本时：

```json
{
  "constraints": {
    "language": "Python",
    "version": "3.12"
  }
}
```

**查询调整**：
- 主查询添加版本：`Python asyncio 3.12`
- 过滤不匹配版本的结果

### Troubleshooting 处理

当 intent_type = troubleshooting 时：

```
{error_message} solution
{error_message} fix
{framework} {error_type} error
```

**优先 Stack Overflow**：
```
site:stackoverflow.com {error_message}
```

## 示例

### 输入示例

用户输入：`Python asyncio 使用教程`

### 意图解析结果

```json
{
  "core_topic": "Python asyncio",
  "intent_type": "tutorial",
  "constraints": {
    "language": "Python",
    "framework": "asyncio"
  },
  "suggested_keywords": ["Python", "asyncio", "教程", "async", "coroutine"],
  "time_sensitivity": "medium",
  "depth_requirement": "beginner"
}
```

### 查询生成

```json
{
  "queries": [
    {
      "type": "primary",
      "query": "Python asyncio 教程"
    },
    {
      "type": "site_limit",
      "query": "site:docs.python.org asyncio tutorial"
    },
    {
      "type": "expansion",
      "query": "Python asyncio guide"
    },
    {
      "type": "site_limit",
      "query": "site:stackoverflow.com asyncio"
    },
    {
      "type": "exclude",
      "query": "Python asyncio 教程 -site:csdn.net"
    }
  ],
  "query_count": 5
}
```

### 执行结果

```json
{
  "raw_results": 20,
  "after_dedup": 15,
  "after_filter": 10,
  "final_results": [
    {
      "title": "asyncio — Asynchronous I/O",
      "url": "https://docs.python.org/3/library/asyncio.html",
      "domain": "docs.python.org",
      "source_type": "official",
      "summary": "Python asyncio 模块官方文档...",
      "relevance_score": 95,
      "credibility_base": 95
    },
    {
      "title": "Python Asyncio 完整教程",
      "url": "https://realpython.com/async-io-python/",
      "domain": "realpython.com",
      "source_type": "community",
      "summary": "Real Python 提供的详细教程...",
      "relevance_score": 85,
      "credibility_base": 80
    },
    ...
  ]
}
```

## 与可信度评估器的配合

开发搜索策略适合与以下评估器配合：

| 评估器 | 配合场景 |
|---|---|---|
| `dev` | 默认组合，使用技术可信度标准 |
| `default` | 不需要特殊技术验证时 |
| `academic` | 搜索技术论文时 |

---

> 此策略适合开发者搜索技术文档和解决方案。关键词匹配自动触发。