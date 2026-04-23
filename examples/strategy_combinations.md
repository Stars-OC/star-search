# 策略组合示例

本文档展示不同搜索策略和可信度评估器的组合使用场景。

---

## 默认组合

### general + default

**场景**：通用搜索，没有特定领域需求

**示例**：
- 用户输入：「最近 AI 领域的发展」
- 策略：使用通用搜索策略
- 评估：使用默认四维度评估

**结果特点**：
- 覆盖面广
- 评估标准均衡
- 适合探索性搜索

---

## 技术开发组合

### dev + dev

**场景**：搜索技术文档、教程、API

**示例**：
- 用户输入：「Python asyncio 使用教程」
- 策略：优先官方文档和技术社区
- 评估：强调官方来源权威性

**结果特点**：
- 优先展示官方文档
- 代码示例质量高
- 版本信息准确

**查询示例**：
```
site:docs.python.org asyncio tutorial
site:stackoverflow.com asyncio
```

---

## 学术研究组合

### academic + academic

**场景**：搜索学术论文、研究资料

**示例**：
- 用户输入：「大语言模型最新论文」
- 策略：优先学术数据库
- 评估：强调期刊级别和引用

**结果特点**：
- 优先展示顶级期刊/会议
- 显示引用数量
- 作者权威性重要

**查询示例**：
```
site:arxiv.org "large language model" 2024
site:paperswithcode.com LLM
```

---

## AI 领域组合

### ai + academic

**场景**：AI/机器学习领域的搜索

**示例**：
- 用户输入：「Transformer 原理详解」
- 策略：结合学术和技术资源
- 评估：使用学术标准

**结果特点**：
- 论文 + 代码实现结合
- arXiv 和 GitHub 并重
- 版本和引用重要

**查询示例**：
```
site:arxiv.org "attention is all you need"
site:github.com transformer implementation
```

---

## 新闻查证组合

### general + news

**场景**：新闻资讯搜索和验证

**示例**：
- 用户输入：「最近科技行业新闻」
- 策略：通用搜索
- 评估：强调时效性和媒体权威

**结果特点**：
- 时效性最重要
- 权威媒体优先
- 多源验证

**查询示例**：
```
site:reuters.com technology news
site:techcrunch.com latest
```

---

## 混合组合

### academic + default

**场景**：学术搜索但不需要严格的学术评估

**示例**：
- 用户输入：「机器学习入门概念」
- 策略：使用学术策略搜索
- 评估：使用默认评估标准

**特点**：适合入门学习，不强调论文级别

### dev + academic

**场景**：技术实现参考学术论文

**示例**：
- 用户输入：「实现 Transformer 模型」
- 策略：开发策略搜索代码示例
- 评估：学术标准评估质量

**特点**：代码实现 + 学术严谨

---

## 组合选择建议

| 用户意图 | 推荐策略 | 推荐评估器 |
|---|---|---|
| 学习技术教程 | dev | dev |
| 解决编程问题 | dev | dev |
| 查找 API 文档 | dev | dev |
| 搜索学术论文 | academic | academic |
| 了解领域综述 | academic | academic |
| AI 模型研究 | ai | academic |
| AI 代码实现 | ai | dev |
| 新闻资讯 | general | news |
| 通用搜索 | general | default |

---

> 根据搜索意图选择合适的策略组合，可以获得更精准的结果。