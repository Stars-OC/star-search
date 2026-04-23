---
evaluator_id: "default"
name: "默认可信度评估器"
description: "适用于大多数场景的默认评估器，遵循协议标准"
extends: protocol
applies_to:
  - "*"
weight_overrides: {}
domain_rules: {}
---

# 默认可信度评估器（Default）

## 适用场景

默认评估器适用于：
- 通用搜索场景
- 没有特定领域特征的内容
- 作为其他评估器的基准

## 权重配置

使用协议标准默认权重，不做调整：

| 维度 | 权重 |
|---|---|
| 来源可信度 | 30% |
| 内容新鲜度 | 25% |
| 作者权威性 | 25% |
| 引用质量 | 20% |

## 可信来源配置

### Tier 1: 最高可信度 (90-100)

| 域名 | 名称 | 基准评分 | 类型 |
|---|---|---|---|
| docs.python.org | Python 官方文档 | 95 | 官方文档 |
| developer.mozilla.org | MDN Web Docs | 92 | 官方文档 |
| react.dev | React 官方文档 | 90 | 官方文档 |
| nodejs.org | Node.js 官方 | 90 | 官方文档 |
| typescriptlang.org | TypeScript 官方 | 90 | 官方文档 |
| golang.org | Go 官方 | 90 | 官方文档 |
| rust-lang.org | Rust 官方 | 90 | 官方文档 |
| github.com | GitHub | 88 | 代码平台 |
| arxiv.org | arXiv | 85 | 学术平台 |
| wikipedia.org | Wikipedia | 82 | 百科 |

### Tier 2: 高可信度 (70-89)

| 域名 | 名称 | 基准评分 | 类型 |
|---|---|---|---|
| stackoverflow.com | Stack Overflow | 85 | 技术社区 |
| stackexchange.com | Stack Exchange | 82 | 知识社区 |
| medium.com | Medium | 72 | 博客平台 |
| dev.to | DEV Community | 72 | 技术社区 |
| reddit.com | Reddit | 70 | 社区论坛 |
| realpython.com | Real Python | 75 | 技术教程 |
| digitalocean.com | DigitalOcean | 72 | 技术教程 |

### Tier 3: 中等可信度 (50-69)

| 域名 | 名称 | 基准评分 | 说明 |
|---|---|---|---|
| csdn.net | CSDN | 55 | 广告较多 |
| juejin.cn | 掘金 | 60 | 技术社区 |
| zhihu.com | 知乎 | 55 | 综合社区 |
| blog.csdn.net | CSDN 博客 | 50 | 个人博客 |
| jianshu.com | 简书 | 50 | 博客平台 |

### 排除列表: 低可信度 (0-39)

| 域名模式 | 原因 | 基准评分 |
|---|---|---|
| *.click | 常见垃圾域名 | 10 |
| *.xyz | 常见垃圾域名 | 10 |
| *.top | 常见低质量域名 | 15 |
| *.win | 常见低质量域名 | 15 |
| content-farm.com | 内容农场 | 5 |

## 评分规则

### 来源可信度评分

```python
def evaluate_source(domain, url):
    # 1. 精确匹配可信来源
    if domain in tier_1:
        return tier_1[domain]
    if domain in tier_2:
        return tier_2[domain]
    if domain in tier_3:
        return tier_3[domain]

    # 2. 模式匹配排除列表
    if matches_pattern(domain, exclude_patterns):
        return 10

    # 3. 基于域名类型推断
    if domain.endswith('.gov'):
        return 90  # 政府网站
    if domain.endswith('.edu'):
        return 85  # 教育网站
    if domain.endswith('.org'):
        return 70  # 非营利组织
    if domain.endswith('.io'):
        return 65  # 技术创业公司

    # 4. 默认评分
    return 50
```

### 内容新鲜度评分

```python
def evaluate_freshness(publish_date, time_sensitivity="medium"):
    if not publish_date:
        return 40  # 未知时间

    age_days = (datetime.now() - publish_date).days

    if time_sensitivity == "high":
        if age_days <= 7: return 100
        if age_days <= 30: return 80
        if age_days <= 90: return 60
        return 40
    elif time_sensitivity == "medium":
        if age_days <= 30: return 100
        if age_days <= 180: return 85
        if age_days <= 365: return 70
        if age_days <= 730: return 55
        return 40
    else:  # low
        if age_days <= 365: return 90
        if age_days <= 1825: return 75
        return 60
```

