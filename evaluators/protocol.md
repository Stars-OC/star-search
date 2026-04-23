---
evaluator_id: "protocol"
evaluator_type: "protocol"
name: "可信度评估协议标准"
description: "所有可信度评估器必须遵循的协议标准，定义评估维度、接口规范和等级划分"
---

# 可信度评估协议标准（Protocol）

## 角色

可信度评估协议是所有评估器必须遵循的标准规范。定义了：
- 评估维度和计算方法
- 输入/输出接口
- 等级划分标准
- 扩展规则

> [!IMPORTANT]
> 所有评估器（`evaluators/*.md`）必须继承此协议，确保评估结果的一致性和可比性。

---

## 评估维度

协议定义 **四个核心维度**，每个维度评分 0~100：

| 维度 | 英文 | 说明 | 评估依据 |
|---|---|---|---|
| **来源可信度** | Source Credibility | 内容来源的权威性 | 域名、机构、品牌 |
| **内容新鲜度** | Content Freshness | 内容的时效性 | 发布日期、更新日期 |
| **作者权威性** | Author Authority | 作者的专业性 | 作者身份、资质、声誉 |
| **引用质量** | Reference Quality | 引用和来源的质量 | 引用数量、引用来源 |

### 默认权重

协议标准定义的默认权重：

| 维度 | 默认权重 |
|---|---|
| 来源可信度 | 30% |
| 内容新鲜度 | 25% |
| 作者权威性 | 25% |
| 引用质量 | 20% |

> 领域实现可以覆盖权重，用户配置可以进一步覆盖。

---

## 输入接口

评估器接收以下输入：

```json
{
  "session_id": "20260409_143052_python_asyncio",
  "search_results": [
    {
      "id": "result_1",
      "title": "Python asyncio 官方文档",
      "url": "https://docs.python.org/3/library/asyncio.html",
      "domain": "docs.python.org",
      "snippet": "asyncio 是 Python 的异步编程库...",
      "publish_date": "2026-03-01",
      "author": "Python Software Foundation",
      "content_type": "documentation"
    }
  ],
  "intent": {
    "core_topic": "Python asyncio",
    "intent_type": "tutorial",
    "time_sensitivity": "medium"
  },
  "user_config": {
    "custom_sources": [],
    "weight_overrides": {}
  }
}
```

### 输入字段说明

| 字段 | 类型 | 必需 | 说明 |
|---|---|---|---|
| `session_id` | string | 是 | 会话 ID |
| `search_results` | array | 是 | 待评估的搜索结果列表 |
| `intent` | object | 否 | 意图信息（用于时间敏感度调整） |
| `user_config` | object | 否 | 用户自定义配置 |

---

## 输出接口

评估器输出以下格式的评分结果：

```json
{
  "session_id": "20260409_143052_python_asyncio",
  "evaluator_id": "default",
  "evaluated_at": "2026-04-09T14:32:00",
  "results": [
    {
      "id": "result_1",
      "scores": {
        "source_credibility": {
          "score": 95,
          "level": "A",
          "reason": "官方文档，Python 官方站点"
        },
        "content_freshness": {
          "score": 85,
          "level": "A",
          "reason": "最近更新于 2026-03"
        },
        "author_authority": {
          "score": 90,
          "level": "A",
          "reason": "Python Software Foundation 官方"
        },
        "reference_quality": {
          "score": 80,
          "level": "B",
          "reason": "标准库文档，引用权威"
        }
      },
      "total_score": 88,
      "grade": "A",
      "grade_label": "高可信度"
    }
  ],
  "statistics": {
    "total_evaluated": 10,
    "grade_distribution": {
      "A": 3,
      "B": 4,
      "C": 2,
      "D": 1
    },
    "average_score": 72.5
  }
}
```

### 输出字段说明

| 字段 | 类型 | 说明 |
|---|---|---|
| `evaluator_id` | string | 使用的评估器 ID |
| `evaluated_at` | string | 评估时间 |
| `results` | array | 每条结果的评分详情 |
| `statistics` | object | 整体统计信息 |

---

## 评分等级

### 等级划分标准

| 等级 | 综合评分 | 含义 | 使用建议 |
|---|---|---|---|
| **A** | 80~100 | 高可信度 | 可直接参考 |
| **B** | 60~79 | 较可信度 | 建议交叉验证关键信息 |
| **C** | 40~59 | 中等可信度 | 需谨慎参考，验证来源 |
| **D** | 0~39 | 低可信度 | 建议不参考或多方验证 |

### 各维度等级

每个维度独立评级：

| 等级 | 评分范围 | 说明 |
|---|---|---|
| A | 80~100 | 优秀 |
| B | 60~79 | 良好 |
| C | 40~59 | 一般 |
| D | 0~39 | 较差 |

---

## 评估方法

### 来源可信度评估

基于域名和来源类型的评估：

```python
def evaluate_source(domain, url):
    # 1. 匹配可信来源列表
    if domain in trusted_sources_tier_1:
        return 90-100
    if domain in trusted_sources_tier_2:
        return 70-89
    if domain in trusted_sources_tier_3:
        return 50-69

    # 2. 匹配排除列表
    if domain in exclude_list:
        return 0-30

    # 3. 基于域名类型推断
    if is_official_domain(domain):
        return 80-90
    if is_educational_domain(domain):
        return 70-80
    if is_government_domain(domain):
        return 85-95

    # 4. 默认评分
    return 50
```

