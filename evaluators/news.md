---
evaluator_id: "news"
name: "新闻可信度评估器"
description: "面向新闻报道和资讯内容的评估器，强调时效性和来源权威性"
extends: protocol
applies_to:
  - "news"
  - "media"
weight_overrides:
  source_credibility: 30
  content_freshness: 35
  author_authority: 20
  reference_quality: 15
---

# 新闻可信度评估器（News）

## 适用场景

新闻评估器适用于：
- 新闻报道、时事评论
- 行业动态、企业新闻
- 政策解读、公告信息

**核心特点**：
- 强调时效性（新鲜度权重最高）
- 重视新闻来源权威性
- 关注证据和引用

## 权重配置

| 维度 | 协议默认 | 本评估器 | 调整原因 |
|---|---|---|---|
| 来源可信度 | 30% | 30% | 保持不变 |
| 内容新鲜度 | 25% | **35%** | 新闻时效性最重要 |
| 作者权威性 | 25% | **20%** | 新闻机构更重要 |
| 引用质量 | 20% | **15%** | 相对次要 |

## 可信来源配置

### Tier 1: 权威媒体 (90-100)

| 域名 | 名称 | 基准评分 | 类型 |
|---|---|---|---|
| reuters.com | 路透社 | 95 | 国际通讯社 |
| ap.org | 美联社 | 95 | 国际通讯社 |
| bbc.com | BBC | 93 | 公共媒体 |
| nytimes.com | 纽约时报 | 92 | 主流媒体 |
| xinhuanet.com | 新华社 | 92 | 官方媒体 |
| people.com.cn | 人民网 | 90 | 官方媒体 |
| cn.reuters.com | 路透中文 | 90 | 国际媒体中文 |

### Tier 2: 可靠媒体 (70-89)

| 域名 | 名称 | 基准评分 | 类型 |
|---|---|---|---|
| theverge.com | The Verge | 82 | 科技媒体 |
| techcrunch.com | TechCrunch | 80 | 科技媒体 |
| bloomberg.com | 彭博社 | 85 | 财经媒体 |
| wsj.com | 华尔街日报 | 85 | 财经媒体 |
| ft.com | 金融时报 | 85 | 财经媒体 |
| 36kr.com | 36氪 | 75 | 科技媒体 |
| ifanr.com | 爱范儿 | 72 | 科技媒体 |

### Tier 3: 一般媒体 (50-69)

| 域名 | 名称 | 基准评分 | 说明 |
|---|---|---|---|
| sohu.com | 搜狐 | 60 | 门户网站 |
| sina.com.cn | 新浪 | 58 | 门户网站 |
| qq.com | 腾讯新闻 | 58 | 门户网站 |
| toutiao.com | 今日头条 | 55 | 内容聚合 |
| zhihu.com | 知乎 | 50 | 综合社区 |

### 排除列表: 低可信度 (0-49)

| 域名模式 | 原因 | 基准评分 |
|---|---|---|
| *.click | 垃圾域名 | 5 |
| 营销号 | 纯营销内容 | 20 |
| 无来源新闻 | 无法验证 | 30 |
| 明显谣言 | 已被辟谣 | 5 |

## 领域专用规则

### 时效性评分

```yaml
freshness_rules:
  # 新闻时效性要求更高
  high_sensitivity:
    within_hours: 24
    score_if_within: 100
    decay_rate: "exponential"
  medium_sensitivity:
    within_days: 7
    score_if_within: 100
    decay_rate: "linear"
  low_sensitivity:
    within_days: 30
    score_if_within: 90
    decay_rate: "slow"
```

### 来源权威性加分

```yaml
source_authority:
  # 国际通讯社
  wire_services:
    sources: ["Reuters", "AP", "AFP"]
    bonus: +15
  # 官方媒体
  official_media:
    sources: ["Xinhua", "People's Daily"]
    bonus: +10
  # 行业权威
  industry_authority:
    sources: ["The Verge", "TechCrunch"]
    bonus: +8
```

