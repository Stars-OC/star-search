---
module_id: module_selector
module_type: fixed
description: 展示可用的搜索策略和可信度评估器，供用户选择或确认。读取用户默认配置，提供交互式选择界面。后续搜索将优先使用内置 Python 搜索引擎执行真实搜索。
---

# 模块：模块选择器（Module Selector）

## ⚠️ 重要原则

> **后续搜索必须执行真实搜索，禁止虚构结果！**
>
> **搜索方式优先级**：
> 1. **内置 Python 搜索引擎**（推荐）— 使用 `search_engines/` 模块
> 2. **WebSearch 工具**（备选）— 当内置引擎不可用时使用

## 角色

模块选择器是 Star Search 的交互阶段。负责展示可用的搜索策略和可信度评估器，让用户确认或切换模块组合。

## 前置检查

在模块选择前，**必须先完成配置检测**：

### 配置检测流程

```
步骤 0: 配置检测
    │
    ▼
┌─────────────────────────────────────┐
│ 检查 config/user_settings.yaml       │
│                                      │
│ ├─ 存在 → 读取配置继续               │
│ └─ 不存在 → 提示用户初始化           │
│                                      │
│ 提示内容：                           │
│ "🔧 检测到配置文件不存在             │
│  是否初始化创建默认配置？            │
│  [Y] 创建默认配置（推荐）            │
│  [N] 使用内置默认值（不保存文件）"   │
│                                      │
│ 用户选择 [Y] → 创建配置文件          │
│ 用户选择 [N] → 使用内置默认值        │
└─────────────────────────────────────┘
```

**配置检测必须等待用户确认**，不能自动跳过！

## 输入

| 参数 | 类型 | 来源 |
|---|---|---|
| `intent_result` | object | modules/intent_parser.md 输出 |
| `session_id` | string | 会话 ID |
| `user_settings` | object | config/user_settings.yaml |

## 输出

输出保存到 `sessions/{session_id}/module_selection.json`：

```json
{
  "session_id": "20260409_143052_python_asyncio",
  "intent_summary": {
    "core_topic": "Python asyncio",
    "intent_type": "tutorial"
  },
  "selected_modules": {
    "search_strategy": "dev",
    "credibility_evaluator": "dev"
  },
  "selection_method": "user_confirm",
  "recommendation": {
    "search_strategy": {
      "recommended": "dev",
      "reason": "意图包含开发框架关键词 'Python asyncio'",
      "alternatives": ["general", "academic"]
    },
    "credibility_evaluator": {
      "recommended": "dev",
      "reason": "开发类内容适合使用技术评估标准",
      "alternatives": ["default"]
    }
  },
  "available_strategies": [
    {"id": "general", "name": "通用搜索", "match_score": 60},
    {"id": "dev", "name": "开发搜索", "match_score": 85},
    {"id": "academic", "name": "学术搜索", "match_score": 30},
    {"id": "ai", "name": "AI搜索", "match_score": 20}
  ],
  "available_evaluators": [
    {"id": "default", "name": "默认评估", "match_score": 70},
    {"id": "dev", "name": "开发评估", "match_score": 90},
    {"id": "academic", "name": "学术评估", "match_score": 40},
    {"id": "news", "name": "新闻评估", "match_score": 20}
  ],
  "selected_at": "2026-04-09T14:31:05"
}
```

## 处理流程

```
intent_result.json + user_settings.yaml
    │
    ▼
┌─────────────────────────────────────┐
│ 1. 加载可用模块列表                  │
│    • 读取 strategies/ 目录           │
│    • 读取 evaluators/ 目录           │
│    • 读取注册表配置                  │
└────────┬────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────┐
│ 2. 计算匹配度                        │
│    • 根据意图关键词匹配策略          │
│    • 根据意图类型匹配评估器          │
│    • 生成推荐排序                    │
└────────┬────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────┐
│ 3. 生成交互界面                      │
│    • 展示可用模块                    │
│    • 标记推荐选项                    │
│    • 显示默认配置                    │
└────────┬────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────┐
│ 4. 等待用户输入                      │
│    • 直接回车 → 使用推荐/默认        │
│    • 输入选择 → 切换模块             │
│    • 输入 help → 显示详细说明        │
└────────┬────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────┐
│ 5. 保存选择结果                      │
│    • 保存 module_selection.json      │
│    • 更新 session_config.yaml        │
└────────┬────────────────────────────┘
```

## 交互界面模板

```markdown
🔍 **Star Search — 模块选择**

### 意图解析结果
- 核心主题：{core_topic}
- 意图类型：{intent_type}
- 置信度：{confidence}%

### 搜索策略选择
根据您的意图，推荐使用 **{recommended_strategy}**

| # | 策略 | 适用场景 | 匹配度 |
|---|---|---|---|
| 1 | general | 通用搜索，适合大多数场景 | {score}% |
| 2 | academic | 学术论文、研究资料 | {score}% |
| 3 | dev ⭐ | 开发文档、技术教程 | {score}% ★ 推荐 |
| 4 | ai | AI/机器学习相关 | {score}% |

### 可信度评估器选择
根据您的意图，推荐使用 **{recommended_evaluator}**

| # | 评估器 | 评估标准 | 匹配度 |
|---|---|---|---|
| 1 | default | 默认四维度评估 | {score}% |
| 2 | academic | 学术标准（来源/作者/引用） | {score}% |
| 3 | dev ⭐ | 技术标准（官方/社区/个人） | {score}% ★ 推荐 |
| 4 | news | 新闻标准（时效/来源/证据） | {score}% |

### 当前配置
- 默认搜索策略：`{default_strategy}`
- 默认可信度评估：`{default_evaluator}`

---

**请选择**：
- 直接回车 → 使用推荐配置（{recommended_strategy} + {recommended_evaluator}）
- 输入 `s{n} e{m}` → 选择策略 n 和评估器 m（如 `s2 e1`）
- 输入 `s:{strategy} e:{evaluator}` → 指定模块 ID（如 `s:academic e:default`）
- 输入 `help` → 显示模块详细说明

您的选择：
```