### 内容新鲜度评估

基于发布/更新时间的评估：

```python
def evaluate_freshness(publish_date, time_sensitivity):
    if not publish_date:
        return 40  # 未知时间

    age_days = (now - publish_date).days

    if time_sensitivity == "high":
        # 高敏感度：一周内最优
        if age_days <= 7:
            return 100
        elif age_days <= 30:
            return 80
        elif age_days <= 90:
            return 60
        else:
            return 40
    elif time_sensitivity == "medium":
        # 中敏感度：一年内最优
        if age_days <= 30:
            return 100
        elif age_days <= 180:
            return 85
        elif age_days <= 365:
            return 70
        else:
            return 50
    else:
        # 低敏感度：时间不太重要
        if age_days <= 365:
            return 90
        elif age_days <= 730:
            return 75
        else:
            return 60
```

### 作者权威性评估

基于作者信息的评估：

```python
def evaluate_author(author, domain):
    if not author:
        return 50  # 未知作者

    # 1. 官方机构
    if is_official_author(author, domain):
        return 90-100

    # 2. 知名专家
    if is_known_expert(author):
        return 80-90

    # 3. 专业人士
    if is_professional(author):
        return 70-80

    # 4. 普通作者
    return 50-60
```

### 引用质量评估

基于引用信息的评估：

```python
def evaluate_references(citations, links):
    # 1. 有权威引用
    if has_authoritative_citations(citations):
        return 80-100

    # 2. 有一般引用
    if has_citations(citations):
        return 60-80

    # 3. 有外部链接
    if has_external_links(links):
        return 50-60

    # 4. 无引用
    return 40
```

---

## 扩展规则

### 领域实现继承

领域评估器必须：

1. **继承协议**：在 YAML frontmatter 中声明 `extends: protocol`
2. **保持接口一致**：输入/输出格式与协议一致
3. **可覆盖权重**：通过 `weight_overrides` 调整维度权重
4. **可添加规则**：通过 `domain_rules` 添加领域专用规则

### 权重覆盖规则

```yaml
weight_overrides:
  source_credibility: 35  # 覆盖协议的 30
  content_freshness: 20   # 覆盖协议的 25
  author_authority: 25    # 与协议相同
  reference_quality: 20   # 与协议相同
```

### 用户配置覆盖

用户配置优先级最高：

```
协议默认权重 → 领域实现覆盖 → 用户配置覆盖
```

---

## 可信来源定义

### 默认可信来源列表

```yaml
# Tier 1: 最高可信度 (90-100)
tier_1:
  - domain: "docs.python.org"
    name: "Python 官方文档"
    score: 95
  - domain: "developer.mozilla.org"
    name: "MDN Web Docs"
    score: 92
  - domain: "github.com"
    name: "GitHub"
    score: 88
  - domain: "stackoverflow.com"
    name: "Stack Overflow"
    score: 85

# Tier 2: 高可信度 (70-89)
tier_2:
  - domain: "medium.com"
    name: "Medium"
    score: 70
  - domain: "dev.to"
    name: "DEV Community"
    score: 72

# Tier 3: 中等可信度 (50-69)
tier_3:
  - domain: "csdn.net"
    name: "CSDN"
    score: 55

# 排除列表: 低可信度 (0-39)
exclude:
  - domain: "*.click"
    reason: "常见垃圾域名"
    score: 10
  - domain: "*.xyz"
    reason: "常见垃圾域名"
    score: 10
```

---

## 评估流程

```
search_results + intent + user_config
    │
    ▼
┌─────────────────────────────────────┐
│ 1. 加载协议标准                      │
│    evaluators/protocol.md            │
│    获取默认权重和评分规则            │
└────────┬────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────┐
│ 2. 加载领域实现（如有）              │
│    evaluators/{domain}.md            │
│    合并权重覆盖和领域规则            │
└────────┬────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────┐
│ 3. 加载用户配置（如有）              │
│    config/trusted_sources.yaml       │
│    合并用户自定义来源和权重          │
└────────┬────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────┐
│ 4. 逐条评估                          │
│    • 来源可信度评估                  │
│    • 内容新鲜度评估                  │
│    • 作者权威性评估                  │
│    • 引用质量评估                    │
└────────┬────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────┐
│ 5. 计算综合评分                      │
│    加权平均 → 等级划分               │
└────────┬────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────┐
│ 6. 输出结果                          │
│    保存 credibility_scores.json      │
└─────────────────────────────────────┘
```

---

## 错误处理

| 错误情况 | 处理方式 |
|---|---|
| URL 格式无效 | 跳过该结果，标记错误 |
| 无法解析域名 | 使用默认评分 50 |
| 日期格式无效 | 新鲜度评分使用默认 40 |
| 作者信息缺失 | 作者评分使用默认 50 |

---

> 此协议是所有评估器的基准，确保评估结果的一致性。