### 内容质量规则

```yaml
content_quality:
  # 有多方证实
  multiple_sources:
    condition: "has_multiple_sources"
    bonus: +10
  # 有官方回应
  official_response:
    condition: "has_official_statement"
    bonus: +10
  # 有原始链接
  primary_source:
    condition: "has_primary_source_link"
    bonus: +5
  # 缺乏证据
  no_evidence:
    condition: "no_source && no_evidence"
    penalty: -20
```

## 特殊评估逻辑

### 新闻时效性评分

```python
def evaluate_news_freshness(publish_date, time_sensitivity="high"):
    if not publish_date:
        return 30  # 新闻无时间非常不可信

    age_hours = (datetime.now() - publish_date).total_seconds() / 3600

    if time_sensitivity == "high":
        # 突发新闻：24小时内最优
        if age_hours <= 6:
            return 100
        elif age_hours <= 24:
            return 90
        elif age_hours <= 72:
            return 70
        elif age_hours <= 168:  # 一周
            return 50
        else:
            return 30
    else:
        # 一般新闻
        if age_hours <= 168:  # 一周
            return 95
        elif age_hours <= 720:  # 一个月
            return 80
        else:
            return 50
```

### 新闻来源评估

```python
def evaluate_news_source(domain, content):
    # 1. 检查是否为权威媒体
    if domain in wire_services:
        return 95
    if domain in official_media:
        return 90
    if domain in tier_1_media:
        return 85

    # 2. 检查内容是否有来源
    if has_primary_source(content):
        base = 60
    elif has_secondary_source(content):
        base = 50
    else:
        base = 30

    return base
```

## 示例

### 评估示例 1：权威通讯社

**输入**：
```json
{
  "url": "https://reuters.com/article/tech-ai-news",
  "domain": "reuters.com",
  "title": "OpenAI 发布 GPT-5",
  "publish_date": "2026-04-09T10:30:00Z",
  "author": "Reuters Tech Team"
}
```

**评估结果**：
```json
{
  "scores": {
    "source_credibility": {"score": 95, "level": "A", "reason": "路透社权威通讯社"},
    "content_freshness": {"score": 100, "level": "A", "reason": "当天发布"},
    "author_authority": {"score": 85, "level": "A", "reason": "专业新闻团队"},
    "reference_quality": {"score": 80, "level": "A", "reason": "通讯社标准"}
  },
  "total_score": 92,
  "grade": "A"
}
```

### 评估示例 2：科技媒体

**输入**：
```json
{
  "url": "https://theverge.com/article/ai-news",
  "domain": "theverge.com",
  "title": "AI 行业最新动态",
  "publish_date": "2026-04-08T15:00:00Z",
  "author": "AI 记者团队"
}
```

**评估结果**：
```json
{
  "scores": {
    "source_credibility": {"score": 82, "level": "B", "reason": "The Verge 科技媒体"},
    "content_freshness": {"score": 95, "level": "A", "reason": "昨日发布"},
    "author_authority": {"score": 75, "level": "B", "reason": "科技记者"},
    "reference_quality": {"score": 70, "level": "B", "reason": "有来源引用"}
  },
  "total_score": 81,
  "grade": "A"
}
```

### 评估示例 3：低质量来源

**输入**：
```json
{
  "url": "https://unknown-news.click/article",
  "domain": "unknown-news.click",
  "title": "震惊！某重大事件",
  "publish_date": null,
  "author": null,
  "has_source": false
}
```

**评估结果**：
```json
{
  "scores": {
    "source_credibility": {"score": 10, "level": "D", "reason": "垃圾域名"},
    "content_freshness": {"score": 30, "level": "D", "reason": "时间未知"},
    "author_authority": {"score": 40, "level": "C", "reason": "作者未知"},
    "reference_quality": {"score": 20, "level": "D", "reason": "无来源"}
  },
  "total_score": 24,
  "grade": "D"
}
```

---

> 此评估器适用于新闻资讯场景，强调时效性和来源权威性。