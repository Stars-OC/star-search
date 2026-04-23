# 自定义模块指南

本指南说明如何创建自定义的搜索策略和可信度评估器。

---

## 自定义搜索策略

### 步骤 1：创建策略文件

复制模板文件：

```bash
cp strategies/_template.md strategies/custom/my_strategy.md
```

### 步骤 2：填写基本信息

编辑 `strategies/custom/my_strategy.md`：

```yaml
---
strategy_id: "my_strategy"
name: "我的自定义策略"
description: "描述这个策略的用途"
keywords:
  - "关键词1"
  - "关键词2"
priority_sources:
  - "docs.example.com"
exclude_sources:
  - "spam.com"
search_operators:
  site: true
  filetype: ["pdf"]
  exact_match: false
  exclude: true
default_time_range: "last_year"
max_results: 5
token_budget: 8000
---
```

### 步骤 3：定义查询模板

在策略文件中添加查询模板：

```markdown
## 查询模板

### 主查询
{core_topic} 教程

### 站点限定
site:docs.example.com {topic}

### 排除查询
{topic} -site:spam.com
```

### 步骤 4：注册策略

编辑 `config/strategy_registry.yaml`：

```yaml
strategies:
  # ... 其他策略 ...

  - id: "my_strategy"
    name: "我的自定义策略"
    path: "strategies/custom/my_strategy.md"
    description: "描述"
    keywords:
      - "关键词1"
    priority: 3
```

---

## 自定义可信度评估器

### 步骤 1：创建评估器文件

复制模板文件：

```bash
cp evaluators/_template.md evaluators/custom/my_evaluator.md
```

### 步骤 2：填写基本信息

编辑 `evaluators/custom/my_evaluator.md`：

```yaml
---
evaluator_id: "my_evaluator"
name: "我的自定义评估器"
description: "描述评估器的用途"
extends: protocol  # 必须继承协议

applies_to:
  - "my_domain"

weight_overrides:
  source_credibility: 35
  content_freshness: 20
  author_authority: 25
  reference_quality: 20

domain_rules:
  # 自定义规则
---
```

### 步骤 3：定义可信来源

```yaml
domain_rules:
  trusted_sources:
    tier_1:
      - domain: "docs.example.com"
        name: "Example 官方文档"
        score: 95
    tier_2:
      - domain: "community.example.com"
        name: "Example 社区"
        score: 75
```

### 步骤 4：注册评估器

编辑 `config/evaluator_registry.yaml`：

```yaml
evaluators:
  # ... 其他评估器 ...

  - id: "my_evaluator"
    name: "我的自定义评估器"
    path: "evaluators/custom/my_evaluator.md"
    description: "描述"
    keywords:
      - "关键词"
    priority: 3
```

---

## 自定义可信来源

用户可以在 `config/trusted_sources.yaml` 中添加自定义来源：

```yaml
user_custom:
  # 公司内部文档
  - domain: "internal.company.com"
    name: "公司内部文档"
    category: "internal"
    score: 95

  # 团队知识库
  - domain: "wiki.team.com"
    name: "团队 Wiki"
    category: "internal"
    score: 90

  # 合作伙伴文档
  - domain: "docs.partner.com"
    name: "合作伙伴文档"
    category: "partner"
    score: 80
```

---

## 最佳实践

### 策略设计

1. **明确场景**：策略应该针对特定场景设计
2. **关键词覆盖**：覆盖该场景的常见关键词
3. **来源选择**：选择领域内的权威来源
4. **避免冲突**：与现有策略的关键词不冲突

### 评估器设计

1. **继承协议**：必须继承 `protocol.md`
2. **权重合理**：权重总和必须为 100%
3. **规则简洁**：规则应该易于理解和维护
4. **可测试**：规则应该可以验证效果

### 配置管理

1. **版本控制**：将自定义配置纳入版本控制
2. **文档记录**：记录每个自定义项的原因
3. **定期审查**：定期审查和更新配置

---

## 示例：企业内部搜索策略

### 策略文件

```yaml
---
strategy_id: "enterprise"
name: "企业内部搜索策略"
description: "搜索企业内部知识库和文档"
keywords:
  - "内部"
  - "公司"
  - "团队"
priority_sources:
  - "confluence.company.com"
  - "wiki.company.com"
  - "docs.internal.company.com"
exclude_sources:
  - "*.click"
  - "*.xyz"
search_operators:
  site: true
  filetype: []
  exact_match: false
  exclude: true
default_time_range: "any"
max_results: 10
token_budget: 10000
---

# 企业内部搜索策略

## 适用场景
- 搜索公司内部文档
- 查找团队知识库内容
- 获取内部流程和规范

## 查询模板
site:confluence.company.com {topic}
site:wiki.company.com {topic}
```

### 评估器文件

```yaml
---
evaluator_id: "enterprise"
name: "企业内部评估器"
description: "评估企业内部文档的可信度"
extends: protocol
applies_to:
  - "enterprise"
weight_overrides:
  source_credibility: 50  # 内部来源权威性最重要
  content_freshness: 20
  author_authority: 20
  reference_quality: 10
domain_rules:
  trusted_sources:
    tier_1:
      - domain: "confluence.company.com"
        name: "公司 Confluence"
        score: 95
      - domain: "wiki.company.com"
        name: "公司 Wiki"
        score: 95
      - domain: "docs.internal.company.com"
        name: "内部文档站"
        score: 90
---
```

---

> 通过自定义模块，可以扩展 Star Search 以适应特定需求。