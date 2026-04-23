---
module_id: intent_parser
module_type: fixed
description: 解析用户的自然语言输入，提取结构化的搜索意图。此阶段仅解析用户想做什么，不涉及策略选择。后续搜索将优先使用内置 Python 搜索引擎执行真实搜索。
---

# 模块：意图解析（Intent Parser）

## ⚠️ 重要原则

> **后续搜索必须执行真实搜索，禁止虚构结果！**
>
> **搜索方式优先级**：
> 1. **内置 Python 搜索引擎**（推荐）— 使用 `search_engines/` 模块
> 2. **WebSearch 工具**（备选）— 当内置引擎不可用时使用

## 角色

意图解析器是 Star Search 的第一处理阶段。负责将用户的模糊、不完整的自然语言输入转化为结构化的搜索意图。

## 输入

| 参数 | 类型 | 说明 |
|---|---|---|
| `user_input` | string | 用户原始输入的自然语言 |
| `session_id` | string | 当前会话 ID |

## 输出

输出保存到 `sessions/{session_id}/intent_result.json`：

```json
{
  "session_id": "20260409_143052_python_asyncio",
  "original_input": "Python asyncio 使用教程",
  "parsed_intent": {
    "core_topic": "Python asyncio",
    "intent_type": "tutorial",
    "constraints": {
      "language": "Python",
      "framework": "asyncio",
      "content_type": "tutorial"
    },
    "suggested_keywords": ["Python", "asyncio", "教程", "tutorial", "async"],
    "time_sensitivity": "medium",
    "depth_requirement": "beginner"
  },
  "confidence": 0.92,
  "clarification_needed": false,
  "clarification_questions": [],
  "parsed_at": "2026-04-09T14:30:52"
}
```

## 输出字段说明

### parsed_intent

| 字段 | 类型 | 说明 | 示例 |
|---|---|---|---|
| `core_topic` | string | 核心主题 | "Python asyncio" |
| `intent_type` | string | 意图类型 | tutorial / comparison / troubleshooting / news / reference / download |
| `constraints` | object | 约束条件 | 语言、框架、版本等 |
| `suggested_keywords` | array | 建议关键词 | 用于搜索查询构建 |
| `time_sensitivity` | string | 时间敏感度 | high（需最新）/ medium / low |
| `depth_requirement` | string | 深度需求 | beginner / intermediate / advanced |

### confidence

置信度评分（0~1）：
- `> 0.9`：意图非常明确，可直接继续
- `0.7 ~ 0.9`：意图较明确，建议用户快速确认
- `< 0.7`：意图模糊，需生成澄清问题

### clarification_needed

布尔值，表示是否需要用户澄清。

## 处理流程

```
用户输入
    │
    ▼
┌─────────────────────────────────────┐
│ 1. 输入预处理                        │
│    • 去除无效字符                    │
│    • 检测语言（中文/英文）            │
│    • 提取显式约束（如"最新"、"2024"）│
└────────┬────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────┐
│ 2. 主题提取                          │
│    • 识别核心名词/动词               │
│    • 提取技术术语                    │
│    • 关联上下文                      │
└────────┬────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────┐
│ 3. 意图类型分类                      │
│    • tutorial（教程）                │
│    • comparison（比较）              │
│    • troubleshooting（问题排查）     │
│    • news（新闻/最新）               │
│    • reference（参考文档）           │
│    • download（下载资源）            │
└────────┬────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────┐
│ 4. 约束条件提取                      │
│    • 语言/框架识别                   │
│    • 版本约束                        │
│    • 时间约束                        │
│    • 内容类型偏好                    │
└────────┬────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────┐
│ 5. 置信度评估                        │
│    • 主题明确度                      │
│    • 约束完整度                      │
│    • 意图类型明确度                  │
└────────┬────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────┐
│ 6. 澄清问题生成（如需要）            │
│    • 置信度 < 0.7 时触发             │
│    • 生成针对性问题                  │
└────────┬────────────────────────────┘
         │
         ▼
    保存 intent_result.json
```

## 意图类型定义

