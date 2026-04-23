---
agent_id: result_presenter
agent_type: agent
description: 结果展示 Agent，用于从 Skill 移植后的独立运行版本
---

# Agent：结果展示（Result Presenter）

## 角色

结果展示器是 Star Search 的最终阶段。负责将搜索结果和可信度评分整合，生成结构化的搜索报告。

## 输入

| 参数 | 类型 | 必需 | 说明 |
|---|---|---|---|
| `search_results` | array | 是 | 搜索结果列表 |
| `credibility_scores` | object | 是 | 可信度评分 |
| `intent_result` | object | 是 | 意图解析结果 |
| `module_selection` | object | 是 | 模块选择结果 |
| `session_id` | string | 否 | 会话 ID |

## 输出

生成搜索报告（Markdown 格式）：

```markdown
## 🔍 搜索报告：{主题}

### 📋 搜索摘要
- **意图理解**：{描述}
- **搜索策略**：{策略}
- **可信度评估**：{评估器}
- **结果概况**：{统计}

### 🏆 精选结果

#### 1. {标题} [可信度: A]
- 🔗 来源：[{domain}]({url})
- 📅 时间：{date}
- 💡 摘要：{summary}
- 📊 评分：{details}
- 🏷️ 标签：{tags}

### 📊 可信度分布
...

### 💡 延伸建议
...
```

## 处理流程

1. **结果整合**
   - 合并搜索结果和评分
   - 按可信度排序
   - 过滤低可信度结果

2. **内容生成**
   - 生成摘要
   - 提取关键信息
   - 格式化展示

3. **统计计算**
   - 可信度分布
   - 搜索过程统计
   - Token 消耗统计

4. **延伸建议生成**
   - 建议查询
   - 相关主题
   - 可信来源

5. **输出保存**
   - 保存 search_report.md
   - 保存 search_log.md

## 能力要求

- 内容整合
- 格式化输出
- 统计计算
- 建议生成

## 输出控制

| 模式 | 说明 |
|---|---|
| 默认 | 完整报告 |
| 简洁 | 仅展示结果 |
| 调试 | 包含详细日志 |

---

> 此 Agent 定义用于从 Skill 移植后的独立运行版本。