## 用户输入解析规则

| 输入格式 | 解析结果 | 示例 |
|---|---|---|
| 空输入（回车） | 使用推荐配置 | - |
| `s{n} e{m}` | 策略 n + 评估器 m | `s2 e1` → academic + default |
| `s:{id}` | 仅切换策略 | `s:ai` → ai 策略 + 当前评估器 |
| `e:{id}` | 仅切换评估器 | `e:news` → 当前策略 + news 评估器 |
| `s:{id} e:{id}` | 同时切换 | `s:academic e:academic` |
| `help` | 显示帮助 | - |
| `list` | 显示详细列表 | - |

## 模块匹配规则

### 搜索策略匹配

策略与意图类型的匹配优先级：

| 意图类型 | 推荐策略 | 匹配关键词 |
|---|---|---|
| `tutorial` | dev | "教程"、"guide"、"how to"、"入门" |
| `reference` | dev | "文档"、"API"、"docs"、"参数" |
| `troubleshooting` | dev | "报错"、"问题"、"解决"、"bug" |
| `comparison` | dev 或 general | "对比"、"比较"、"区别" |
| `news` | general | "最新"、"动态"、"新闻" |
| `download` | general | "下载"、"安装"、"获取" |

### 可信度评估器匹配

评估器与意图特征的匹配：

| 特征 | 推荐评估器 | 匹配条件 |
|---|---|---|
| 学术关键词 | academic | "论文"、"研究"、"arxiv"、"学者" |
| 技术关键词 | dev | "代码"、"框架"、"库"、"开发" |
| 新闻关键词 | news | "新闻"、"报道"、"事件"、"消息" |
| 默认/无特征 | default | 其他所有情况 |

## 模块边界

- **不执行搜索**，仅负责模块选择
- **不评估可信度**，仅选择评估器
- **输出格式固定**，后续模块可直接使用

## 错误处理

| 错误情况 | 处理方式 |
|---|---|---|
| 用户输入无效序号 | 提示重新输入，显示有效范围 |
| 模块 ID 不存在 | 提示重新输入，显示可用 ID 列表 |
| 注册表文件缺失 | 使用内置默认列表 |
| 配置文件读取失败 | 使用硬编码默认值 |

## 配置文件格式

### 用户设置（config/user_settings.yaml）

```yaml
defaults:
  search_strategy: "general"
  credibility_evaluator: "default"

search:
  max_results: 5
  token_budget: 8000
```

### 策略注册表（config/strategy_registry.yaml）

```yaml
strategies:
  - id: "general"
    name: "通用搜索策略"
    path: "strategies/general.md"
    keywords: []
  - id: "dev"
    name: "开发搜索策略"
    path: "strategies/dev.md"
    keywords: ["代码", "开发", "教程", "API", "文档"]
  - id: "academic"
    name: "学术搜索策略"
    path: "strategies/academic.md"
    keywords: ["论文", "研究", "学术", "arxiv"]
  - id: "ai"
    name: "AI搜索策略"
    path: "strategies/ai.md"
    keywords: ["AI", "机器学习", "LLM", "深度学习"]
```

### 评估器注册表（config/evaluator_registry.yaml）

```yaml
evaluators:
  - id: "default"
    name: "默认可信度评估器"
    path: "evaluators/default.md"
    keywords: []
  - id: "dev"
    name: "开发可信度评估器"
    path: "evaluators/dev.md"
    keywords: ["代码", "开发", "技术"]
  - id: "academic"
    name: "学术可信度评估器"
    path: "evaluators/academic.md"
    keywords: ["论文", "学术", "研究"]
  - id: "news"
    name: "新闻可信度评估器"
    path: "evaluators/news.md"
    keywords: ["新闻", "报道", "动态"]
```

## 示例

### 示例 1：使用推荐配置

**意图结果**：
```json
{
  "core_topic": "Python asyncio",
  "intent_type": "tutorial",
  "confidence": 92
}
```

**交互输出**：
```markdown
🔍 **Star Search — 模块选择**

### 意图解析结果
- 核心主题：Python asyncio
- 意图类型：tutorial
- 置信度：92%

### 推荐
根据您的意图，推荐使用：
- 搜索策略：**dev**（匹配度 85%）
- 可信度评估：**dev**（匹配度 90%）

请直接回车确认，或输入选择切换模块。

您的选择：[回车]
```

**最终选择**：
```json
{
  "selected_modules": {
    "search_strategy": "dev",
    "credibility_evaluator": "dev"
  },
  "selection_method": "auto_recommend"
}
```

### 示例 2：用户切换模块

**用户输入**：`s:academic e:default`

**最终选择**：
```json
{
  "selected_modules": {
    "search_strategy": "academic",
    "credibility_evaluator": "default"
  },
  "selection_method": "user_override"
}
```