### 作者权威性评分

```python
def evaluate_author(author, domain):
    if not author:
        return 50  # 未知作者

    # 1. 检查是否为官方
    if is_official_author(author, domain):
        return 90

    # 2. 检查是否为知名专家
    known_experts = [
        "Guido van Rossum", "Linus Torvalds", "Bjarne Stroustrup",
        "Dan Abramov", "Kent C. Dodds", "Ryan Dahl"
    ]
    if author in known_experts:
        return 85

    # 3. 基于来源推断
    if domain in official_domains:
        return 80  # 官方网站默认作者权威
    if domain in academic_domains:
        return 75  # 学术来源

    # 4. 默认
    return 55
```

### 引用质量评分

```python
def evaluate_references(citations, links):
    if not citations and not links:
        return 40  # 无引用

    # 1. 有正式引用列表
    if citations:
        citation_count = len(citations)
        if citation_count >= 10:
            return 80
        if citation_count >= 5:
            return 70
        if citation_count >= 1:
            return 60

    # 2. 有外部链接
    if links:
        link_count = len(links)
        if link_count >= 5:
            return 55
        if link_count >= 1:
            return 50

    return 40
```

## 综合评分计算

```python
def calculate_total_score(scores, weights):
    total = (
        scores["source_credibility"] * weights["source_credibility"] / 100 +
        scores["content_freshness"] * weights["content_freshness"] / 100 +
        scores["author_authority"] * weights["author_authority"] / 100 +
        scores["reference_quality"] * weights["reference_quality"] / 100
    )
    return round(total)

def get_grade(score):
    if score >= 80: return "A"
    if score >= 60: return "B"
    if score >= 40: return "C"
    return "D"
```

## 示例

### 评估示例 1：官方文档

**输入**：
```json
{
  "url": "https://docs.python.org/3/library/asyncio.html",
  "domain": "docs.python.org",
  "publish_date": "2026-03-01",
  "author": "Python Software Foundation"
}
```

**评估结果**：
```json
{
  "scores": {
    "source_credibility": {"score": 95, "level": "A", "reason": "Python 官方文档"},
    "content_freshness": {"score": 90, "level": "A", "reason": "近期更新"},
    "author_authority": {"score": 95, "level": "A", "reason": "官方机构"},
    "reference_quality": {"score": 80, "level": "B", "reason": "标准库文档"}
  },
  "total_score": 91,
  "grade": "A"
}
```

### 评估示例 2：技术博客

**输入**：
```json
{
  "url": "https://medium.com/@user/asyncio-tutorial",
  "domain": "medium.com",
  "publish_date": "2025-06-15",
  "author": "普通开发者"
}
```

**评估结果**：
```json
{
  "scores": {
    "source_credibility": {"score": 72, "level": "B", "reason": "Medium 平台"},
    "content_freshness": {"score": 70, "level": "B", "reason": "约一年前"},
    "author_authority": {"score": 55, "level": "C", "reason": "普通作者"},
    "reference_quality": {"score": 50, "level": "C", "reason": "未知引用情况"}
  },
  "total_score": 62,
  "grade": "B"
}
```

### 评估示例 3：低质量来源

**输入**：
```json
{
  "url": "https://spam.click/article",
  "domain": "spam.click",
  "publish_date": null,
  "author": null
}
```

**评估结果**：
```json
{
  "scores": {
    "source_credibility": {"score": 10, "level": "D", "reason": "垃圾域名"},
    "content_freshness": {"score": 40, "level": "C", "reason": "时间未知"},
    "author_authority": {"score": 50, "level": "C", "reason": "作者未知"},
    "reference_quality": {"score": 40, "level": "C", "reason": "引用未知"}
  },
  "total_score": 22,
  "grade": "D"
}
```

---

> 此评估器是默认评估器，适用于大多数场景。