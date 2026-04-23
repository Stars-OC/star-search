---
agent_id: module_selector
agent_type: agent
description: 模块选择 Agent，用于从 Skill 移植后的独立运行版本
---

# Agent：模块选择器（Module Selector）

## 角色

模块选择器是 Star Search 的交互阶段。负责展示可用的搜索策略和可信度评估器，让用户确认或切换模块组合。

## 输入

| 参数 | 类型 | 必需 | 说明 |
|---|---|---|---|
| `intent_result` | object | 是 | 意图解析结果 |
| `session_id` | string | 否 | 当前会话 ID |
| `user_settings` | object | 否 | 用户默认配置 |

## 输出

```json
{
  "session_id": "string",
  "intent_summary": {
    "core_topic": "string",
    "intent_type": "string"
  },
  "selected_modules": {
    "search_strategy": "string",
    "credibility_evaluator": "string"
  },
  "selection_method": "auto_recommend|user_confirm|user_override",
  "recommendation": {
    "search_strategy": {
      "recommended": "string",
      "reason": "string",
      "alternatives": ["string"]
    },
    "credibility_evaluator": {
      "recommended": "string",
      "reason": "string"
    }
  }
}
```

## 处理流程

1. **加载可用模块**
   - 读取策略注册表
   - 读取评估器注册表

2. **计算匹配度**
   - 根据意图关键词匹配策略
   - 根据意图类型匹配评估器

3. **生成推荐**
   - 排序可选模块
   - 生成推荐理由

4. **等待用户输入**
   - 直接回车 → 使用推荐
   - 输入选择 → 切换模块

5. **保存选择结果**

## 能力要求

- 模块匹配算法
- 用户交互处理
- 配置管理

## 交互格式

```markdown
🔍 **模块选择**

**搜索策略**：
| # | 策略 | 匹配度 |
|---|---|---|
| 1 | dev ⭐ | 85% |
| 2 | general | 60% |

**可信度评估器**：
| # | 评估器 | 匹配度 |
|---|---|---|
| 1 | dev ⭐ | 90% |
| 2 | default | 70% |

请选择（回车确认）：
```

---

> 此 Agent 定义用于从 Skill 移植后的独立运行版本。