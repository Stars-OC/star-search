---
strategy_id: "_template"
name: "搜索策略模板"
description: "新建搜索策略时复制此模板并填写内容"
---

# 搜索策略模板

> 使用说明：复制此文件到 strategies/{your_strategy_id}.md，填写以下内容。

## 基本信息

```yaml
---
strategy_id: "{your_strategy_id}"     # 唯一标识符，使用小写字母和下划线
name: "{策略名称}"                      # 策略显示名称
description: "{策略描述}"               # 策略简介
keywords:                              # 触发关键词（用于自动匹配）
  - "关键词1"
  - "关键词2"
priority_sources:                      # 优先搜索来源
  - "domain1.com"
  - "domain2.org"
exclude_sources:                       # 排除来源（低质量）
  - "spam.com"
search_operators:                      # 搜索运算符使用
  site: true                           # 是否使用 site: 限定
  filetype: ["pdf", "md"]              # 偏好文件类型
  exact_match: true                    # 是否使用 "精确匹配"
  exclude: true                        # 是否使用 -排除
default_time_range: "last_year"        # 默认时间范围
max_results: 5                         # 默认最大结果数
token_budget: 8000                     # Token 预算
---
```

## 策略说明

### 适用场景

描述此策略适用的场景：
- 什么样的搜索意图适合使用此策略
- 典型的用户输入示例
- 此策略的优势

### 搜索流程

定义搜索执行流程：

```
步骤 1: 查询构建
  - 主查询：{primary_query_template}
  - 扩展查询：{expansion_query_template}
  - 站点限定：{site_limit_template}

步骤 2: 搜索执行
  - 搜索引擎：{search_engine}
  - 结果数量：{result_count}

步骤 3: 内容提取
  - 提取层级：{extract_levels}
  - Token 预算：{token_budget}

步骤 4: 过滤排序
  - 过滤规则：{filter_rules}
  - 排序权重：{sort_weights}
```

## 查询模板

### 主查询模板

```
{primary_query}
```

**说明**：主查询的构建方式

### 扩展查询模板

```
{expansion_queries}
```

**说明**：扩展查询的构建方式

### 站点限定模板

```
site:{domain} {query}
```

**说明**：何时使用站点限定

## 内容提取规则

### L0 层（标题/摘要）

提取规则：
- 提取标题
- 提取摘要
- 提取 URL

### L1 层（正文片段）

提取规则：
- 提取首段
- 提取关键段落
- Token 限制

### L2 层（全文）

触发条件：
- L1 评分高但内容不完整
- 用户明确需要详细内容

## 过滤排序规则

### 过滤规则

| 规则 | 条件 | 处理 |
|---|---|---|
| 去重 | URL 相同 | 保留评分最高 |
| 低质量 | 来源在排除列表 | 过滤 |
| 过时 | 时间超过阈值 | 降权或过滤 |

### 排序权重

| 因素 | 权重 | 说明 |
|---|---|---|
| 相关性 | {weight}% | 与意图的匹配度 |
| 可信度 | {weight}% | 来源可信度评分 |
| 新鲜度 | {weight}% | 内容时效性 |
| 信息密度 | {weight}% | 内容丰富度 |

## 示例

### 输入示例

用户输入：`{example_input}`

### 查询生成

```json
{
  "queries": [
    {
      "type": "primary",
      "query": "{generated_primary_query}"
    },
    {
      "type": "expansion",
      "query": "{generated_expansion_query}"
    },
    {
      "type": "site_limit",
      "query": "site:{domain} {query}"
    }
  ]
}
```

### 执行结果

```json
{
  "results": [
    {
      "title": "{result_title}",
      "url": "{result_url}",
      "domain": "{result_domain}",
      "summary": "{result_summary}"
    }
  ]
}
```

---

## 注意事项

- 策略文件必须放在 strategies/ 目录下
- 文件名必须与 strategy_id 一致
- 关键词用于自动匹配，应覆盖常见场景
- 优先来源应选择领域权威站点
- 排除来源应避免低质量内容农场