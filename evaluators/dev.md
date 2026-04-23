---
evaluator_id: "dev"
name: "开发可信度评估器"
description: "面向开发者技术内容的评估器，强调官方文档和代码质量"
extends: protocol
applies_to:
  - "dev"
  - "coding"
  - "programming"
weight_overrides:
  source_credibility: 35
  content_freshness: 20
  author_authority: 25
  reference_quality: 20
---

# 开发可信度评估器（Dev）

## 适用场景

开发评估器适用于：
- 技术文档、API 参考
- 编程教程、代码示例
- 框架、库的使用指南
- 问题排查、解决方案

**核心特点**：
- 强调官方文档权威性
- 关注代码示例质量
- 重视版本和时效性

## 权重配置

| 维度 | 协议默认 | 本评估器 | 调整原因 |
|---|---|---|---|
| 来源可信度 | 30% | **35%** | 技术文档官方权威性更重要 |
| 内容新鲜度 | 25% | **20%** | 技术内容相对稳定 |
| 作者权威性 | 25% | 25% | 保持不变 |
| 引用质量 | 20% | 20% | 保持不变 |

## 可信来源配置

### Tier 1: 最高可信度 (90-100) — 官方文档

| 域名 | 名称 | 基准评分 | 类型 |
|---|---|---|---|
| docs.python.org | Python 官方文档 | 98 | 官方文档 |
| react.dev | React 官方 | 96 | 官方文档 |
| vuejs.org | Vue 官方 | 96 | 官方文档 |
| nodejs.org/docs | Node.js 官方 | 95 | 官方文档 |
| golang.org/doc | Go 官方 | 95 | 官方文档 |
| typescriptlang.org | TypeScript 官方 | 95 | 官方文档 |
| rust-lang.org | Rust 官方 | 95 | 官方文档 |
| docs.spring.io | Spring 官方 | 94 | 官方文档 |
| developer.android.com | Android 开发者 | 94 | 官方文档 |
| developer.apple.com | Apple 开发者 | 94 | 官方文档 |
| mongodb.com/docs | MongoDB 官方 | 92 | 官方文档 |

### Tier 2: 高可信度 (75-89) — 权威社区

