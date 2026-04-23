---
evaluator_id: "academic"
name: "学术可信度评估器"
description: "面向学术论文和研究资料的评估器，强调期刊级别和引用质量"
extends: protocol
applies_to:
  - "academic"
  - "research"
  - "paper"
  - "ai"  # AI 领域也常用学术标准
weight_overrides:
  source_credibility: 35
  content_freshness: 15
  author_authority: 30
  reference_quality: 20
---

# 学术可信度评估器（Academic）

## 适用场景

学术评估器适用于：
- 学术论文、研究文献
- 期刊、会议文章
- 研究综述、方法论
- 预印本平台（arXiv 等）

**核心特点**：
- 强调期刊/会议级别
- 重视作者权威性
- 关注引用质量

## 权重配置

| 维度 | 协议默认 | 本评估器 | 调整原因 |
|---|---|---|---|
| 来源可信度 | 30% | **35%** | 期刊/会议级别很重要 |
| 内容新鲜度 | 25% | **15%** | 学术研究相对稳定 |
| 作者权威性 | 25% | **30%** | 作者学术地位很关键 |
| 引用质量 | 20% | 20% | 保持不变 |

## 可信来源配置

### Tier 1: 顶级来源 (90-100)

| 来源类型 | 代表 | 基准评分 |
|---|---|---|
| **顶级期刊** | Nature, Science, Cell | 98 |
| **顶级会议 (CS)** | NeurIPS, ICML, CVPR, ACL, ICLR | 95 |
| **一级期刊** | 各领域顶刊 | 92 |
| **CCF A 类会议** | 各领域 A 类会议 | 90 |

### Tier 2: 高质量来源 (75-89)

| 来源类型 | 代表 | 基准评分 |
|---|---|---|
| **预印本平台** | arXiv, bioRxiv, SSRN | 80 |
| **知名期刊** | PLOS ONE, Scientific Reports | 78 |
| **CCF B/C 类会议** | 各领域 B/C 类会议 | 75 |
| **学术数据库** | Google Scholar, ACM DL | 75 |

### Tier 3: 一般来源 (50-74)

| 来源类型 | 代表 | 基准评分 |
|---|---|---|
| **开放获取期刊** | OA 期刊 | 60 |
| **学术博客** | 学术博客平台 | 55 |
| **学术新闻** | EurekAlert, Phys.org | 55 |

### 排除列表: 低可信度 (0-49)

| 来源类型 | 原因 | 基准评分 |
|---|---|---|
| 掠夺性期刊 | 收费发表，无审稿 | 15 |
| 非学术来源 | 非学术内容 | 20 |
| 伪造来源 | 学术欺诈 | 5 |

## 领域专用规则

### 期刊/会议加分

```yaml
venue_bonus:
  # 顶级期刊
  top_journals:
    venues: ["Nature", "Science", "Cell", "PNAS"]
    bonus: +20
  # 顶级会议
  top_conferences:
    venues: ["NeurIPS", "ICML", "CVPR", "ICLR", "ACL", "AAAI"]
    bonus: +15
  # 高影响因子
  high_impact_factor:
    condition: "impact_factor > 10"
    bonus: +10
```

### 作者权威性加分

```yaml
author_bonus:
  # 高引用学者
  highly_cited:
    condition: "h_index > 50"
    bonus: +15
  # 领域知名学者
  known_experts:
    condition: "in_expert_list"
    bonus: +10
  # 机构声誉
  institution:
    top_universities: +10
    research_labs: +8
```

### 引用质量加分

```yaml
citation_bonus:
  - citations > 1000: +20
  - citations > 500: +15
  - citations > 100: +10
  - citations > 50: +5
  - citations > 10: +2
```

### 预印本处理

```yaml
preprint_rules:
  # arXiv 等预印本
  arxiv:
    base_score: 80
    published_version_bonus: +15  # 已正式发表
  # 未正式发表的预印本略降权
  unpublished:
    penalty: -5
```

## 特殊评估逻辑

### 论文来源识别

