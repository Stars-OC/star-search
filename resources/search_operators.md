# 搜索引擎高级运算符指南

本文档列出常用搜索引擎的高级运算符，用于构建更精确的搜索查询。

---

## 基础运算符

### 精确匹配 `" "`

使用双引号搜索精确短语。

```
"Python asyncio 教程"
```

**效果**：只返回包含完整短语的结果，避免词语分散。

---

### 排除 `-`

使用减号排除包含特定词的结果。

```
Python 教程 -CSDN
```

**效果**：返回包含"Python 教程"但不包含"CSDN"的结果。

---

### 包含 `OR`

使用 OR 搜索包含任一关键词的结果。

```
Python OR JavaScript 教程
```

**效果**：返回包含 Python 或 JavaScript 的教程。

---

## 站点限定

### 站点搜索 `site:`

限定搜索结果来自特定网站。

```
site:docs.python.org asyncio
site:github.com machine learning
```

**效果**：只在指定站点内搜索。

---

### 站点排除 `-site:`

排除特定站点的结果。

```
Python 教程 -site:csdn.net
```

**效果**：排除来自 CSDN 的结果。

---

## 文件类型

### 文件类型 `filetype:`

搜索特定文件类型。

```
filetype:pdf Python 教程
filetype:md API 文档
```

**支持类型**：pdf, doc, docx, xls, xlsx, ppt, pptx, txt, md 等

---

## URL 限定

### 标题包含 `intitle:`

搜索标题包含特定词的结果。

```
intitle:教程 Python
```

---

### URL 包含 `inurl:`

搜索 URL 包含特定词的结果。

```
inurl:docs Python
```

---

### 正文包含 `intext:`

搜索正文包含特定词的结果。

```
intext:"installation guide" Python
```

---

## 时间限定

### 时间范围

部分搜索引擎支持时间限定：

```
Python 教程 after:2024-01-01
Python 教程 before:2024-12-31
```

---

## 组合使用

### 示例 1：搜索官方文档

```
site:docs.python.org "asyncio" filetype:html
```

### 示例 2：排除低质量来源

```
"Python 教程" -site:csdn.net -site:juejin.cn
```

### 示例 3：搜索学术论文

```
site:arxiv.org "large language model" filetype:pdf
```

### 示例 4：搜索 GitHub 项目

```
site:github.com "asyncio" stars:>100
```

---

## 策略应用

不同搜索策略会使用不同的运算符组合：

| 策略 | 常用运算符 |
|---|---|
| general | `""`, `-`, `OR` |
| dev | `site:`, `filetype:`, `-site:` |
| academic | `site:arxiv.org`, `filetype:pdf` |
| ai | `site:arxiv.org`, `site:huggingface.co`, `site:github.com` |

---

## 注意事项

1. 运算符不区分大小写（但搜索词区分）
2. 运算符和搜索词之间**不能有空格**
3. 不同搜索引擎支持的运算符可能不同
4. 过多运算符可能限制结果过多

---

> 本指南供 Star Search 策略使用，帮助构建精确的搜索查询。