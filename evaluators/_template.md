---
evaluator_id: "_template"
name: "可信度评估器模板"
description: "新建评估器时复制此模板并填写内容"
extends: protocol
---

# 可信度评估器模板

> 使用说明：复制此文件到 evaluators/{your_evaluator_id}.md，填写以下内容。

## 基本信息

```yaml
---
evaluator_id: "{your_evaluator_id}"
name: "{评估器名称}"
description: "{评估器描述}"
extends: protocol                    # 必须继承协议

# 适用领域（用于自动匹配）
applies_to:
  - "{domain_1}"
  - "{domain_2}"

# 权重覆盖（可选，覆盖协议默认权重）
weight_overrides:
  source_credibility: 30            # 来源可信度权重
  content_freshness: 25             # 内容新鲜度权重
  author_authority: 25              # 作者权威性权重
  reference_quality: 20             # 引用质量权重

# 领域专用评分规则
domain_rules:
  # 规则定义...
---
```

## 领域说明

描述此评估器的适用场景：
- 适用于哪些领域/场景
- 与其他评估器的区别
- 特殊评估逻辑

## 权重调整说明

解释为什么调整权重：

| 维度 | 协议默认 | 本评估器 | 调整原因 |
|---|---|---|---|
| 来源可信度 | 30% | {n}% | {原因} |
| 内容新鲜度 | 25% | {n}% | {原因} |
| 作者权威性 | 25% | {n}% | {原因} |
| 引用质量 | 20% | {n}% | {原因} |

## 领域专用规则

### 来源可信度规则

```yaml
# 领域专用可信来源
trusted_sources:
  tier_1:
    - domain: "{domain_1}"
      name: "{name}"
      score: 95
  tier_2:
    - domain: "{domain_2}"
      name: "{name}"
      score: 75

# 领域专用排除来源
exclude_sources:
  - domain: "{spam_domain}"
    reason: "{reason}"
```

### 新鲜度规则调整

```yaml
freshness_rules:
  high_sensitivity_days: 30    # 高敏感度：30天内满分
  medium_sensitivity_days: 180 # 中敏感度：180天内满分
  low_sensitivity_days: 365    # 低敏感度：365天内满分
```

### 作者权威性规则

```yaml
author_rules:
  # 领域专家加分
  known_experts:
    - name: "{expert_name}"
      bonus: +15
  # 官方机构
  official_organizations:
    - name: "{org_name}"
      bonus: +20
```

### 引用质量规则

```yaml
reference_rules:
  # 引用数量加分
  citation_bonus:
    - min_citations: 100
      bonus: +15
    - min_citations: 50
      bonus: +10
    - min_citations: 10
      bonus: +5
  # 权威引用加分
  authoritative_citations:
    - source: "{source}"
      bonus: +10
```

## 评估流程

```
输入 → 加载协议 → 合并领域规则 → 合并用户配置 → 评估 → 输出
```

## 示例

### 输入示例

```json
{
  "search_results": [
    {
      "id": "result_1",
      "title": "示例标题",
      "url": "https://example.com/article",
      "domain": "example.com"
    }
  ]
}
```

### 评估输出

```json
{
  "evaluator_id": "{your_evaluator_id}",
  "results": [
    {
      "id": "result_1",
      "scores": {
        "source_credibility": {"score": 75, "level": "B"},
        "content_freshness": {"score": 80, "level": "A"},
        "author_authority": {"score": 70, "level": "B"},
        "reference_quality": {"score": 65, "level": "B"}
      },
      "total_score": 73,
      "grade": "B"
    }
  ]
}
```

---

## 注意事项

- 评估器必须继承 `protocol.md`
- 权重总和必须为 100%
- 保持输出格式与协议一致
- 领域规则不应过于复杂，便于理解和维护