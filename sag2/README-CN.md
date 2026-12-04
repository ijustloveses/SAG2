<p align="center">
  <img src="assets/logo.svg" alt="Zleap AI" width="180" />
</p>

<h1 align="center">SAG2</h1>

<p align="center">
  <a href="README.md">English</a> · <strong>简体中文</strong> · <a href="../README-CN.md">项目首页</a>
</p>

<p align="center">
  <a href="https://arxiv.org/abs/2610.22588"><img alt="论文: arXiv:2610.22588" src="https://img.shields.io/badge/paper-arXiv%3A2610.22588-18181b" /></a>
  <a href="LICENSE"><img alt="许可: MIT" src="https://img.shields.io/badge/license-MIT-18181b" /></a>
</p>

<p align="center"><strong>无需嵌入模型的多跳证据检索。</strong></p>

<p align="center">
  SAG2 论文的配套 Benchmark 复现仓库。使用 SQLite FTS5、BM25 与 JEV，在查询时关联原文证据；建库无需模型调用。
</p>

<p align="center"><strong>问题 → 段落 → 词项 → 新段落</strong></p>

<p align="center">
  <a href="https://github.com/Zleap-AI/SAG-Wiki">SAG2 应用：SAG-Wiki</a> · <a href="../sag/README-CN.md">原 SAG 复现指南</a>
</p>

https://github.com/user-attachments/assets/439bbb1c-3fd8-41e1-a77b-865e8dce4d48

**目录**