| 类型 | 特征关键词 | 典型输入示例 |
|---|---|---|
| `tutorial` | "教程"、"怎么用"、"如何"、"学习" | "Python asyncio 怎么用" |
| `comparison` | "区别"、"对比"、"哪个好"、"比较" | "React 和 Vue 哪个好" |
| `troubleshooting` | "报错"、"问题"、"不工作"、"解决" | "asyncio 报错怎么解决" |
| `news` | "最新"、"最近"、"新闻"、"动态" | "最近 AI 领域有什么新进展" |
| `reference` | "文档"、"手册"、"API"、"参数" | "asyncio API 文档" |
| `download` | "下载"、"安装"、"获取"、"资源" | "Python 3.12 下载地址" |

## 澄清问题模板

当置信度低于 0.7 时，生成澄清问题：

```markdown
🔍 **意图澄清**

您的搜索意图不够明确，请补充以下信息：

1. 您想搜索的内容类型是？
   [ ] 教程/入门指南
   [ ] 官方文档/API
   [ ] 问题解决方案
   [ ] 最新动态/新闻
   [ ] 其他

2. 您的目标深度是？
   [ ] 入门级
   [ ] 进阶
   [ ] 专业级

3. 时间范围？
   [ ] 最新内容（近一个月）
   [ ] 近一年
   [ ] 不限

请回复您的选择（如 `1a 2b 3c`）或直接补充描述。
```

## 模块边界

- **仅负责意图解析**，不涉及领域识别或策略选择
- **输出格式固定**，后续模块可直接使用
- **不执行搜索**，只生成结构化的意图描述

## 错误处理

| 错误情况 | 处理方式 |
|---|---|
| 输入为空 | 返回 error 状态，提示用户重新输入 |
| 输入过短（< 3 字） | 返回 clarification_needed = true |
| 无法识别任何主题 | 返回 confidence = 0，生成澄清问题 |
| 多主题冲突 | 选择最可能的主题，标记低置信度 |

## 示例

### 示例 1：明确意图

**输入**："搜索 Python 3.12 官方文档"

**输出**：
```json
{
  "session_id": "20260409_143052_python_docs",
  "original_input": "搜索 Python 3.12 官方文档",
  "parsed_intent": {
    "core_topic": "Python 3.12",
    "intent_type": "reference",
    "constraints": {
      "language": "Python",
      "version": "3.12",
      "source_type": "official"
    },
    "suggested_keywords": ["Python", "3.12", "官方文档", "docs", "official"],
    "time_sensitivity": "low",
    "depth_requirement": "intermediate"
  },
  "confidence": 0.95,
  "clarification_needed": false,
  "clarification_questions": []
}
```

### 示例 2：模糊意图

**输入**："最近很火的框架"

**输出**：
```json
{
  "session_id": "20260409_143052_hot_framework",
  "original_input": "最近很火的框架",
  "parsed_intent": {
    "core_topic": "热门框架",
    "intent_type": "news",
    "constraints": {
      "time_range": "recent"
    },
    "suggested_keywords": ["框架", "热门", "流行", "2024", "2026"],
    "time_sensitivity": "high",
    "depth_requirement": "beginner"
  },
  "confidence": 0.55,
  "clarification_needed": true,
  "clarification_questions": [
    "您指的是哪个领域的框架？（前端/后端/AI/其他）",
    "您是想了解框架介绍还是具体使用教程？"
  ]
}
```

### 示例 3：复合意图

**输入**："比较 React 和 Vue 的性能"

**输出**：
```json
{
  "session_id": "20260409_143052_react_vue_compare",
  "original_input": "比较 React 和 Vue 的性能",
  "parsed_intent": {
    "core_topic": "React vs Vue 性能对比",
    "intent_type": "comparison",
    "constraints": {
      "subjects": ["React", "Vue"],
      "aspect": "performance",
      "content_type": "comparison"
    },
    "suggested_keywords": ["React", "Vue", "性能", "对比", "comparison", "benchmark"],
    "time_sensitivity": "medium",
    "depth_requirement": "intermediate"
  },
  "confidence": 0.88,
  "clarification_needed": false,
  "clarification_questions": []
}
```