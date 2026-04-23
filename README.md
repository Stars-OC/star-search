# Star Search

一个面向 Claude Code 的智能搜索技能（Skill）：**先真实搜索，再可信评估，最后结构化输出**。

Star Search 的目标不是“回答得像搜索过”，而是**真的完成可复核的搜索流程**。

---

## 目录

- [为什么用 Star Search](#为什么用-star-search)
- [核心能力](#核心能力)
- [适用与边界](#适用与边界)
- [快速开始](#快速开始)
- [使用方式](#使用方式)
- [输出产物](#输出产物)
- [配置说明](#配置说明)
- [项目结构](#项目结构)
- [扩展开发](#扩展开发)
- [测试](#测试)
- [贡献](#贡献)
- [安全声明](#安全声明)
- [许可证](#许可证)

---

## 为什么用 Star Search

在很多 AI 搜索场景里，常见问题是：

- 结果来源不清楚，难以复核
- 时效性不稳定，旧信息混入新结论
- 过程不可追踪，难以审计和复盘

Star Search 通过“**引擎执行 + 交叉验证 + 会话落盘**”把搜索流程产品化，适合需要证据链的任务。

---

## 核心能力

| 能力 | 说明 |
|---|---|
| 真实搜索（Real Search） | 优先调用内置 Python 搜索引擎执行真实检索，避免“凭记忆生成结果” |
| 多引擎与回退 | 支持 DuckDuckGo / Google Serper / Google Custom / Bing，含主备回退与去重 |
| 意图路由 | 根据查询意图选择更合适的搜索引擎与策略 |
| 可信评估（Credibility Evaluation） | 对来源权威性、时间一致性、多源支持进行评估 |
| 交叉验证 | 基于多源聚合结果给出验证等级 |
| 结构化输出（Structured Output） | 会话过程与结果落盘，便于审计、复盘与二次加工 |
| 自然语言触发 | 支持中文/英文自然语言与 Slash 命令触发 |

---

## 适用与边界

### 适用场景

- 技术调研：框架选型、版本差异、官方文档定位
- 新闻/动态跟踪：需要时效性与多源核验
- 学术/资料检索：需要引用出处、便于二次验证
- 方案比较：希望输出带证据来源的对比结论

### 不适用场景

- 完全离线且无法访问任一搜索引擎
- 不关心来源真实性，仅需快速主观总结

---

## 快速开始

### 1）安装到 Claude Code

将本目录放到以下任一位置：

- 用户级：`~/.claude/skills/star-search`
- 项目级：`<project>/.claude/skills/star-search`（推荐，便于团队共享）

### 2）安装依赖

建议 Python 3.10+：

```bash
pip install pyyaml requests ddgs
```

可选兼容依赖：

```bash
pip install duckduckgo_search
```

### 3）配置可选 API Key

仅用 DuckDuckGo 时可不配置。

- `WEB_SEARCH_API_KEY`（Google Serper）
- `BING_SUBSCRIPTION_KEY`（Bing）
- `GOOGLE_API_KEY` + `GOOGLE_CSE_ID`（Google Custom）
- `HTTP_PROXY` / `HTTPS_PROXY`（代理）

---

## 使用方式

### 方式 A：Slash 命令

- `/star-search`
- `/search`

### 方式 B：自然语言触发

中文示例：

- 帮我搜索 React 19 发布说明
- 帮我查一下 Python asyncio 官方文档
- 帮我做个 AI Agent 方案调研
- 查最新动态：MCP 生态进展

英文示例：

- search for Claude Code hooks best practices
- help me research retrieval augmented generation evaluation

> 触发词定义见 `SKILL.md` 的 `invocation` 字段。

---

## 输出产物

每次搜索会在会话目录落盘，默认结构如下：

```text
sessions/{session_id}/
├── intent_result.json
├── module_selection.json
├── search_results.json
├── cross_validation.json
├── credibility_scores.json
└── search_report.md
```

这样可以完整回溯：**输入 → 查询策略 → 原始结果 → 验证过程 → 最终报告**。

---

## 配置说明

配置读取优先级：

1. 项目根目录 `config/user_settings.yaml`
2. Skill 内置 `config/user_settings.yaml`
3. 运行时默认模板

关键配置文件：

- `config/user_settings.yaml`：用户默认设置（引擎、超时、代理、展示）
- `config/engine_routing.yaml`：意图到引擎路由规则
- `config/strategy_registry.yaml`：搜索策略注册
- `config/evaluator_registry.yaml`：评估器注册
- `config/trusted_sources.yaml`：可信来源分层

---

## 项目结构

```text
star-search/
├── SKILL.md
├── README.md
├── search_engines/
│   ├── __init__.py
│   ├── base.py
│   ├── duckduckgo.py
│   ├── google.py
│   ├── google_custom.py
│   ├── bing.py
│   ├── fusion.py
│   └── router.py
├── verification/
│   └── cross_validator.py
├── modules/
│   ├── intent_parser.md
│   ├── module_selector.md
│   └── result_presenter.md
├── strategies/
├── evaluators/
├── config/
│   ├── user_settings.yaml
│   ├── strategy_registry.yaml
│   ├── evaluator_registry.yaml
│   ├── engine_routing.yaml
│   └── trusted_sources.yaml
└── testing/
    ├── run_tests.py
    └── test_report.md
```

---

## 扩展开发

### 新增搜索策略

1. 新建 `strategies/<your_strategy>.md`
2. 在 `config/strategy_registry.yaml` 注册
3. 补充关键词与适用意图

### 新增评估器

1. 新建 `evaluators/<your_evaluator>.md`
2. 在 `config/evaluator_registry.yaml` 注册
3. 定义评分维度与阈值

### 新增/替换搜索引擎

1. 在 `search_engines/` 下实现引擎适配
2. 在路由配置中加入引擎策略
3. 在回退链路中配置触发条件与去重策略

---

## 测试

```bash
python testing/run_tests.py
```

测试报告示例：`testing/test_report.md`。

---

## 贡献

欢迎提交 Issue / PR。推荐流程：

1. Fork 并创建功能分支
2. 保持改动聚焦（单一主题）
3. 补充必要测试与文档
4. 提交 PR，说明变更动机与验证方式

---

## 安全声明

- 本项目用于提升搜索真实性与引用可信度。
- 不提供伪造证据、绕过限制、误导性输出能力。
- 医疗、法律、投资等高风险领域结论仅供参考，不替代持证专业意见。

---

## 许可证

本项目按 **Apache License 2.0** 开源。

- 许可证文件：`LICENSE`
- 官方文本：`http://www.apache.org/licenses/LICENSE-2.0`