- **SAG2**
  - [Benchmark 分数复现](#benchmark-分数复现)
  - [方法流程](#方法流程)
  - [快速开始](#快速开始)
  - [数据集](#数据集)
  - [检索配置与参数](#检索配置与参数)
  - [输出与恢复](#输出与恢复)
  - [常用脚本](#常用脚本)
- **扩展方法**
  - [Agentic SAG2](#agentic-sag2)
  - [本地 Rerank](#本地-rerank)
  - [运行其他项目](../README-CN.md#运行其他项目)
- **代码与复现**
  - [代码与数据目录](#代码与数据目录)
  - [复现说明与消融](#复现说明与消融)
  - [原 SAG 论文读者](#原-sag-论文读者)
  - [索引与费用](#索引与费用)
  - [索引与实验设置](#索引与实验设置)
  - [离线核对](#离线核对)

## Benchmark 分数复现

SAG2 在 MuSiQue、2WikiMultiHopQA、HotpotQA 各评测1,000题。R@10 分别为 **86.62%、97.43%、99.00%**；EnterpriseRAG-Bench 覆盖 **511,962篇源文档**，470道有标签问题的文档R@10为 **81.10%**。

下表为论文主表，实验设置见[复现说明](#索引与实验设置)。数值为百分比，粗体表示该列最高值。R@k 衡量前k个去重结果找回的标准证据比例；AE@k 衡量是否找齐全部证据。**表中R@k为证据召回率。**

<table>
  <thead>
    <tr><th rowspan="2">方法</th><th colspan="4">MuSiQue</th><th colspan="4">2WikiMultiHopQA</th><th colspan="4">HotpotQA</th></tr>
    <tr><th>R@1</th><th>R@2</th><th>R@5</th><th>R@10</th><th>R@1</th><th>R@2</th><th>R@5</th><th>R@10</th><th>R@1</th><th>R@2</th><th>R@5</th><th>R@10</th></tr>
  </thead>
  <tbody>
    <tr><th colspan="13">基础检索</th></tr>
    <tr><td>BM25</td><td align="right">28.53</td><td align="right">37.32</td><td align="right">47.47</td><td align="right">54.41</td><td align="right">40.10</td><td align="right">57.93</td><td align="right">67.05</td><td align="right">71.50</td><td align="right">39.75</td><td align="right">57.95</td><td align="right">74.40</td><td align="right">86.90</td></tr>
    <tr><td>Contriever</td><td align="right">24.50</td><td align="right">33.54</td><td align="right">45.32</td><td align="right">53.58</td><td align="right">34.40</td><td align="right">48.60</td><td align="right">59.25</td><td align="right">65.20</td><td align="right">39.30</td><td align="right">57.45</td><td align="right">74.85</td><td align="right">82.75</td></tr>
    <tr><th colspan="13">大规模嵌入模型</th></tr>
    <tr><td>BGE-Large-EN-v1.5</td><td align="right">29.42</td><td align="right">41.68</td><td align="right">56.32</td><td align="right">64.08</td><td align="right">41.48</td><td align="right">62.28</td><td align="right">69.83</td><td align="right">73.75</td><td align="right">45.45</td><td align="right">76.20</td><td align="right">89.20</td><td align="right">93.35</td></tr>
    <tr><td>GTE-Qwen2-7B</td><td align="right">35.19</td><td align="right">48.06</td><td align="right">61.92</td><td align="right">70.80</td><td align="right">43.45</td><td align="right">65.58</td><td align="right">74.18</td><td align="right">78.63</td><td align="right">46.40</td><td align="right">73.95</td><td align="right">88.45</td><td align="right">93.55</td></tr>
    <tr><td>GritLM-7B</td><td align="right">34.86</td><td align="right">50.70</td><td align="right">66.22</td><td align="right">75.19</td><td align="right">41.85</td><td align="right">66.23</td><td align="right">75.62</td><td align="right">79.40</td><td align="right">46.40</td><td align="right">81.15</td><td align="right">93.40</td><td align="right">97.20</td></tr>
    <tr><td>NV-Embed-v2</td><td align="right">34.02</td><td align="right">51.08</td><td align="right">68.84</td><td align="right">77.27</td><td align="right">43.23</td><td align="right">68.93</td><td align="right">77.00</td><td align="right">80.75</td><td align="right">46.90</td><td align="right">85.55</td><td align="right">95.25</td><td align="right">97.70</td></tr>
    <tr><th colspan="13">结构增强检索</th></tr>
    <tr><td>HippoRAG 2</td><td align="right">30.65</td><td align="right">49.52</td><td align="right">65.13</td><td align="right">73.76</td><td align="right">42.38</td><td align="right">76.55</td><td align="right">90.35</td><td align="right">93.40</td><td align="right">44.40</td><td align="right">78.35</td><td align="right">94.35</td><td align="right">97.15</td></tr>
    <tr><td>SAG (Ours)</td><td align="right"><strong>36.82</strong></td><td align="right"><strong>63.62</strong></td><td align="right">80.36</td><td align="right">83.37</td><td align="right"><strong>43.81</strong></td><td align="right">83.93</td><td align="right">93.34</td><td align="right">93.57</td><td align="right">47.80</td><td align="right">91.55</td><td align="right">96.50</td><td align="right">97.70</td></tr>
    <tr><td><strong>SAG2 (Ours)</strong></td><td align="right">34.30</td><td align="right">62.18</td><td align="right"><strong>80.68</strong></td><td align="right"><strong>86.62</strong></td><td align="right">43.55</td><td align="right"><strong>85.50</strong></td><td align="right"><strong>97.35</strong></td><td align="right"><strong>97.43</strong></td><td align="right"><strong>48.30</strong></td><td align="right"><strong>93.60</strong></td><td align="right"><strong>98.45</strong></td><td align="right"><strong>99.00</strong></td></tr>
  </tbody>
</table>

主表的BM25为论文固定参考值，其他基线来源见 [主表数据](results/paper/main-results.json)。三个多跳数据集使用固定开发集子集，MuSiQue含518道两跳、316道三跳、166道四跳，且用于方法开发。企业文档结果见下表；[消融](#复现说明与消融)与Agentic结果在后文单独报告。

EnterpriseRAG-Bench共511,962篇源文档，下表为470道有标签问题的文档R@10（%）。

| 问题类型 | n | BM25 | Vector | Bash Agent† | **SAG2 (Ours)** |
| --- | --- | --- | --- | --- | --- |
| 基础检索 | 175 | 77.7 | 48.6 | 61.7 | **86.86** |
| 语义检索 | 125 | 43.2 | 24.8 | 29.6 | **58.40** |
| 文档内推理 | 40 | 90.0 | 57.5 | 75.0 | **100.00** |
| 项目关联 | 40 | 65.5 | 49.2 | 43.2 | **83.58** |
| 限定条件 | 30 | 85.0 | 83.3 | 78.3 | **96.67** |
| 信息冲突 | 20 | 82.5 | 55.0 | 72.5 | **92.50** |
| 完整性 | 20 | 46.5 | 33.4 | 59.0 | **76.24** |
| 其他 | 20 | 90.0 | 75.0 | 100.0 | **100.00** |
| 总体 | 470 | 68.4 | 46.0 | 55.8 | **81.10** |

Enterprise基线引自[原论文](https://arxiv.org/abs/2605.05253)；Bash Agent返回数量可变，其他表中方法取十个文档，预算不完全一致。

## 方法流程

![SAG2 索引与检索流程](assets/sag2-workflow.png)

1. **索引原文。** 分词后写入SQLite FTS5，保留来源、章节与词频；无需嵌入或离线语义抽取。
2. **问题检索段落。** BM25取最多100个候选，JEV `noul` 根据原问题及已有证据判断每段的证据价值。
3. **段落提取词项。** 从最多10个扩展起点选出最多20个词项，综合词频、稀有度、问题联系及JEV评分。
4. **检索更多证据。** 按词项分别查询、交错合并和去重，加入保留证据后重新评分；默认追加两轮。
5. **输出来源。** 对前十个结果进行本地多样性排序，不增加模型请求。

JSON语料默认按纯文本分段；提供`path`时按文件后缀识别Markdown或代码。原文不添加生成式批注。标准答案与证据标注只用于评测，不传入检索模型。算法、提示词与优化实现位于 [scripts/sag2.py](scripts/sag2.py)；原 SAG 的事件／实体路线见 [sag/](../sag/README-CN.md)。

## 快速开始

以下命令均在 **SAG-Benchmark/sag2/** 目录执行。原 SAG 读者请先进入 [sag/README-CN.md](../sag/README-CN.md)，使用该子项目独立的依赖和配置。

### 1. 安装

需要 Python **3.11+**、[uv](https://docs.astral.sh/uv/getting-started/installation/) 和 C 编译器。首次使用会编译SQLite评分扩展；macOS使用Xcode Command Line Tools，Linux使用GCC或Clang，Windows使用MSVC Build Tools。SAG2默认安装不需要Docker、MySQL、Elasticsearch或GPU。Shell示例使用Bash（Linux、macOS或WSL）；PowerShell可用Copy-Item复制配置。论文对照脚本目前要求类Unix环境。

```bash
git clone https://github.com/Zleap-AI/SAG-Benchmark.git
cd SAG-Benchmark/sag2
uv sync --frozen
```

已有仓库时，从仓库根目录执行 `cd sag2`。后续SAG2命令均在这个目录运行，使用 `sag2/.venv/`。

### 2. 配置 JEV

首次运行复制配置；已有配置请保留：

```bash
test -f .env || cp .env.example .env
```

在当前目录的 `.env` 中填写（仓库路径为 `sag2/.env`）：

```dotenv
OPENROUTER_API_KEY=your_api_key
JEV_BASE_URL=https://openrouter.ai/api/alpha/decisions
JEV_MODEL=typesafe/jev-1.13
```

默认评分类型为 `noul`。历史论文记录的实际返回模型为 `typesafe/jev-1.13-20260917`；服务商模型版本可能变化，应以运行记录为准。密钥通过环境变量或 `--env-file` 读取，不放在命令行中。

### 3. 准备数据和索引

```bash
# 下载缺少的固定数据文件，构建三个数据集索引；不请求模型
uv run python scripts/run_sag2_benchmark.py --download --index-only
```

已存在的同语料、同切片配置索引会被复用。终端显示各数据集的原文数、片段数、题数，汇总状态为 `indexed`。默认索引位于 `.cache/sag2/`。需要单个数据集时加 `--dataset musique`。

### 4. 先跑10题

```bash
uv run python scripts/run_sag2_benchmark.py \
  --dataset musique --limit 10 --concurrency 20 \
  --output-dir output/sag2/musique-smoke
```

`--limit` 只限制评测题数，检索仍覆盖完整语料。此步骤会产生Jev API费用；完成后终端输出Recall指标。逐题结果位于 `output/sag2/musique-smoke/musique/details.jsonl`，分数位于同目录的 `metrics.json`。

### 5. 全量运行

```bash
# 三个数据集各1,000题
uv run python scripts/run_sag2_benchmark.py --datasets all --concurrency 20

# 或只运行指定数据集
uv run python scripts/run_sag2_benchmark.py \
  --datasets hotpotqa 2wikimultihopqa --concurrency 20
```

需要明确保存位置时，加 `--output-dir output/sag2/my-run`；新运行要求该目录尚不存在。检查依赖、数据和小规模结果后再运行全量。

## 数据集

| 数据集参数 | 题数 | 原文段落／文档数 | 评测单位 |
|---|---:|---:|---|
| `musique` | 1,000 | 11,656 | 支持段落 |
| `2wikimultihopqa` | 1,000 | 6,119 | 支持段落 |
| `hotpotqa` | 1,000 | 9,811 | 支持段落 |
| EnterpriseRAG-Bench，独立入口 | 470道有标签问题 | 511,962 | 源文档 |

三个多跳数据集来自 HippoRAG 2，固定数据修订为 `5ec05b38deecc3318bb432c69865959c56058990`。`--datasets all` 包含前三项；Enterprise使用下方独立入口。数据格式与许可见 [dataset/README.md](dataset/README.md)。

### EnterpriseRAG-Bench

准备官方数据目录，其中包含 `documents/`、`questions.jsonl`、`download_manifest.json`。**先检查是否已有匹配索引，避免重复建库。**

```bash
# 仅在首次构建当前格式索引时运行；请使用新路径保存
uv run python scripts/build_enterprise_index.py \
  --dataset-dir ../../datasets/EnterpriseRAG-Bench \
  --index-path .cache/sag2/enterprise.sqlite \
  --output-dir output/enterprise/index

# 复用上一步已有索引，运行全部470道有标签问题
uv run python scripts/run_enterprise.py \
  --dataset-dir ../../datasets/EnterpriseRAG-Bench \
  --index-summary output/enterprise/index/summary.json \
  --output-dir output/enterprise/evaluation --concurrency 20
```

评测入口只读打开索引，输出 `progress.json`、`summary.json`、逐题 `qst_*.json` 和 `requests/`。再次运行相同命令会复用已保存结果；模型、数据或配置变化时使用新输出目录。旧schema 5/6索引不能直接传给当前schema 7的Enterprise读取器；保留旧索引并使用匹配的兼容实现，不能通过改版本标记完成转换。

## 检索配置与参数

| 参数 | 默认值 | 作用 |
|---|---|---|
| `--mode` | `sag2` | 可选 `sag2`、`agentic`、`local` |
| `--dataset` / `--datasets` | `all` | 一个或多个多跳数据集 |
| `--dataset-dir` | `dataset/` | 数据文件目录，默认位于 `sag2/dataset/` |
| `--limit` / `--offset` | 全部 / `0` | 题目范围，语料保持完整 |
| `--concurrency` | `20` | 问题并发上限 |
| `--index-workers` | `8` | 建库进程数，和问题并发分开 |
| `--candidate-k` | `100` | 每轮词法候选上限 |
| `--seed-k` | `10` | 每轮扩展起点上限 |
| `--expansions` / `--max-hops` | SAG2为`2`；Agentic为`1` | 初始检索后的追加轮数，可设0、1、2 |
| `--expansion-term-limit` | `20` | 每轮扩展词项上限 |
| `--top-k` / `--k-list` | `10` / `1 2 5 10` | 输出与评测截点 |
| `--chunk-chars` | `2200` | 切片目标长度，按UTF-16单位计数 |
| `--cache-dir` | `.cache/sag2` | SQLite索引目录 |
| `--output-dir` | 自动时间目录 | 新运行保存位置 |
| `--resume` | 无 | 使用原配置继续已有运行 |
| `--env-file` | `sag2/.env`（仓库路径） | 配置文件位置，可用 `SAG_ENV_FILE` 覆盖默认值 |

```bash
# 示例：追加一轮扩展，仍保留100个候选和10个起点
uv run python scripts/run_sag2_benchmark.py \
  --dataset musique --limit 10 --expansions 1 --candidate-k 100 --seed-k 10

uv run python scripts/run_sag2_benchmark.py --help
```

改变模型、切片或检索参数会改变实验条件。要比较论文分数，请同时核对模型版本、语料、题目、切片和指标单位。

## 输出与恢复

以下输出路径相对于 `SAG-Benchmark/sag2/`。默认结构：

```text
output/sag2/<时间>/
├── summary.json
└── <数据集>/
    ├── config.json
    ├── details.jsonl
    ├── metrics.json
    ├── search_results.json
    ├── bm25_results.json
    └── requests/          # Agentic / 本地Rerank模式
```

| 文件 | 内容与成功标志 |
|---|---|
| `summary.json` | 各数据集的最终汇总；仅建库时状态为 `indexed` |
| `config.json` | 模型、参数、数据和代码校验值 |
| `details.jsonl` | 每行一道已完成题目，含检索结果、召回和用量 |
| `metrics.json` | 该数据集完成后的整体指标、全部证据召回和用量 |
| `search_results.json` | 每题最终检索原文，供后续问答或分析读取 |
| `bm25_results.json` | 同题初始BM25检索结果，供对照分析 |
| `requests/` | Agentic和本地模式的请求、响应与恢复记录 |

```bash
# 使用原数据集、范围、模型与参数，继续未完成的运行
uv run python scripts/run_sag2_benchmark.py \
  --dataset musique --limit 10 --concurrency 20 \
  --resume output/sag2/musique-smoke
```

普通SAG2复用已完成题目；Agentic和本地模式还会复用相同请求的成功响应。普通SAG2不保存逐个Jev请求的恢复日志，题目中途失败后可能需要重新请求该题。不要将不同模型或参数的结果混入同一输出目录。

## 常用脚本

| 脚本 | 用途 |
|---|---|
| `scripts/run_sag2_benchmark.py` | 多跳数据集建库、SAG2、Agentic与本地Rerank评测 |
| `scripts/build_enterprise_index.py` | Enterprise全库建库 |
| `scripts/run_enterprise.py` | Enterprise只读索引评测 |
| `scripts/run_paper_controls.py` | MuSiQue论文对照，包含模型调用 |
| `scripts/verify_paper_results.py` | 从保留记录复核论文数据，不请求模型 |
| `scripts/verify_agentic_results.py` | 复核3,000题最佳Agentic记录 |
| `scripts/verify_rerank_results.py` | 复核保留的Rerank结果 |
| `scripts/search_local.py` | 使用本地Rerank查询自有JSON语料 |
| `scripts/docs_index.py` | 为自有Markdown目录建索引（无需题目和标注） |
| `scripts/docs_search.py` | 对该索引提问，返回top-k证据 |

### 索引并检索自己的Markdown目录

适用于只有一个存放Markdown文档的目录（可多层子目录），没有题目和标准答案、不需要评估的场景。分两步：先建索引，再提问检索。命令在 `sag2/scripts` 目录执行。

```bash
cd scripts
# 1. 建索引：递归读取 .md/.markdown；不复制原文，索引目录只存索引和 manifest.json
uv run python docs_index.py --docs-dir /data/docs --index-dir /data/docs-index --chunk-chars 800
# 2. 检索：-q 可重复，或用 --queries-file（每行一题，或 .json 字符串列表）
uv run python docs_search.py --index-dir /data/docs-index -q "问题一" -q "问题二" --top-k 10 --output results.json
```

#### `docs_index.py`

| 参数 | 默认 | 说明 |
| --- | --- | --- |
| `--docs-dir` | 必填 | Markdown 根目录，递归扫描 `.md`/`.markdown`（不区分大小写） |
| `--index-dir` | 必填 | 索引输出目录，生成 `index.sqlite` 和 `manifest.json` |
| `--chunk-chars` | 2200 | 片段目标长度（字符）。中文建议 600–1000，见下文 [Jev 上下文限制](#jev-上下文限制与-fit_state) |
| `--index-workers` | 4 | 并行建索引的进程数 |

- 标题取文件的第一个一级标题，没有则用文件名。检索结果里的 `path` 是相对 `--docs-dir` 的路径。
- 空文件、非 UTF-8 文件、以 `.` 开头的目录（如 `.obsidian`、`.git`）会被跳过并打印提示，记录在 `manifest.json` 的 `skipped`。
- 索引只存字符范围，检索时重新读取原文件，所以建完索引后不要移动 `--docs-dir`。文件被修改时检索会报 `Source changed since indexing`。
- 不支持增量更新：任何文件新增、修改或删除都会整体重建。内容没有变化时重跑几乎不花时间，会直接复用旧索引。
- 修改 `--chunk-chars` 或升级本仓库代码后需要重建；`docs_search.py` 发现索引与当前代码不符会报错，不会悄悄重建。

#### `docs_search.py`

| 参数 | 默认 | 说明 |
| --- | --- | --- |
| `--index-dir` | 必填 | `docs_index.py` 的输出目录 |
| `-q`, `--query` | | 一个问题，可重复 |
| `--queries-file` | | 每行一个问题的文本文件，或 `.json`（字符串列表，或带 `question` 字段的对象列表）；可与 `-q` 同时使用 |
| `--top-k` | 10 | 每题返回条数 |
| `--unit` | `chunk` | `chunk` 返回 top-k 片段；`document` 按文件去重，每个文件只留最相关的片段 |
| `--output` | | 把结果同时保存为 JSON 文件；不指定则不保存任何结果文件 |
| `--mode` | `sag2` | `agentic` 使用 Agentic SAG2，见下文 |
| `--concurrency` | 4 | 同时检索的问题数 |
| `--candidate-k` / `--seed-k` / `--expansion-term-limit` | 100 / 10 / 20 | 与基准相同的检索参数 |
| `--max-hops` | 2（agentic 为 1） | 扩展轮数 0–2 |
| `--timeout` | 300 | 单次模型请求超时（秒） |
| `--env-file` | `.env` | 也可用环境变量 `SAG_ENV_FILE` |
| `--jev-base-url` / `--jev-model` | `.env` | 覆盖 `JEV_BASE_URL` / `JEV_MODEL` |
| `--jev-context-tokens` / `--jev-batch-tokens` | `.env` | 覆盖 `JEV_CONTEXT_TOKENS` / `JEV_BATCH_TOKENS` |

结果以 JSON 数组直接输出到 stdout（每题一项：`question`、`results`、`elapsed_ms`），警告和提示走 stderr，所以可以直接管道给其他程序，例如 `... | jq '.[0].results[0].path'`。结果字段：`rank`、`path`、`title`、`heading`（片段所在标题链）、`content`（片段原文，从源文件按字符范围截取，不改写）、`jev_score`、`bm25_score`、`chunk_id`、`hop`。某个问题失败时该题结果带 `error`，其他问题不受影响，进程退出码为 1。只返回证据，不生成答案。需要 `.env` 中的 JEV 配置（`JEV_BASE_URL`、`JEV_MODEL`、`JEV_API_KEY`，必要时设置 `JEV_CONTEXT_TOKENS`）。

#### Agentic 模式

加 `--mode agentic`：由大模型决定后续检索，并给出最终排序。结果里额外带 `search_calls`（实际搜索次数）和 `relations`（模型记录的已确认和未解决关系）。

| 参数 | 默认 | 说明 |
| --- | --- | --- |
| `--max-tool-calls` | 3 | 每题最多搜索次数 |
| `--return-k` | 20 | 每次搜索返回给模型的片段数 |
| `--work-dir` | 临时目录，退出即删 | 指定后保留每题的请求与对话记录（`qNNNN/`），便于排查 |
| `--llm-base-url` / `--llm-model` / `--llm-api` | `.env` | 覆盖 `LLM_BASE_URL` / `LLM_MODEL` / `LLM_API`（`responses` 或 `chat`） |
| `--llm-api-key-env` | `LLM_API_KEY` | 保存密钥的环境变量名 |
| `--llm-json-mode` | `on` | 仅 chat 接口；后端在 JSON 模式下不调用工具时设为 `off` |
| `--reasoning-effort` | `high` | `default`/`none`/`low`/`medium`/`high`/`xhigh`/`max` |

要求 `5 <= top-k <= return-k <= candidate-k`。每题会多次调用大模型且每次携带上一轮的片段，比普通模式更贵更慢，问题多时请调低 `--concurrency`。

```bash
uv run python docs_search.py --index-dir /data/docs-index --mode agentic -q "问题" --top-k 10 --llm-api chat --llm-json-mode off
```

#### Jev 上下文限制与 `fit_state`

每次 Jev 请求由两部分组成：`state`（原问题和已检索到的证据全文）和待判断的候选片段。两者之和不能超过部署模型的提示上限（`JEV_CONTEXT_TOKENS`，内部部署为 16384，建议设 15000）。基准数据集的段落很短，没有这个问题；中文文档的片段较长，第1轮 `seed_k=10` 个证据就可能有两万多 token，Agentic 模式还会累积多次搜索的证据。

默认的 `JevClient` 在超限时报错（`Jev candidate N exceeds ...-token context budget`，不会截断原文），保证基准结果可复现。`docs_search.py` 在两种模式下都启用 `fit_state=True`：

- state 超限时，按优先级从低到高**整段**丢弃证据，直到 state 加最大候选放得下；任何一段文本都不会被截断。普通模式从证据列表末尾丢；Agentic 模式下，前几次搜索累积的旧片段先丢，本次搜索自己的证据（种子）最后才动。
- Agentic 模式的 state 会累积每次搜索返回的片段（每次最多 `--return-k` 个），所以丢弃数量主要由 `--return-k` 和 `--chunk-chars` 决定，而不是 `--seed-k`。
- 发生丢弃时打印警告：`Jev state exceeded the ... context budget: dropped N of M evidence passages`。
- 候选自身超限仍然报错。
- 丢弃证据会减少后续扩展轮次的依据，影响检索质量。警告频繁出现时，更好的办法是减小 `--chunk-chars`（需重建索引）或 `--seed-k`。

代码里在 `JevClient(..., fit_state=True)` 打开，`RecordedJev` 通过 `**options` 透传。基准脚本不使用该开关。

SAG2当前入口返回证据，不包含原SAG的答案生成和LLM Judge流程。原论文的上传、检索、问答和Judge命令完整保留在 [sag/](../sag/README-CN.md)。

## Agentic SAG2

**可选扩展。** LLM保留原问题和检索历史，将SAG2作为工具调用，决定后续查询、停止和最终十段排序；不在索引阶段添加生成内容。

三个数据集各1,000题的最佳结果如下。MuSiQue **R@5达到92.20%**，比单次SAG2提高11.53个百分点（按未四舍五入值计算）；R@10达到95.39%。2WikiMultiHopQA和HotpotQA的R@5分别为99.88%和99.30%。

<table>
  <thead>
    <tr><th rowspan="2">方法</th><th colspan="4">MuSiQue</th><th colspan="4">2WikiMultiHopQA</th><th colspan="4">HotpotQA</th></tr>
    <tr><th>R@1</th><th>R@2</th><th>R@5</th><th>R@10</th><th>R@1</th><th>R@2</th><th>R@5</th><th>R@10</th><th>R@1</th><th>R@2</th><th>R@5</th><th>R@10</th></tr>
  </thead>
  <tbody>
    <tr><td>SAG2</td><td align="right">34.30</td><td align="right">62.18</td><td align="right">80.68</td><td align="right">86.62</td><td align="right">43.55</td><td align="right">85.50</td><td align="right">97.35</td><td align="right">97.43</td><td align="right">48.30</td><td align="right">93.60</td><td align="right">98.45</td><td align="right">99.00</td></tr>
    <tr><td><strong>Agentic SAG2</strong></td><td align="right"><strong>38.21</strong></td><td align="right"><strong>71.99</strong></td><td align="right"><strong>92.20</strong></td><td align="right"><strong>95.39</strong></td><td align="right"><strong>44.08</strong></td><td align="right"><strong>88.00</strong></td><td align="right"><strong>99.88</strong></td><td align="right"><strong>99.88</strong></td><td align="right"><strong>49.10</strong></td><td align="right"><strong>96.45</strong></td><td align="right"><strong>99.30</strong></td><td align="right"><strong>99.65</strong></td></tr>
  </tbody>
</table>

评测设置：`gpt-6.1-sol`、`high`，每次SAG2追加1轮扩展，每题最多3次工具调用，每次返回20段，最终选10段。通用API入口无需Codex账号或CLI；历史分数来自原生MCP运行。

```dotenv
LLM_API_KEY=your_llm_key
LLM_BASE_URL=https://api.openai.com/v1
LLM_MODEL=gpt-6.1-sol
LLM_API=responses
# LLM_JSON_MODE=off   # 仅 chat API：后端在 JSON 模式下不调用工具时设为 off
LLM_REASONING_EFFORT=high
```

```bash
uv run python scripts/run_sag2_benchmark.py --mode agentic \
  --dataset musique --limit 10 --expansions 1 --max-tool-calls 3 --return-k 20
```

支持 `--llm-model`、`--llm-base-url`、`--llm-api responses|chat`、`--llm-api-key-env`、`--reasoning-effort`。服务商须支持对应工具调用格式。完整配置、Token和费用见 [Agentic指南](docs/agentic.md)及[最佳结果](results/agentic/README.md)。

## 运行时间

- 20 篇 markdown 文档（目前只支持 md 和 markdown 扩展名）索引，chunk-chars = 1000，索引秒级完成
- 普通检索时采用 seed_k = 8，Agentic 检索时采用 seed_k = 6 （但多轮后证据丢弃率还是很高，应该把 chunk-chars 搞得更小才对）
- 普通检索 3 分钟，Agentic 检索 10 分钟

## 本地 Rerank

**可选扩展。** 用本机模型替代每轮Jev评分，保留BM25、词项扩展和最终多样性排序。权重和数据准备完成后可以离线运行。

以下结果通过302接口评测，每个数据集1,000题：

<table>
  <thead>
    <tr><th rowspan="2">方法</th><th colspan="4">MuSiQue</th><th colspan="4">2WikiMultiHopQA</th><th colspan="4">HotpotQA</th></tr>
    <tr><th>R@1</th><th>R@2</th><th>R@5</th><th>R@10</th><th>R@1</th><th>R@2</th><th>R@5</th><th>R@10</th><th>R@1</th><th>R@2</th><th>R@5</th><th>R@10</th></tr>
  </thead>
  <tbody>
    <tr><td>BM25</td><td align="right">28.71</td><td align="right">37.50</td><td align="right">47.66</td><td align="right">54.50</td><td align="right">40.25</td><td align="right">58.18</td><td align="right">67.08</td><td align="right">71.58</td><td align="right">39.75</td><td align="right">58.05</td><td align="right">74.45</td><td align="right">86.95</td></tr>
    <tr><td>SAG2 + Jev（同批对照）</td><td align="right">34.24</td><td align="right">62.34</td><td align="right">80.59</td><td align="right">86.61</td><td align="right">43.55</td><td align="right">85.50</td><td align="right">97.35</td><td align="right">97.43</td><td align="right">48.30</td><td align="right">93.60</td><td align="right">98.45</td><td align="right">99.00</td></tr>
    <tr><td>SAG2 + Jina（两次扩展）</td><td align="right">31.03</td><td align="right">50.38</td><td align="right">65.61</td><td align="right">72.13</td><td align="right">43.10</td><td align="right">70.15</td><td align="right">80.80</td><td align="right">86.95</td><td align="right">46.75</td><td align="right">85.55</td><td align="right">94.35</td><td align="right">97.00</td></tr>
  </tbody>
</table>

<details>
<summary>MuSiQue：模型与流程消融</summary>

| MuSiQue 消融 | R@1 | R@2 | R@5 | R@10 | 全部证据@10 |
|---|---:|---:|---:|---:|---:|
| BM25 | 28.71 | 37.50 | 47.66 | 54.50 | 17.50 |
| BM25＋Qwen 单轮评分 | 31.66 | 45.44 | 60.17 | 66.88 | 32.50 |
| BM25＋Jina 单轮评分 | 35.01 | 52.18 | 63.04 | 67.43 | 34.70 |
| SAG2＋Qwen 两次扩展 | 22.64 | 34.75 | 55.55 | 71.61 | 44.60 |
| SAG2＋Qwen 0.6B 两次扩展 | 25.67 | 40.81 | 62.54 | 74.18 | 48.40 |
| SAG2＋Jina 两次扩展 | 31.03 | 50.38 | 65.61 | 72.13 | 43.80 |
| SAG2＋Jev 基线 | 34.24 | 62.34 | 80.59 | 86.61 | 69.00 |

单轮使用原问题与标准相关性提示词；两次扩展使用SAG2证据提示词、上下文和最终DPP。差值同时包含流程与提示词差异。`qwen3-rerank` 与Qwen 0.6B为不同型号。
</details>

```bash
# 有网络时准备依赖和固定修订权重
uv sync --frozen --group local
uv run --group local hf download Qwen/Qwen3-Reranker-0.6B \
  --revision e61197ed45024b0ed8a2d74b80b4d909f1255473 --local-dir models/qwen3-reranker-0.6b

# 数据与权重齐备后，离线跑10题
uv run --offline --group local python scripts/run_sag2_benchmark.py \
  --mode local --reranker qwen --model-path models/qwen3-reranker-0.6b \
  --dataset musique --limit 10 --expansions 2 --concurrency 20
```

支持Qwen Transformers、Jina Transformers和Apple Silicon的Jina MLX后端。Qwen权重为Apache-2.0；Jina为CC BY-NC 4.0，商业使用另需许可。自有语料、显存与批大小、完整消融见 [本地Rerank指南](docs/local-rerank.md)。

## 代码与数据目录

```text
SAG-Benchmark/
├── README.md / README-CN.md   # SAG2 introduction, results and reproduction / SAG2介绍、成绩与复现
├── sag/                      # Original SAG / 原SAG
│   ├── README.md / README-CN.md
│   ├── pipeline/ / scripts/ / prompts/
│   ├── external/             # GraphRAG, HippoRAG 2, HyperGraphRAG, Hyper-RAG, LightRAG
│   └── pyproject.toml / uv.lock / docker-compose.yml
└── sag2/                     # SAG2 and its optional extensions
    ├── README.md / README-CN.md
    ├── pyproject.toml / uv.lock / .env.example
    ├── scripts/
    │   ├── run_sag2_benchmark.py
    │   ├── sag2.py / agentic_sag2.py / local_reranker.py
    │   └── build_enterprise_index.py / run_enterprise.py
    ├── prompts/ / docs/ / dataset/ / results/ / tests/ / assets/
    ├── .cache/sag2/          # SQLite indexes / SQLite索引（运行时生成）
    └── output/              # Evaluation results / 评测结果（运行时生成）
```

两套方法分别使用各自的 `.env`、`.venv`、`dataset/` 和 `output/`；SAG2命令在 `sag2/` 执行，原SAG命令在 `sag/` 执行。原SAG使用 `--strategy sag`，由 `SAGGraphSearcher` 执行事件／实体图检索；SQLite版SAG2由 `sag2/` 独立实现。

## 复现说明与消融

### 原 SAG 论文读者

原SAG把文本组织成段落、事件和实体，通过共享实体关联证据，并结合SQL、稠密检索与LLM筛选。论文实现使用MySQL／Elasticsearch、BGE-Large-EN-v1.5和Qwen3.6-Flash。SAG2延续查询时扩展证据的思路，使用词法索引和JEV评分。

从 [sag/README-CN.md](../sag/README-CN.md) 开始，按安装、数据库初始化、上传、检索、问答、Judge、消融顺序运行。它保留原代码和原文档，使用BGE-Large-EN-v1.5与Qwen3.6-Flash等原配置；SAG2的Jev配置不能替代该配置。默认Docker容器名和存储凭据属于原项目，已有服务时先核对端口和卷。

### 索引与费用

| MuSiQue索引与费用 | 论文记录 |
|---|---:|
| 原文段落／索引单元 | 11,656 / 11,656 |
| 索引构建 | 2.36秒 |
| SQLite文件 | 25.87 MiB |
| 离线模型调用／费用 | 0 / USD 0 |
| 模型费用／100题 | USD 0.433769 |
| 模型费用／1,000题 | USD 4.326379 |

建库时间来自Apple M4 Pro、64GiB、8进程的三次中位数，包含分词、索引写入、统计和查询初始化，不含模块导入、语料加载及验证，未清系统文件缓存。费用来自历史响应，未包含机器与答案生成。详见[论文数据](results/paper/)。

<details>
<summary>MuSiQue完整对照实验（各1,000题）</summary>

| 方法 | R@1 | R@2 | R@5 | R@10 | AE@5 | AE@10 |
| --- | --- | --- | --- | --- | --- | --- |
| BM25 | 28.53 | 37.32 | 47.47 | 54.41 | 12.20 | 17.40 |
| BM25+JEV (H=0) | 31.13 | 46.79 | 60.78 | 67.93 | 26.60 | 36.00 |
| SAG2 (Ours), H=1 | 34.35 | 61.44 | 77.89 | 83.36 | 54.60 | 63.10 |
| SAG2 (Ours), H=2 | 34.30 | 62.18 | 80.68 | 86.62 | 59.00 | 69.50 |
| BM25+JEV，预算匹配 | 30.64 | 46.58 | 61.57 | 69.82 | 29.10 | 39.60 |
| SAG2 (Ours)，去上下文 | 31.20 | 48.04 | 66.32 | 76.25 | 37.20 | 52.20 |
| 词项扩展，仅最终 JEV | 31.23 | 45.43 | 57.17 | 61.34 | 25.50 | 29.60 |
| RM3 | 21.79 | 28.50 | 39.69 | 47.83 | 9.80 | 15.70 |
| RM3+final JEV | 30.88 | 45.76 | 60.19 | 66.93 | 29.80 | 37.20 |
| GAR-BM25 | 28.71 | 37.50 | 47.66 | 54.50 | 12.10 | 17.50 |
| GAR-BM25+final JEV | 30.91 | 48.61 | 64.63 | 73.11 | 34.70 | 46.10 |

H表示初始检索后的追加轮数，H0/H1/H2来自同次运行；预算匹配对照匹配段落判断数，未匹配tokens与费用。[对照数据](results/paper/controlled-study.json) · [统计分析](results/paper/controlled-analysis.json)
</details>

### 索引与实验设置

当前切片与SAG-Desktop保持一致：目标约2,200个UTF-16单位，保留完整句子和章节路径；同章节采用约80字符的完整句子重叠。索引保存原文位置，不添加LLM批注。词法评分已启用统计缓存、候选筛选、并行扩展和索引统计复用。

索引格式与切片策略写入签名。同配置可以复用；改变切片会改变候选边界与分数。Enterprise旧格式需匹配的读取器；不要覆盖原索引来处理兼容问题。

### 离线核对

以下命令在 **SAG-Benchmark/sag2/** 目录执行。

```bash
uv run python scripts/verify_paper_results.py
uv run python scripts/verify_agentic_results.py
uv run python scripts/verify_rerank_results.py
uv run pytest -q
uv run ruff check scripts tests
```

HTTP 499会在当前请求继续重试；500、超时等临时失败有重试上限，详见运行代码和各模式指南。运行前确认主机、接口、并发和输出目录。