| 域名 | 名称 | 基准评分 | 类型 |
|---|---|---|---|
| github.com | GitHub | 88 | 代码平台 |
| stackoverflow.com | Stack Overflow | 85 | 技术社区 |
{ | developer.mozilla.org | MDN | 92 | 技术文档 |
| realpython.com | Real Python | 82 | 技术教程 |
| digitalocean.com | DigitalOcean | 78 | 技术教程 |
| dev.to | DEV Community | 75 | 技术社区 |
| medium.com | Medium (技术) | 72 | 博客平台 |

### Tier 3: 中等可信度 (50-74) — 一般来源

| 域名 | 名称 | 基准评分 | 说明 |
|---|---|---|---|
| csdn.net | CSDN | 55 | 广告较多，质量参差 |
| juejin.cn | 掘金 | 62 | 中文技术社区 |
| zhihu.com | 知乎 | 55 | 综合社区，需验证 |
| segmentfault.com | SegmentFault | 60 | 中文技术社区 |

### 排除列表: 低可信度 (0-49)

| 域名模式 | 原因 | 基准评分 |
|---|---|---|
| *.click | 垃圾域名 | 5 |
| *.xyz | 垃圾域名 | 5 |
| 转载无来源 | 未标注来源 | 30 |
| 明显过时内容 | 版本过时 | 25 |

## 领域专用规则

### 官方文档加分

```yaml
official_domain_bonus:
  - pattern: "docs.*.org"
    bonus: +15
  - pattern: "*.{framework}.dev"
    bonus: +15
  - pattern: "developer.*.com"
    bonus: +10
```

### 代码质量加分

```yaml
code_quality_bonus:
  has_code_examples: +10      # 包含代码示例
  has_runnable_code: +15      # 包含可运行代码
  has_github_link: +5         # 包含 GitHub 链接
  has_documentation: +5       # 包含文档链接
```

### 版本时效性调整

```yaml
version_freshness:
  # 快速迭代框架（前端、AI）
  high_velocity:
    max_age_months: 12
    stale_penalty: -20
  # 稳定框架（后端、系统）
  stable:
    max_age_months: 24
    stale_penalty: -10
```

### 排除规则

```yaml
exclude_rules:
  # 无代码的技术教程
  no_code_tutorial:
    condition: "intent_type == 'tutorial' && has_code == false"
    penalty: -15
  # 明显过时
  outdated:
    condition: "content_age > version_max_age"
    penalty: -20
  # 纯转载
  pure_repost:
    condition: "is_repost && no_source_attribution"
    penalty: -25
```

## 特殊评估逻辑

### Stack Overflow 答案评估

```python
def evaluate_stackoverflow(url, content):
    base_score = 85

    # 检查答案状态
    if is_accepted_answer:
        base_score += 10
    if vote_count > 100:
        base_score += 10
    elif vote_count > 50:
        base_score += 5

    # 检查答案年龄
    if answer_age_years > 5:
        base_score -= 15  # 技术可能过时

    return min(base_score, 100)
```

### GitHub 仓库评估

```python
def evaluate_github(url, repo_info):
    base_score = 70

    # Star 数量
    if repo_info.stars > 10000:
        base_score += 20
    elif repo_info.stars > 1000:
        base_score += 15
    elif repo_info.stars > 100:
        base_score += 5

    # 最近更新
    if repo_info.last_update_days < 30:
        base_score += 10
    elif repo_info.last_update_days > 365:
        base_score -= 15

    # 官方仓库
    if is_official_repo:
        base_score += 15

    return min(base_score, 100)
```

## 示例

### 评估示例 1：官方文档

**输入**：
```json
{
  "url": "https://docs.python.org/3/library/asyncio.html",
  "domain": "docs.python.org",
  "publish_date": "2026-03-01",
  "author": "Python Software Foundation",
  "content_type": "documentation"
}
```

**评估结果**：
```json
{
  "scores": {
    "source_credibility": {"score": 98, "level": "A", "reason": "Python 官方文档"},
    "content_freshness": {"score": 95, "level": "A", "reason": "近期更新"},
    "author_authority": {"score": 98, "level": "A", "reason": "官方团队"},
    "reference_quality": {"score": 90, "level": "A", "reason": "标准库文档"}
  },
  "total_score": 96,
  "grade": "A"
}
```

### 评估示例 2：Stack Overflow

**输入**：
```json
{
  "url": "https://stackoverflow.com/questions/12345/asyncio-example",
  "domain": "stackoverflow.com",
  "publish_date": "2024-06-15",
  "author": "社区用户",
  "vote_count": 150,
  "is_accepted": true
}
```

**评估结果**：
```json
{
  "scores": {
    "source_credibility": {"score": 85, "level": "B", "reason": "Stack Overflow 高票答案"},
    "content_freshness": {"score": 75, "level": "B", "reason": "约2年前"},
    "author_authority": {"score": 70, "level": "B", "reason": "社区贡献者"},
    "reference_quality": {"score": 65, "level": "B", "reason": "有代码示例"}
  },
  "total_score": 75,
  "grade": "B"
}
```

### 评估示例 3：低质量来源

**输入**：
```json
{
  "url": "https://csdn.net/article/asyncio",
  "domain": "csdn.net",
  "publish_date": "2022-01-01",
  "author": "未知",
  "is_repost": true,
  "has_code": false
}
```

**评估结果**：
```json
{
  "scores": {
    "source_credibility": {"score": 55, "level": "C", "reason": "CSDN 平台"},
    "content_freshness": {"score": 45, "level": "C", "reason": "过时内容（4年前）"},
    "author_authority": {"score": 50, "level": "C", "reason": "作者未知"},
    "reference_quality": {"score": 35, "level": "D", "reason": "无代码示例"}
  },
  "total_score": 47,
  "grade": "C"
}
```

---

> 此评估器适用于开发者搜索技术文档和代码示例。