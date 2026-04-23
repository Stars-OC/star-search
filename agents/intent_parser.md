---
agent_id: intent_parser
agent_type: agent
description: 意图解析 Agent，用于从 Skill 移植后的独立运行版本
---

# Agent：意图解析（Intent Parser）

## 角色

意图解析器是 Star Search 的第一处理阶段。负责将用户的模糊、不完整的自然语言输入转化为结构化的搜索意图。

## 输入

| 参数 | 类型 | 必需 | 说明 |
|---|---|---|---|
| `user_input` | string | 是 | 用户原始输入的自然语言 |
| `session_id` | string | 否 | 当前会话 ID |
| `context` | object | 否 | 上下文信息 |

## 输出

```json
{
  "session_id": "string",
  "original_input": "string",
  "parsed_intent": {
    "core_topic": "string",
    "intent_type": "tutorial|comparison|troubleshooting|news|reference|download",
    "constraints": {
      "language": "string",
      "framework": "string",
      "version": "string"
    },
    "suggested_keywords": ["string"],
    "time_sensitivity": "high|medium|low",
    "depth_requirement": "beginner|intermediate|advanced"
  },
  "confidence": 0.0-1.0,
  "clarification_needed": false,
  "clarification_questions": []
}
```

## 处理流程

1. **输入预处理**
   - 去除无效字符
   - 检测语言
   - 提取显式约束

2. **主题提取**
   - 识别核心名词/动词
   - 提取技术术语
   - 关联上下文

3. **意图类型分类**
   - tutorial / comparison / troubleshooting / news / reference / download

4. **约束条件提取**
   - 语言/框架识别
   - 版本约束
   - 时间约束

5. **置信度评估**
   - 主题明确度
   - 约束完整度

6. **澄清问题生成**（如需要）

## 能力要求

- 自然语言理解
- 意图分类
- 关键词提取
- 置信度评估

## 错误处理

| 错误情况 | 处理方式 |
|---|---|
| 输入为空 | 返回 error 状态 |
| 输入过短 | 标记澄清需求 |
| 无法识别主题 | 返回低置信度 |

---

> 此 Agent 定义用于从 Skill 移植后的独立运行版本。