```python
def identify_venue(url, content):
    # 从 URL 识别
    if "arxiv.org" in url:
        return {"type": "preprint", "venue": "arXiv"}
    if "dl.acm.org" in url:
        return {"type": "journal/conference", "venue": "ACM DL"}
    if "ieeexplore.ieee.org" in url:
        return {"type": "journal/conference", "venue": "IEEE"}

    # 从内容识别
    venue_name = extract_venue_from_content(content)
    if venue_name:
        return {"type": "published", "venue": venue_name}

    return {"type": "unknown", "venue": None}
```

### 期刊级别判断

```python
def get_venue_level(venue_name):
    # 顶级期刊/会议列表
    top_venues = {
        "Nature", "Science", "Cell",
        "NeurIPS", "ICML", "CVPR", "ACL", "ICLR"
    }

    # CCF 分级（中国计算机学会）
    ccf_a = {...}
    ccf_b = {...}
    ccf_c = {...}

    if venue_name in top_venues:
        return "top"
    if venue_name in ccf_a:
        return "ccf_a"
    if venue_name in ccf_b:
        return "ccf_b"
    if venue_name in ccf_c:
        return "ccf_c"

    return "general"
```

### 引用质量评估

```python
def evaluate_citations(citation_count, venue):
    if citation_count is None:
        return 50  # 未知

    # 不同领域引用标准不同
    base = 40
    if citation_count > 100:
        base += 40
    elif citation_count > 50:
        base += 30
    elif citation_count > 10:
        base += 20
    elif citation_count > 5:
        base += 10

    return min(base, 100)
```

## 示例

### 评估示例 1：顶级会议论文

**输入**：
```json
{
  "url": "https://arxiv.org/abs/2303.18223",
  "domain": "arxiv.org",
  "title": "A Survey of Large Language Models",
  "authors": ["Wayne Xin Zhao", "et al."],
  "venue": "arXiv",
  "citation_count": 500,
  "publish_date": "2023-03-30"
}
```

**评估结果**：
```json
{
  "scores": {
    "source_credibility": {"score": 80, "level": "B", "reason": "arXiv 预印本平台"},
    "content_freshness": {"score": 85, "level": "A", "reason": "近期发表（2023）"},
    "author_authority": {"score": 85, "level": "A", "reason": "知名研究团队"},
    "reference_quality": {"score": 90, "level": "A", "reason": "高引用（500+）"}
  },
  "total_score": 84,
  "grade": "A"
}
```

### 评估示例 2：顶刊论文

**输入**：
```json
{
  "url": "https://nature.com/articles/xxx",
  "domain": "nature.com",
  "title": "AlphaFold Protein Structure Prediction",
  "authors": ["DeepMind Team"],
  "venue": "Nature",
  "citation_count": 5000,
  "publish_date": "2021-07-15"
}
```

**评估结果**：
```json
{
  "scores": {
    "source_credibility": {"score": 98, "level": "A", "reason": "Nature 顶级期刊"},
    "content_freshness": {"score": 70, "level": "B", "reason": "约5年前"},
    "author_authority": {"score": 95, "level": "A", "reason": "DeepMind 团队"},
    "reference_quality": {"score": 98, "level": "A", "reason": "极高引用（5000+）"}
  },
  "total_score": 92,
  "grade": "A"
}
```

### 评估示例 3：低质量期刊

**输入**：
```json
{
  "url": "https://predatory-journal.com/paper",
  "domain": "predatory-journal.com",
  "title": "某论文",
  "venue": "Unknown Journal",
  "citation_count": 0,
  "publish_date": "2024-01-01"
}
```

**评估结果**：
```json
{
  "scores": {
    "source_credibility": {"score": 15, "level": "D", "reason": "疑似掠夺性期刊"},
    "content_freshness": {"score": 80, "level": "A", "reason": "近期发表"},
    "author_authority": {"score": 40, "level": "C", "reason": "未知作者"},
    "reference_quality": {"score": 30, "level": "D", "reason": "无引用"}
  },
  "total_score": 30,
  "grade": "D"
}
```

---

> 此评估器适用于学术研究场景，强调期刊级别和引用质量。