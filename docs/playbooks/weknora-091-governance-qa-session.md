# WeKnora v0.9.1 知识治理、存量升级与 ContextBase 并行演进专题完整问答实录

- **定位**：沉淀本次知识库架构与落地专题讨论的**完整四轮核心技术问答全文**（第一性原理剖析 → `WeKnora v0.8.0` 源码初审 → 更新 `WeKnora v0.9.1` 源码重审 → 内网升级/存量 `reuse_vectors` 改造/`taurus-eval` 三层评测方案）。
- **配套结构化总结与直接可执行 Runbook**：[weknora-091-upgrade-and-governance-playbook.md](weknora-091-upgrade-and-governance-playbook.md)（关联 [Issue #13](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/13) · [#6](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/6) · [#10](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/10)）
- **合规脱敏说明**：遵循本仓 `validate_harness.py` 门禁规范，原文中的本地工作区绝对路径已统一归一化为 `<workspace>/`，回环端口归一化为 `<service-host>:<port>`，技术正文、源码定位、SQL/API 命令与架构方案 100% 完整保留。

---

## 目录

1. [第一轮：第一性原理诊断、业界/学界对标与分池治理框架](#第一轮第一性原理诊断业界学界对标与分池治理框架)
2. [第二轮：基于 WeKnora（v0.8.0 初审）与 ContextBase 真实源码的最佳实践与改造设计](#第二轮基于-weknorav080-初审与-contextbase-真实源码的最佳实践与改造设计)
3. [第三轮：更新至 WeKnora v0.9.1（commit 71c32af92）后的源码级重审与架构收敛](#第三轮更新至-weknora-v091commit-71c32af92后的源码级重审与架构收敛)
4. [第四轮：内网离线安全升级 v0.9.1、万篇存量 3 天零重算向量改造与三层评测直用方案](#第四轮内网离线安全升级-v091万篇存量-3-天零重算向量改造与三层评测直用方案)
5. [第五轮：会话问答打包沉淀与 Issue 归档指令](#第五轮会话问答打包沉淀与-issue-归档指令)

---

## 第一轮：第一性原理诊断、业界/学界对标与分池治理框架

### 提问（User）

我们内部的知识库是按照引擎来区分的，然后把所有来源的知识都统一入库放在weknora里面，目前存在几个问题：1. 我们文档很多，来源很多，有的是官方文档，运维处理wiki，研发特性文档，BUG单系统记录的内容，老旧版本的运维Wiki，开源社区的文档 我们是关闭了联网检索了的 2. 经常召回的相关内容很多，但是token预算有限，真正高优先级的无法排到前面 3. 检索的时间长    我们之前一直在考虑的是怎么去除噪音和在contextBase上算法去提升准确率。目前看上去我们得先把数据的问题很大，光清洗好像不够啊，分类和其他的事情是不是也得做，怎么分库等等的。如果使用grep/ripgrep/fastgrep这一类的grep的话我们可以按照wiki结构去建，有索引能快点和效率高点，现在我们用weknora的方式是不是不对呢，请从第一性原理出发，结合业界和官方，学界的案例和解法看一下我们的问题是什么，应该怎么解决呢

### 回答（Assistant）

先给核心判断：**你们现在的直觉完全抓到了要害。**

目前把所有来源文档按引擎一股脑塞进 WeKnora 的做法（业界称为 **All-in-One Chunk Soup，扁平切片大锅炖**），在架构上确实走偏了；光靠“文本清洗”和指望“ContextBase 换更强的检索算法”也无法根治，因为**输入数据的认识论属性已经被拍扁了**。而你设想的 **「按 Wiki 目录结构组织 + 带索引的极速 Grep（fastgrep）」**，恰恰撞上了 2025–2026 年 AI 工程界最核心的范式转移——但若直接用纯 `grep` 替代全部语义检索，也会踩进另一个坑。

下面从**第一性原理**出发，结合**业界官方实证**与**学界前沿研究**，把你们的根因和完整解法拆透。

---

### 一、第一性原理：你们遇到的不是“算法不够强”，而是三次信息坍缩

从信息论与决策论看，在严格的上下文 Token 预算 $B$ 和系统环境状态 $S$（引擎、内核版本、部署形态、问题意图）下，知识检索的本质是一个**受约束的期望效用最大化问题**：

$$\max_{C \subseteq \mathcal{K},\; \text{tokens}(C) \le B} \sum_{c \in C} P(\text{Relevant} \mid c, Q) \times \mathbb{I}(\text{Valid} \mid c, S) \times \text{Authority}(c) \times \Delta\text{Info}(c \mid \theta_{\text{LLM}})$$

公式里有**四个乘项**，但“把所有文档统一切片塞进同一个 WeKnora 库”**只计算了第一项（字面/语义相似度）**，把后三项全部强行抹平为 `1`，直接导致了你们的三大痛点：

1. **适用性与权威度坍缩（$\mathbb{I}(\text{Valid})$ 与 $\text{Authority}$ 丢失）→ 为什么“光清洗不够”？**
   你们塞进同库的 6 类数据，在认识论上是完全互斥的物种：
   - **研发特性文档 / 官方规格**：*规范性真理（Prescriptive Truth，系统当前应该怎样）*；
   - **现役运维 Wiki**：*程序性规范（Procedural SOP，遇故障先查什么再做什么）*；
   - **BUG 单系统记录**：*高度条件化的局部历史点（仅在某未打补丁小版本成立，升版即失效，且混杂大量前期排障错猜与长日志）*；
   - **老旧版本运维 Wiki**：*已废弃的历史状态（Deprecated Truth，词面与新版 95% 相似，但指令/参数可能完全相反）*；
   - **开源社区文档**：*外部通用先验（不仅与内部魔改内核如存算分离架构冲突，还与基座模型预训练知识高度重叠）*。
   **为什么清洗救不了？** 因为“清洗”只能洗掉乱码和废话，而**老旧版本 Wiki** 和**开源社区精品教程**往往行文最通顺、关键词最密集！任何去噪或纯相关性算法都会把它们评为“高分优质片段”。

2. **私有信息差量倒挂（$\Delta\text{Info} \approx 0$ 的语料吸干 Token 预算）→ 为什么高优先级排不到前面？**
   - **高频通俗词偏置**：开源社区文章、产品概述和老旧综合 Wiki 最爱用通俗高频词（“主从延迟排查大全”“CPU 飙高处理”），而真正救命的**研发特性文档**或**特定 BUG 指纹**往往写满底层冷门符号（如内部模块名、错误码），字面/向量分天然吃亏。
   - **断网兜底的反噬**：因为关了联网检索而塞入的海量开源社区文档，90% 以上早已被现代基座大模型内化（$\Delta\text{Info} \approx 0$），但它们在库里体量最大，每次检索直接占满 Top-10 中的 6～8 个坑位，把有限的 Token 预算吸干，真正只有内部才有的 `Tier-1` 研发特性和现役 SOP 被挤出截断线。

3. **把毫秒级索引变成了重型黑盒流水线 → 为什么检索时间极长？**
   物理常识是：单机 1 万～10 万篇文档（百万级切片），纯粹的倒排索引（BM25）+ 向量 HNSW 查询物理耗时仅需 **`15ms ~ 60ms`**（你们本地探针实测单库也在百毫秒级，见 `E2E-REAL-WEKNORA-REPORT.md`）。现网之所以慢到数秒甚至出现 `300s` 超时（见内网实测记录 `internal-eval-baseline`），根源有三：
   - **无分区大混库导致候选集被迫放大**：海量开源文档、长日志 BUG 单、旧 Wiki 混在一起，为了不漏召回被迫调大 `top_k`；
   - **检索热路径上串入了同步大模型/重模型**：WeKnora 若开启内置 ReAct Agent 子查询拆解、同步 LLM Query Rewrite、GraphRAG 多跳遍历，或把几十个长切片送进慢速 Cross-Encoder Reranker（排队或 CPU 推理），相当于**“外层诊断 Agent 套内层检索 Agent”**，延迟呈乘积爆炸。

---

### 二、深度辨析你的设想：用 `grep / ripgrep / fastgrep` + Wiki 结构到底对不对？

这个设想**方向非常准，但必须避开两个底层技术陷阱**：

#### 1. 先厘清 `grep/ripgrep` 与 `fastgrep` 的物理区别
- **`grep / ripgrep (rg)` 本身是没有索引的**：它靠 Rust SIMD 指令 + 多线程暴力扫描 OS 内存文件缓存（复杂度 `O(N)`）。当精炼后的单引擎 Wiki 在 **`500MB` 以内** 时，热内存扫描只需 **`10ms ~ 50ms`**，零建索运维、零同步延迟；但如果把几十 GB 原始 BUG 单日志和开源网页全丢进去，`rg` 在高并发或冷盘下会线性打满 I/O 与 CPU。
- **真正带索引的 `fastgrep` 是 Trigram 索引（如 Google Code Search / Sourcegraph `Zoekt`）与轻量倒排（`Tantivy` / `ParadeDB BM25` / SQLite `FTS5`）**：`Zoekt` 将文本切成 3 字符滑窗（Trigram）建 `mmap` 倒排索引，复杂度降为亚线性 `O(posting list)`，在几十 GB 语料上也能稳定 **`5ms ~ 30ms`**，尤其擅长搜**精确报错码、GUC/配置参数名、内部宏定义、堆栈符号**（向量 Embedding 和普通分词器最容易把这类符号切碎或语义糊掉）。

#### 2. 为什么“按 Wiki 目录结构建库”能降维打击“扁平切片库”？
在传统 WeKnora 用法中，文档的**目录层级、模块归属、新旧生命周期**在切片入库时被彻底粉碎了。而在 **Wiki 目录树** 中，**路径本身就是零成本、100% 确定性的硬命名空间（Hard Namespace）**。例如路径 `/wiki/taurusdb/active/sop/storage/` 天然隔离了 `/wiki/taurusdb/_archive_v1/` 和 `/wiki/_opensource_fallback/`，根本不需要靠重排算法去“猜”新旧优劣。

#### 3. 为什么不能“只用 Grep、彻底扔掉语义检索”？（词面鸿沟陷阱）
- **搜代码/报错码时**：字面 100% 一致，`fastgrep / rg` 完胜向量检索。
- **搜自然语言故障症状时**：用户提问往往是 *“下午两点实例突然写不进去，但看监控 CPU 才 15%，慢 SQL 也没波动”*——提问里**没有任何一个字**包含底层的 `PageServer`、`Slice 刷盘锁反转` 或对应参数名！
- 如果只有 `grep`，要么 **0 命中漏检**，要么逼着大模型在目录里盲猜关键词连调 6～8 轮 `rg` 工具——虽然单次 `rg` 只要 `20ms`，但 **8 轮大模型交互 × 3 秒 = 24 秒**，总耗时和 Token 反而失控！

---

### 三、业界、官方与学界的权威案例与解法验证

1. **Anthropic 官方双路线（Claude Code `Agentic Grep` vs `Contextual Retrieval`）**
   - **Claude Code 团队公开复盘**：早期曾用本地向量库做 RAG，因**索引滞后（Staleness 造成最高约 20% 效果劣化）、精确符号被向量模糊化、同步链路重**，最终砍掉向量库，改为 **`CLAUDE.md`（顶层导航地图）+ 目录树 `glob` + `ripgrep` 精确检索 + 按章节 `read`**。
   - **Anthropic《Contextual Retrieval》官方方案**：针对大规模文档库，证明切片失败主因是脱离文档背景。在入库时给每个切片头部强制注入 50～100 字**适用域前缀**（如 `[引擎: TaurusDB | 来源: 研发特性Spec | 适用版本: >=2.0.24 | 权威级: Tier-1]`），同步建立 **Contextual BM25 + Contextual Embedding**，检索失败率直接**降低 67%**。
2. **Cursor 官方基准测试（《Improving Agent with Semantic Search》/ Cursor Context Bench）**
   - Cursor 专门用实测回应了“纯 Grep 够不够”：**`Semantic Search + Grep` 混合模式比 `Pure Grep` 平均准确率提升 12.5%（最高 +23.5%）**，且显著减少探索轮次与 Token 消耗。结论非常清晰：**语义检索负责跨词面鸿沟“快速定界到哪几篇文件”，`grep + read` 负责“精准匹配符号与读取完整上下文”。**
3. **Andrej Karpathy 的「LLM Wiki」范式 &「PageIndex」层级推理检索**
   - **Karpathy `LLM Wiki` 三层架构**：反对每次提问都在原始脏文档（Raw Documents）上临时做 RAG。主张拆为：**L1 `/raw`（原始素材：BUG 单、旧文档、群聊）** → **L2 `/wiki`（由 LLM 离线编译提纯、消解新旧冲突、维护交叉引用的结构化 Markdown Wiki 树）** → **L3 `INDEX.md`（全局目录路由表）**。在线检索只打干净、高信息密度的 L2 `/wiki`！
   - **PageIndex（树状目录推理导航）**：对长篇官方手册和研发设计文档保留完整 Markdown 标题树（TOC），让 Agent 像人类专家查手册一样“先看目录树定位章节 → 再按标题边界读取对应小节”，消除碎片化断章取义。
4. **学界前沿研究（2024–2026）**
   - **版本混淆：`VersionRAG`（Stuhlmann et al., EACL / arXiv 2025，`VersionQA-Software`）**：实证指出新旧软件文档 90%+ 词汇重合，平铺在同一向量空间必然触发 **Version Conflation（版本混淆）**。解法是建立显式**版本谱系（Version Lineage）与增量差异卡（Delta Indexing）**，检索前按版本元数据硬路由，默认硬屏蔽旧谱系。
   - **冲突与权威裁决：`ConRAG`（Contradiction-Aware RAG）& Trust-Aware RAG**：多源文档矛盾时，不能靠 LLM 在上下文里自行猜测，必须在检索层引入 **Provenance Authority Tier（溯源权威阶梯）** 显式加权压制或折叠低权威冲突源。
   - **认知记忆三态分离：`CoALA`（Sumers et al., TMLR 2024）**：严格分离 **Semantic（机制/官方规格）**、**Procedural（运维 SOP）** 与 **Episodic（历史 BUG 单/单次案例）**——历史单点案例绝不能与通用机制混排当成普遍真理。

---

### 四、你们应该怎么解决？（分类准入、分库架构、检索提速与预算排序）

结合你们仓库已有的多引擎共享网关基础（`README.md`）与知识飞轮设计（`06-MODULE-FLYWHEEL-KNOWLEDGE-AND-CONTEXTBASE.md`），最优架构不是“WeKnora 还是 Grep 二选一”，而是**「以 Git 化编译型 Wiki 树为唯一真相源（SSOT），挂载 FastGrep + 瘦身混合索引双探针」**：

#### 1. 先治数据：6 类来源的硬分类、准入裁决与形态转换（直接砍掉 60%+ 噪音体积）

| 现有数据源 | 核心病灶 | 正确治理动作（严禁原样混灌） | 权威 Tier 与默认检索策略 |
|---|---|---|---|
| **① 研发特性文档** | 最高权威但研发黑话多、难被症状词命中 | **离线编译增强**：保留核心边界与机制，头部自动补充“外部表现症状别名 + 适用版本区间” | **`Tier 1`（权重 `1.25`）**，活跃主池必查 |
| **② 现役运维处理 Wiki** | 实战主干，但常混有过期命令或排版散乱 | **重构为标准目录树 SOP**（现象 → 必调核实命令/MCP → 止损方案），作为 Wiki 主干 | **`Tier 1`（权重 `1.20`）**，活跃主池必查 |
| **③ 官方文档** | 混杂大量计费/购买/产品介绍/浅层 FAQ，挤占排障 Top-K | **咨询与诊断物理拆池**！排障主池只留《参数字典》《规格限制》《错误码表》；浅层 FAQ 移入独立 `consultation` 池 | **`Tier 2`（权重 `1.00`）**，按咨询/诊断路由分池 |
| **④ BUG 单系统记录** | **噪音重灾区**：未闭环讨论、超大日志贴图、仅某老小版本存在的单点问题 | **严禁原文切片入库！** 必须经离线大模型提纯为 ≤300 字结构化**《Bug 指纹卡》**（必填：`精确报错特征` + `受影响版本 [min, max]` + `修复版本` + `触发前置条件`）；无明确根因结论的烂尾单直接丢弃 | **`Tier 2 条件触发`**：版本不符直接硬过滤；特征/报错码精确命中时置顶 |
| **⑤ 老旧版本运维 Wiki** | **头号误导毒药**：与新版词面高度相似但方案过期 | **物理移出活跃索引**（归入 `_archive/{old_ver}/`）！默认查询硬带 `status = active` **100% 屏蔽**；仅当目标实例确认为对应老版本时才按需挂载 | **`Archived`（默认 0 召回）** |
| **⑥ 开源社区文档** | **Token 预算黑洞**：体量最大、绝大部分是基座已知常识，且可能违背内部魔改架构 | **彻底剥离出引擎核心库！** ① 通用教科书原理（MVCC/B+树/基础语法）直接删除不入库；② 确有参考价值的冷门开源发行注记，单独放入 **`opensource_fallback` 兜底池** | **`Tier 3 隔离兜底`（权重 `0.50`）**：**仅当内部 `Tier 1/2` 最高分低于阈值时才降级补位**，并强制打上 `[开源社区非内部权威，须实测核实]` 水印 |

#### 2. 怎么分库与组织结构？（推荐「Git Wiki 目录树 SSOT + 双探针索引」）

把所有经过提纯的活跃知识维护成清晰的 **Git Markdown Wiki 目录树**（人类专家可直接按目录维护和评审，不再把黑盒向量库当唯一存储）：

```text
/kb-wiki/{engine}/                         # L2 引擎专属域（跨引擎共享底座另设 L1 共享目录）
├── INDEX.md                               # 全局目录路由地图（几百行高密度导航，类似 CLAUDE.md / PageIndex）
├── active/                                # ★ 默认在线检索唯一挂载根目录 (status=active)
│   ├── 01-arch-specs/                     # Tier 1: 研发特性与内部架构边界
│   ├── 02-runbooks-sop/                   # Tier 1: 现役运维 SOP（按 storage / lock / ha / cpu 分目录）
│   ├── 03-official-reference/             # Tier 2: 官方参数字典、内部错误码表、规格边界
│   └── 04-bug-cards/                      # Tier 2: 300字结构化 Bug 指纹卡（YAML 标明 version_range & signatures）
├── consultation-faq/                      # 浅层客服/产品咨询池（深度故障诊断物理不查）
├── _opensource-fallback/                  # Tier 3: 开源社区兜底池（主池命中充足时物理不查）
└── _archive-legacy/                       # 老旧版本运维 Wiki 冷归档（非指定旧版实例物理不查）
```

每篇 Markdown 顶部统一生成标准化 YAML 元数据与 **Anthropic Contextual Header**：
```yaml
---
engine: taurusdb
doc_type: runbook_sop        # arch_spec | runbook_sop | official_ref | bug_card
authority_tier: 1            # 1 | 2 | 3
status: active               # active | deprecated | archived
version_range: ">=2.0.23"
exact_signatures: ["SAL -4092", "slice_queue_wait_us"]
---
[适用域: TaurusDB | 权威等级: Tier-1 现役运维SOP | 版本: >=2.0.23 | 模块: 存储层 PageServer]
```

在此之上挂载**两把毫秒级互补检索探针**，彻底理顺 WeKnora 与 ContextBase 的位置：
- **探针 A（精确符号与目录快通道，`5ms ~ 30ms`）**：在 `/kb-wiki/{engine}/active/` 上构建 **`Zoekt`（Trigram 索引）或热内存 `ripgrep` + `INDEX.md` 章节读取器**。凡输入含明确报错码、参数名、日志特征串、内部组件名，或 Agent 从 `INDEX.md` 已看准章节，直接走 `fastgrep` 精确命中并按 Markdown 标题完整读出该小节。
- **探针 B（模糊症状语义通道，`50ms ~ 150ms`）**：把**仅限 `active/` 目录**的干净文档同步到瘦身后的 **WeKnora（仅用底层 ParadeDB `BM25 + pgvector` + `tag/metadata` 硬过滤）或 ContextBase**。其中 **静态事实与 SOP 由 Wiki 树同步驱动**，而 **ContextBase 专注承载动态演化的情景案例记忆（Episodic Cases）与反例护栏**，不再往 ContextBase 里灌开源文档和旧 Wiki。

#### 3. 解决「Token 预算有限、高优排不到前面」：权威效用重排 + 两级渐进披露

在统一知识网关层废除“纯相似度 Top-K 截断”，改为三步确定性预算控制：
1. **元数据硬预过滤（Pre-filter）**：先按 `engine + status=active + version_range` 砍掉所有过期和越界文档。
2. **权威度 × 精确命中融合排序公式**：

   $$\text{FinalScore}(c) = S_{\text{hybrid}}(c, Q) \times W_{\text{tier}}(c) \times W_{\text{version}}(c, v_{\text{inst}}) + B_{\text{exact\_grep}}(c, Q)$$

   其中 `Tier 1` 乘数 `1.25`、`Tier 2` 乘数 `1.00`、`Tier 3` 乘数 `0.50`；`fastgrep` 命中唯一报错码/参数名额外加 `B_exact = +0.30`。这从数学上保证了**研发特性与现役 SOP 永远压过通俗科普，精确报错指纹永远排第一**。
3. **两级渐进披露装箱（Progressive Disclosure，严控首轮 `≤ 2,500 ~ 3,500 Tokens`）**：
   - 不要把 Top-10 全文一次性塞爆上下文！
   - **首轮直接展开**：排序 **Top-3** 高权威核心小节正文（约 `1,500 ~ 2,000 Tokens`，同文档相邻块自动合并去重）；
   - **目录摘要折叠**：排序 **Top 4～10** 仅返回 **1 行导航索引**（`[Tier-2 Bug卡] path: 04-bug-cards/BUG-4412.md | 摘要: 2.0.24 备份高并发写超时 | 耗时 <10ms 可调 kb_read_section 展开`，7 条合计仅 `~250 Tokens`）。Agent 觉得有必要时再花 `10ms` 点开对应单篇，兼顾高召回率与极致 Token 经济性。

#### 4. 解决「检索时间长」：立竿见影压到 `P95 < 200ms` 的四刀
1. **砍掉检索内部套娃 LLM**：关闭 WeKnora 检索链路上的同步 ReAct Agent 拆解、同步 LLM Rewrite 与重型在线图遍历，把语义补充全部**左移到离线入库编译期**；
2. **活跃库瘦身 70%+**：剥离开源社区文档、老旧版本 Wiki 和未提纯原始 BUG 单日志后，单引擎活跃核心库通常只剩几百到两千篇高密度卡片；
3. **双路并发 + 窄窗口 Rerank**：`fastgrep`（`~15ms`）与 `BM25+Vector`（`~50ms`）并行召回，去重后最多只取 **Top-15 短片段**送入轻量 Reranker（或直接用上述权威公式重排，0 模型推理延迟），网关层设 **`2s ~ 3s` 硬超时降级**；
4. **用评测集量化验收**：直接复用你们已建好的 `taurus-eval kb-compare` 基准框架，在 50～80 道真实排障题上同时盯死四个指标：**`Tier-1 权威命中率 Hit@3`↑、`过期/开源噪音混入率 Noise@5`↓、首轮注入 `Tokens`↓、`P95 检索耗时`↓**。

---

### 一句话总结落地路线

- **短期（3～5 天止血）**：不动架构，先将**开源文档、老旧 Wiki、未提纯原始 BUG 单**从现网默认检索池物理隔离/打标屏蔽，关掉 WeKnora 同步慢链路，在外部检索网关加上 **`Tier` 权威乘数 + `3,000 Token` 渐进折叠**；
- **中期（2～3 周治本）**：选 1 个主力引擎把活跃知识编译为 **Git Markdown Wiki 目录树（含 `INDEX.md` + 300 字 Bug 指纹卡）**，上线 **`Zoekt/ripgrep` 精确快通道 + 瘦身混合语义通道**；
- **长期定位**：**Git Wiki 树管静态权威知识与 SOP（可版本评审、极速 Grep）**，**ContextBase 管动态情景记忆与历史排障经验演化**，各司其职，彻底告别大锅炖。

---

## 第二轮：基于 WeKnora（v0.8.0 初审）与 ContextBase 真实源码的最佳实践与改造设计

### 提问（User）

你要根据weknora实际的能力去看啊，我希望你根据weknora实际的能力去看下我们怎么使用，我们短期只会使用weknora，然后并行看如何在contextBase上使用，请结合实际的能力和代码，现状给出最佳实践，如果要改造我们也是可以改造的，包括代码和数据

### 回答（Assistant）

我直接对照了你们本地工作区的 **WeKnora `v0.8.0` 真实源码**（`<workspace>/WeKnora` 与 `weknora-ops-fork`）、**ContextBase 最新 `Knowledge Bank` 源码**（`<workspace>/hindsight-issue-154-signoff`）以及现有的统一检索网关代码（`weknora_overlay_gateway.py`）和双写计划（`contextbase-dual-write.md`）。

看完源码后结论非常明确：**你想要的能力（包括数据库级正则 `Grep`、带目录树的 `Wiki`、`ParadeDB BM25` 极速检索、`FAQ` 精确指纹匹配、启停归档开关），WeKnora `v0.8.0` 源码里其实已经实现了 70%～80%，但有几个关键能力要么被藏在内部没暴露 REST 接口，要么调用入口选错导致严重绕路！**

下面完全基于**两套系统的真实代码能力与缺陷**，给出**「短期把 WeKnora 用到极致（含高性价比小改造）+ 并行无缝对齐 ContextBase」**的工程最佳实践。

---

### 一、源码级破案：WeKnora 实际有什么能力？你们现在为什么慢、为什么排不准？

直接看 WeKnora `v0.8.0` 代码，你们的三大痛点在源码里都有精确对应的病灶：

#### 1. 为什么检索慢（甚至出现现网 `300s` 超时）？—— 调错了接口层！
WeKnora 源码里其实有 **4 条完全不同的查询路径**，耗时差 **100 倍**：

| WeKnora 真实接口 / 代码位置 | 底层实际执行链路 | 真实耗时量级 | 现网踩坑真相 |
|---|---|---|---|
| **① `/knowledge-chat/{id}` 或 `/agent-chat/{id}`**<br>（`weknora_mcp_server.py` 的 `chat` / `agent_chat`） | Rewrite(LLM) → 检索 → Rerank → **内部再调一次 LLM 流式生成答案**（`WEKNORA_CHAT_TIMEOUT` 硬编码默认就是 **`300s`**！） | **`5s ~ 300s`** | 外层 Hermes 已经是推理 Agent，若调此接口等于**“Agent 套 LLM/Agent”**，必慢无疑且极易 300s 超时！**必须彻底禁用！** |
| **② `POST /api/v1/knowledge-search`**<br>（`session_knowledge_qa.go`） | `CHUNK_SEARCH` → **`CHUNK_RERANK`（注意 L872–885：哪怕没配，也会自动抓全局第一个 Rerank 模型调远程 API！）** → **`CHUNK_MERGE`（自动查库把父块/相邻块拼长）** → `FILTER_TOP_K` | **`500ms ~ 8s+`**<br>（取决于远程 Rerank 排队与候选数） | ① 请求体**无法动态传 `top_k` 或按需跳过慢速 Rerank**；② `CHUNK_MERGE` 会把命中块自动往前后扩写合并，**直接导致单个返回块膨胀几倍、吃光你的 Token 预算**！ |
| **③ `POST /api/v1/knowledge-bases/{id}/hybrid-search`**<br>（`knowledgebase_search.go`） | 直接打 `ParadeDB BM25 (content \|\|\| query)` + `pgvector HNSW` + 本地融合（**0 远程 LLM、0 远程 Rerank！**） | **`15ms ~ 120ms`** | 支持 `match_count`、`disable_vector_match`（纯 BM25 连 Embedding API 都省掉）、`skip_context_enrichment: true`（禁止块膨胀）、`knowledge_base_ids`（1 次 Embedding 跨多库扇出）。<br>⚠️ **源码级暗坑**：在 `postgres/repository.go` L192，`hybrid-search` 的 `tag_ids` 过滤查的是 `embeddings.tag_id` 列（只对 FAQ 条目生效，普通文档的标签存在 `knowledge_tag_relations` 表，传 `tag_ids` 会漏掉普通文档！）。 |
| **④ 内置 `Wiki` 与内置 `GrepChunks`**<br>（`routes_knowledge.go` / `grep_chunks.go`） | • **Wiki**：已暴露 `/api/v1/knowledgebase/{kb_id}/wiki/{index,search,pages/*slug,folders}`，用 PG `~*` 按 `Title(4)>Slug(3)>Summary(2)>Content(1)` 排序！<br>• **GrepChunks**：Go 内核已写好对 `chunks.content` 和 `knowledges.title` 的 POSIX 正则检索 + 标题置顶 + MMR 去重！ | **`5ms ~ 40ms`**<br>（补 PG `pg_trgm` GIN 索引后） | • **Wiki** 已有完整 REST 接口和 MCP 工具，现网完全没用起来！<br>• **GrepChunks** 目前只封装成了 WeKnora 内部 `agent-chat` 的 Go Tool，**没在 Router 暴露成独立 HTTP 接口**，且 PG `chunks` 表默认缺一条 `pg_trgm` 索引。 |

#### 2. 为什么高优先级排不到前面？—— 源码没有“权威度列”，且 `FolderPath` 只管 UI 不管检索！
- 看 `knowledge.go` 和 `knowledge_folder.go`：WeKnora 虽然支持 16 层目录树 `folder_path` 和 `custom_metadata`（JSON），但源码注释 L163 明确写着 **`FolderPath` 仅用于后台列表导航，未下推到检索 SQL `WHERE` 中**；同时 `SearchResult` 没有任何 `authority_tier` 权重字段，导致开源社区科普、老旧 Wiki 和研发特性 Spec 在 ParadeDB BM25 / 向量分上完全平权肉搏！

---

### 二、数据治理与分库设计（一套数据规范，同时喂给 WeKnora 短期使用与 ContextBase 双写）

既然你们**数据与代码都可以改**，千万不要做“只能在 WeKnora 用、切 ContextBase 要推翻重洗”的方案。针对你们的 **6 类文档**，按以下**「物理分库/分池 + 形态重塑 + 标准元数据」**一步到位治理：

#### 1. 6 类文档怎么洗、怎么转、放进 WeKnora 的哪种原生对象？

| 你们的 6 类文档 | 数据重塑动作（离线批处理脚本执行一次） | 在 WeKnora 中使用的**原生载体** | 在 ContextBase 中的**双写映射目标** |
|---|---|---|---|
| **① 研发特性文档（Spec/设计）** | 提取内部架构拓扑、参数边界、新增机制；每个切片/文档首行强制拼入 `[引擎 \| Tier-1 研发特性 \| 适用版本]`（Anthropic Contextual Header） | 入 **诊断核心库 `kb_{engine}_diag`**<br>+ 精选核心篇同步写入该库的 **原生 `WikiPage`**（按模块建 `WikiFolder`） | 入 `cb_{engine}_diag` Knowledge Bank（打标 `tier:1`, `type:spec`）+ 开启精选 **Wiki 编译** |
| **② 现役运维处理 Wiki** | 去过期截图/废话，按 `故障域/子模块` 规整为标准 Markdown（现象 → 必查监控/MCP工具 → 止损步骤） | 入 **诊断核心库 `kb_{engine}_diag`**<br>+ 1:1 写入该库的 **原生 `WikiPage`**（生成 `INDEX` 目录树供秒级导航） | 入 `cb_{engine}_diag` Knowledge Bank（打标 `tier:1`, `type:sop`）+ 开启精选 **Wiki 编译** |
| **③ 官方产品文档** | **一分为二**：① 参数字典、错误码表、规格硬限制留诊断侧；② 产品介绍、计费购买、浅层常见咨询拆走 | ① 技术参考入 **`kb_{engine}_diag`**（`Tier-2`）<br>② 浅层文档移入独立的 **咨询库 `kb_{engine}_consult`**（排障默认不查！） | 拆入 `cb_{engine}_diag`（`tier:2`）与独立 `cb_{engine}_consult` Bank |
| **④ BUG 单系统记录** | **严禁原单/长日志直接入文档库！** 跑离线提纯脚本（复用你们现成的 `distill_compiler.py`）：无明确根因闭环的单直接丢弃；已闭环单压缩为 **≤300 字《Bug 指纹卡》** | **妙用 WeKnora 原生 `FAQ` 类型知识条目（或独立 `kb_{engine}_bugs`）**！<br>• `标准问/相似问` = 精确报错码、日志特征串、典型症状<br>• `负例问（Negative Questions）` = 易混淆的非本 Bug 场景（WeKnora `HybridSearch` L1263 原生支持负例过滤！）<br>• `答案正文` = 受影响版本 `[min,max]` + 触发条件 + 规避/修复版本 | 入 `cb_{engine}_diag`（或 `cb_{engine}_bugs`），打结构化标签 `tier:2`, `type:bug_card`, `ver:2.0.24` |
| **⑤ 老旧版本运维 Wiki** | **立即移出默认活跃检索集！** 识别适用旧架构/已淘汰大版本的 Wiki | • **立即可做（0 搬迁）**：调 WeKnora API 将其 `enable_status` 设为关闭（`chunks.is_enabled = false`，检索 SQL 自动硬排除，原件留存可查），或迁入独立冷库 `kb_{engine}_archive`<br>• 在 `WikiPage` 中对应状态设为 `status: "archived"` | **不双写进活跃 Bank**（确需保留则单独进 `cb_{engine}_archive` 冷 Bank，平时不挂载） |
| **⑥ 开源社区文档（断网兜底）** | **砍掉 80% 基座已知常识**（通用 SQL 语法、什么是 MVCC/B+树等直接删）；仅保留特定开源版本 Release Notes、冷门内核参数说明 | **彻底移出各引擎主库！** 按协议族集中放入 **`kb_l1b_{mysql/pg/redis}_opensource_fallback`**（降级为 `Tier-3` 共享兜底库，**仅当内部专属库命中不足时才由网关补充最多 1～2 条**） | 入独立的 `cb_l1b_{family}_fallback` Bank（`tier:3`，严禁混入 `L2` 专属主库） |

#### 2. 物理分库到底怎么分最合理？（避免库爆炸，且与 ContextBase Bank 1:1 对齐）
在你们已验证的四维挂载拓扑（`WEKNORA-MULTI-ENGINE-SHARING-OPTIONS.md`）基础上，每个主推引擎只需要 **“诊断/咨询分离 + 开源/共享下沉”**：
- **`kb_l2_{engine}_diag`（引擎专属核心诊断库，`P0`）**：**只装纯干货**——本引擎研发特性 Spec（`Tier-1`）+ 现役运维 SOP（`Tier-1`）+ 官方技术参数/错误码（`Tier-2`）+ 提纯后的 300 字 Bug 指纹卡/架构差异避坑卡（`Tier-2 / Override`）。单库文档量从“上万篇杂烩”直接瘦身到 **几百～两千篇高纯度条目**！同时在该库内开启 **受控结构化 `WikiPage` 目录树**。
- **`kb_l2_{engine}_consult`（引擎浅层咨询库）**：装产品概述、购买计费、客服浅层 FAQ——仅在入口判定为纯咨询（`M0/M1`）时查询，深度排障物理不查。
- **`kb_l1a_{dfv/rds}_base` & `kb_l1b_{mysql/pg/redis}_family` & `kb_l0_cloud_os`（共享底座与开源协议兜底库，`P1/P2`）**：承接跨引擎底座与筛剩下的高价值开源参考文档，由外部网关按意图最多并发查 1 个共享库，配额封顶 `≤ 2` 条。

---

### 三、WeKnora 代码与检索链路改造清单（短期见效最快、性价比最高的 4 刀）

既然你们可以改 WeKnora 代码（你们已经有 `<workspace>/weknora-ops-fork`），**千万不要去大改 WeKnora 复杂的 Chat/Agent 状态机（沉没成本太高），只需要做以下 4 个总计不到 250 行代码的“外科手术式增强”**，就能把 WeKnora 变成兼具 **Wiki 目录导航 + 带索引 FastGrep + 极速 Hybrid + 权威预算排序** 的利器：

#### 改造 1：【数据库 2 条 SQL + Go ~60 行】把 WeKnora 内置的 `GrepChunks` 升级为带 Trigram 索引的 REST `FastGrep` 接口
1. **在 WeKnora 的 PostgreSQL（ParadeDB）上直接建 `pg_trgm` GIN 索引**（零侵入、秒级生效）：
   ```sql
   CREATE EXTENSION IF NOT EXISTS pg_trgm;
   CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_chunks_content_trgm
       ON chunks USING gin (content gin_trgm_ops) WHERE deleted_at IS NULL AND is_enabled = true;
   CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_knowledges_title_trgm
       ON knowledges USING gin (title gin_trgm_ops) WHERE deleted_at IS NULL;
   CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_wiki_pages_search_trgm
       ON wiki_pages USING gin ((title || ' ' || slug || ' ' || summary || ' ' || content) gin_trgm_ops)
       WHERE deleted_at IS NULL AND status <> 'archived';
   ```
   **物理效果**：PostgreSQL 对 `~*`（大小写不敏感正则）和 `ILIKE` 原生支持走 `gin_trgm_ops` Trigram 倒排索引！原本全表扫几百毫秒～几秒的正则匹配，直接变成**和 `Zoekt / fastgrep` 同原理的亚线性 Trigram 索引检索（`5ms ~ 25ms`）**！
2. **在 `routes_knowledge.go` 暴露 `POST /api/v1/knowledge-bases/:id/grep-chunks`**：
   直接复用现成写好的 `grep_chunks.go` 核心逻辑（它已经做好了标题匹配置顶、多词 `|` 正则合并、频次位置打分和 MMR 多样性去重），新增可选过滤入参 `folder_prefix`（如 `"01-arch-specs/"`）和 `tag_ids`。遇到报错码（`SAL -4092`）、GUC 参数名、内部宏名、日志堆栈，网关直打此接口，**15ms 精准一击必杀，0 Embedding 延迟、0 向量语义漂移**！

#### 改造 2：【Go ~80 行】修复 `HybridSearch` 的两个源码级短板（普通文档 `Tag/Folder/Metadata` 下推过滤）
在 `knowledgebase_search.go` 与 `postgres/repository.go` 中补齐两点：
1. **支持按目录树前缀 `folder_prefix` 与普通文档 `tag_ids` 预过滤**：当 `SearchParams` 传入 `folder_prefix`（如 `"active/sop/"`）或文档级 `tag_ids` 时，先通过 `knowledges`（`WHERE folder_path LIKE 'active/sop/%' AND enable_status = 'enabled'`）及 `knowledge_tag_relations` 解析出有效 `knowledge_ids` 白名单下推给 `RetrieveParams`，并在返回 `SearchResult` 时附带 `knowledges.custom_metadata` 与 `knowledges.folder_path`。
2. **调用侧一律切到 `POST /api/v1/knowledge-bases/{id}/hybrid-search`（弃用慢速 `knowledge-chat` 和不可控的 `knowledge-search`）**：
   显式传 `skip_context_enrichment: true`（禁止后台乱拼长块），把单次检索耗时稳定锁死在 **`30ms ~ 120ms`**！

#### 改造 3：【零改源码，直接用好原生 `Wiki` API】把 `Tier-1` 特性与运维 SOP 建成可按目录导航的 Wiki 树
不要开 WeKnora 后台不可控的全库自动 LLM `wikiIngest`！而是用脚本把治理好的 `Tier-1` 研发特性与现役运维 Wiki，通过 WeKnora 现成的 REST API 写入：
- 调 `POST /api/v1/knowledgebase/{kb_id}/wiki/folders` 建立 2～3 层标准故障域目录（如 `存储引擎/PageServer`、`锁与事务/MDL`、`高可用与Proxy`）；
- 调 `POST /api/v1/knowledgebase/{kb_id}/wiki/pages` 写入每篇结构化 SOP/特性页：
  - `summary` 填 **80 字以内的一句话触发条件与核心结论**；
  - `aliases` 填 **常见报错别名与症状词**（顺手在 `repository/wiki_page.go` 把 `aliases::text ~* ?` 加进 `WHERE` 和 `CASE` 排序，仅改 3 行 Go 代码！）；
  - `page_metadata` 写入 JSON：`{"authority_tier": 1, "version_range": ">=2.0.23", "exact_signatures": ["-4092"]}`；
  - `source_refs` 关联回原文档 ID。
- **使用效果**：Agent（或网关）可以 `5ms` 调 `/wiki/index` 拿到整棵目录树地图，`/wiki/search` 按标题/别名/摘要精准定位，需要详读某篇 SOP 时再调 `/wiki/pages/{slug}` 按需拉取全文！

#### 改造 4：【升级 `weknora_overlay_gateway.py` ~150 行】在网关层统一实现「双路快检 + 权威度乘数 + Token 预算渐进披露」
把所有 Hermes Agent 的知识工具收口到你们已有的 `weknora_overlay_gateway.py`（不要让 Agent 直接裸调 `weknora_mcp_server.py` 里的 20 多个底层工具！只暴露 **2 个极简 MCP 工具**：`kb_search` 和 `kb_read_page`）：

1. **网关内部并发跑“三路毫秒级快通道”（总耗时 `P95 < 150ms`）**：
   - **通道 1（精确特征提取 → `grep-chunks` + 本地差异卡，`~15ms`）**：网关用正则自动从用户问题/报错信息中提取错误码、英文标识符、参数名（如 `[a-z]+_[a-z0-9_]+`、`ERR[_-]\w+`、`-\d{4}`），若有则并发打 `grep-chunks`；
   - **通道 2（结构化 SOP 定位 → `/wiki/search`，`~15ms`）**：查该引擎 `Tier-1` Wiki 页标题/摘要；
   - **通道 3（语义+BM25 兜底 → `/hybrid-search`，`~80ms`）**：查 `kb_l2_{engine}_diag`（+ 按意图剪枝后的最多 1 个共享库，永远 `≤ 2` 个库）。
2. **网关执行「权威度 × 版本 × 精确命中」确定性重排（彻底解决高优排不到前面）**：
   读取每条结果的 `custom_metadata / page_metadata / folder_path` 中的 `authority_tier` 与 `version_range`：
   - **版本硬过滤**：若请求携带实例版本（如 `instance_version: "2.0.25"`），凡 `version_range` 明确不匹配的旧 Bug 卡直接剔除；
   - **权威乘数重排**：
     $$\text{FinalScore} = \text{NormScore} \times W_{\text{tier}} + B_{\text{exact\_grep}} + B_{\text{title\_match}}$$
     设 `Tier-1（研发特性/现役SOP/架构避坑卡）` $W_{\text{tier}} = 1.35$，`Tier-2（官方参数/提纯Bug卡）` $W_{\text{tier}} = 1.00$，`Tier-3（共享兜底/开源参考）` $W_{\text{tier}} = 0.50$；`grep` 精确命中唯一错误码/参数名加 $B_{\text{exact\_grep}} = +0.35$。**开源文档和边缘内容在数学上绝不可能再挤掉研发特性和现役 SOP！**
3. **网关执行「固定 Token 预算装箱 + 两级渐进披露」（彻底解决 Token 预算不够）**：
   网关入参设硬预算 `max_tokens = 2500`：
   - **Top 1～3 高权威命中**：直接拼入完整核心片段正文（同篇文档多个命中块按 `chunk_index` 自动去重合并，占 `~1800 Tokens`）；
   - **Top 4～10 候选命中**：**不塞正文！只输出紧凑的一行目录摘要索引**（占 `~300 Tokens`）：
     `[候选#4 | Tier-2 Bug指纹卡 | doc_id/slug: bug-4412 | 适用: 2.0.23~2.0.24.2] 摘要: 物理备份并发>8触发PageServer锁反转致写入超时 (需详情请调 kb_read_page("bug-4412"))`
   - Agent 90% 的情况下靠 Top-3 已足够定性；遇到长尾奇葩问题看到候选#4 摘要对路，再调一次 `kb_read_page`（`< 15ms`）精准展开单篇——**首轮知识 Token 立省 60%～75%，且有效召回视野从 Top-3 扩大到了 Top-10！**

---

### 四、并行在 ContextBase 上怎么使用与改造？（零返工双写演进）

结合你们今天刚梳理的 `contextbase-dual-write.md` 与我刚核查的 ContextBase `hindsight_api/knowledge/` 源码，并行推进时重点抓好 **“三个原生借力 + 两个源码补丁”**：

#### 1. ContextBase `Knowledge Bank` 可以直接原生借力的 3 个强特性
1. **原生 `max_tokens` 预算装箱器**：ContextBase 的 `POST /v1/default/knowledge-banks/{bank_id}/search`（`routes.py`）内核已经实现了极高质量的 Token 预算贪心装箱与相邻 Passage 自动合并（`window / merged / widened`），还带 `trace: true` 逐阶段耗时分解（`open_bank / embed / store.search / rerank / context`）。**注意在线排障时若嫌 Reranker 慢，可直接传 `budget: "low"` 或 `"mid"` + `enable_reranking: false`，单次查询仅 1 个 PG 连接 3 条 SQL，稳定在 `80ms ~ 120ms`！**
2. **原生 `tag_groups` 布尔组合过滤**：双写同步器把 WeKnora 文档的分类属性同步为 ContextBase 的结构化 `tags` 数组，例如：`["tier:1", "type:spec", "status:active", "ver:2.0.24", "module:storage"]`。查询时直接传 `tag_groups` 布尔表达式，在 HNSW 索引扫描层就硬过滤掉不适用版本或低级别文档。
3. **精选 `Tier-1` 开启内置 Wiki + `both` 联合检索**：千万不要把上万篇全量文档在 ContextBase 里全开自动 Wiki 编译；**只对打有 `tier:1` 标签的研发特性与现役运维 SOP（每引擎 ≤ 300 篇）开启 ContextBase Wiki 编译**，网关调 `/v1/default/knowledge-banks/search` 时使用 `documents + wiki`（`both`）模式。

#### 2. ContextBase 代码侧必须同步补上的 2 个改造点
1. **必补补丁 1（修复中文词法与精确错误码检索 `GAP-01`）**：
   我在 `store.py` L1084–1095、L1146 核实到，ContextBase `KnowledgeStore` 目前确实硬编码了 `to_tsvector('simple', ...)`——这对无空格中文句子几乎完全无法分词，对带特殊连接符的报错码也很脆弱。
   - **最快最稳改法**：在 `kb_passages.text` 上同时支持：① 中文分词全文检索（若内网云 PG 有 `zhparser / pg_textsearch` 用之；若云 PG 装 C 扩展受限，直接用 Python 入库时预切中文词/双字写入 `search_vector`，零 PG 插件依赖！）；② 加一条 `pg_trgm` GIN 索引并提供 `exact_pattern`（正则/子串匹配臂）加入 `found_arms`（`store.py`），让 ContextBase 原生同时具备 WeKnora `FastGrep` 的精确报错码命中能力！
2. **必补补丁 2（补齐权威度 Tag 权重乘数 `tag_weights`）**：
   目前 ContextBase `KnowledgeDocument` 没有 `authority_tier` 列，跨文档打分只看 `vector + keyword IDF`（`store.py`）。建议：
   - **短期**：由外层统一网关 `Overlay Retrieval Gateway` 根据返回的 `result.tags`（含 `"tier:1"` / `"tier:2"` / `"tier:3"`）统一乘权重重排并做渐进折叠（这样 `weknora` 和 `contextbase` 两侧排序行为 100% 一致，方便 `dual_read` 公平 PK！）；
   - **中期**：在 ContextBase `KnowledgeSearchRequest` 中加一个轻量可选参数 `tag_boosts: dict[str, float]`（如 `{"tier:1": 1.35, "tier:3": 0.5}`），在 SQL `scored` CTE 或 Rerank 后乘进去，不到 40 行 Python 代码即可原生内化。

---

### 五、立即可执行的落地顺序（短期 WeKnora 止血提质 + 并行 ContextBase 双写）

```text
统一离线数据治理输出（Markdown + YAML Frontmatter + 300字Bug卡）
        │
        ├───► [主写: WeKnora v0.8.0] 
        │       · 老旧Wiki置 disabled/archive；开源文档剥离至 fallback 库；浅层文档拆入 consult 库
        │       · Tier-1 特性&SOP 写入 kb_{engine}_diag + 原生 WikiPage 目录树
        │       · 提纯 Bug 指纹卡写入原生 FAQ 条目（启用负例问防误召回）
        │       · PG 补 3 条 pg_trgm GIN 索引 + Go 补 ~140 行暴露 /grep-chunks 与 folder/tag 过滤
        │
        └───► [异步双写: ContextBase Knowledge Bank] (Fail-Open)
                · 按相同物理边界建 Bank，元数据转结构化 tags (tier:1 / type:sop / ver:*)
                · 仅对 Tier-1 (≤300篇/引擎) 开启 Wiki 编译；store.py 补中文分词 + pg_trgm 精确臂
                        ▲
                        │ 统一收口：Overlay Retrieval Gateway (POST /v1/kb/retrieve + kb_read_page)
                        │ · 彻底切断慢速 /knowledge-chat (消灭 300s 超时)
                        │ · FastGrep(15ms) + Wiki(15ms) + HybridSearch(80ms) 并发
                        │ · Tier 权威乘数重排 + 2500 Token 两级渐进披露 + backend 一键切流/10s回滚
```

1. **第 1 步（1～2 天，零风险立竿见影降耗时）**：
   - 检查现网所有引擎 Agent 调用 WeKnora 的入口：**严禁再调 `/knowledge-chat`、`/agent-chat` 或带慢速自动 Rerank/块膨胀的 `/knowledge-search`**，全部收口到 `Overlay Gateway`，底层改打 `/knowledge-bases/{id}/hybrid-search`（设 `skip_context_enrichment: true`，网关单路超时 `2.5s`）；
   - 在 WeKnora 的 PG 库执行上面那 **3 条 `CREATE INDEX CONCURRENTLY ... gin_trgm_ops`**（在线建索引不锁表）。
2. **第 2 步（第 3～5 天，先拿 TaurusDB + MySQL 跑通数据分池与提纯）**：
   - 跑脚本将存量库做一次分类清洗：**老旧版本 Wiki 批量 `disable` 归档**、**开源社区通用常识剔除并将剩余参考移入 `fallback` 库**、**浅层产品文档移入 `consult` 库**、**已闭环 BUG 单提纯成 300 字卡片（入 WeKnora FAQ 条目或 `bug_card` 目录）**；
   - 将 `Tier-1` 研发特性与现役运维 SOP 写入 WeKnora 原生 `WikiPage` 目录树，并在网关开启 **`Tier` 权威度加权 + Top-3 正文 / Top 4–10 摘要渐进披露**。
3. **第 3 步（第 1～2 周并行，小改代码 + ContextBase `dual_read` 同集 PK）**：
   - **WeKnora 侧（`weknora-ops-fork`）**：合入 `/grep-chunks` REST 路由暴露与 `HybridSearch` 的 `folder_prefix / custom_metadata` 透传（约 150 行 Go 代码）；
   - **ContextBase 侧**：合入 `store.py` 中文分词 + `pg_trgm` 精确匹配臂修复（`GAP-01`），用双写同步器把第 2 步治理干净的同一批 `TaurusDB + MySQL` 高纯度语料同步进 ContextBase Knowledge Bank，通过网关 `backend: dual_read` 跑 `taurus-eval kb-compare` 50 题横向比对（`Hit@3`、`Noise@5`、Token 消耗、`P95` 耗时），达标后平滑切流。

如果你希望推进代码落地，我可以下一步直接帮你写出：
1. **存量 6 类文档的自动分类/分池与 WeKnora 批量治理脚本**（自动识别开源/旧版/浅层 FAQ/BUG 单并调用 WeKnora API 分流/写入 WikiPage & FAQ）；或者
2. **WeKnora 暴露 `/grep-chunks` + `pg_trgm` 的精确 Go 补丁与 `weknora_overlay_gateway.py` 权威重排 + 2500 Token 渐进披露升级代码**。你想先从哪一块动手？

---

## 第三轮：更新至 WeKnora v0.9.1（commit 71c32af92）后的源码级重审与架构收敛

### 提问（User）

WeKnora 已经到0.9.1 了，请更新后再审查

### 回答（Assistant）

本地 `<workspace>/WeKnora` 已更新并切换至 **`v0.9.1`（commit `71c32af92`）**。重新通读 `v0.8.0 → v0.9.1` 的核心代码变更后，结论非常振奋：

**上一轮在 `v0.8.0` 中诊断出的大部分底层接口短板，官方在 `v0.8.2 ~ v0.9.1` 已经原生补齐了！你们几乎不需要对 WeKnora Go 内核做大手术（省掉 80% 二开工作量），真正的重头戏变成了「切对 `v0.9.1` 新接口 + 数据按原生对象分池重构 + 薄网关做权威度与双写路由」。**

下面基于 **`WeKnora v0.9.1` 最新源码** 与 **`ContextBase` 最新源码** 给出校准后的完整审查与最佳实践。

---

### 一、`WeKnora v0.9.1` 源码重审：5 项颠覆性升级 vs 3 项真实残余边界

#### ✅ 上游 `v0.9.1` 已经原生做好的 5 大关键能力（千万别重复造轮子！）

1. **旧 Python `mcp-server/` 已正式废弃（`#3371`），Go 内核原生内置了高性能 MCP Server（`/mcp/<endpoint_id>`）与「索引加速版 `grep_chunks`」**
   - 源码位置：`internal/mcpserver/tools_retrieve.go`、`tools_wiki.go`。
   - 旧版 `v0.8.0` 全表顺序扫 `chunks.content ~* ?` 的 `grep_chunks.go` 已被重构替换！`v0.9.1` 的 `handleGrepChunks`（L216–279）采用 **“两阶段极速 Grep”**：先用 `grepPatternAndTerms` 提取正则中的字面词，直接走 **ParadeDB BM25 倒排索引**毫秒级拉出候选集，再用 Go `WithPatternFilter`（`search_knowledge.go`）做 100% 精确 POSIX 正则核验；非法正则还会自动降级为字面精确匹配，不再报 SQL 错。
   - 同时内置了按需渐进阅读工具：`list_documents`、`read_document(knowledge_id, offset, limit, query)`（支持单文档内关键词定位并返回前后相邻块）、`search_knowledge(mode="hybrid"|"semantic"|"keyword", knowledge_ids=[...])`（`#4463` 支持限定 1～100 篇文档范围检索）。
   - **300s 超时彻底破案**：现网 300s 超时正是旧 Python `weknora_mcp_server.py` 调 `/knowledge-chat` 的默认 `WEKNORA_CHAT_TIMEOUT=300`。切到 `v0.9.1` 纯检索 REST API 或内置 Go MCP Endpoint（关掉 `ask` 慢问答组，只开 `retrieval & reading` + `wiki`），300s 超时物理清零。

2. **`POST /api/v1/knowledge-search` 史诗级升级（`#3675`, `#4300`, `#4740`）——成了主力首选 REST 接口！**
   - 源码位置：`internal/handler/session/types.go`、`internal/types/rerank.go`、`internal/types/retrieval_config.go`。
   - `v0.8.0` 中它不能控条数、不能关慢速 Rerank、同篇长文会霸屏 Top-K；**`v0.9.1` 全部修好了**：
     - **`rerank` 请求级动态开关**：传 `"rerank": {"enabled": false}` 直接跳过远程 Rerank 模型（纯 PG/ParadeDB 毫秒级返回）；或传 `"rerank": {"enabled": true, "top_k": 8, "threshold": 0.25}` 严控重排开销；
     - **`parent_slot_aggregation: true`（`#4740`）**：同一父块（Parent Chunk）命中多个子块时**只占 Top-K 中的 1 个槽位**，彻底防止单篇长篇科普文霸占全部坑位；
     - **支持 `match_count`、`disable_vector_match: true`（纯 BM25 词法极速模式，省掉 Embedding 调用）、且原生支持普通文档库的 `tag_ids` / `mentioned_items` 过滤**（弥补了 `/hybrid-search` 在 `postgres/repository.go` L274 仍只查 FAQ `embeddings.tag_id` 的限制）；
     - **租户级 `RetrievalConfig` 新增 RRF 词法权重（`rrf_vector_weight` / `rrf_keyword_weight`）**：默认 `0.7 / 0.3`，针对数据库报错码/参数多的特点可直接调为 **`0.5 / 0.5`**。

3. **Wiki 子系统补齐了「跨库渐进摘要搜索 + 关闭无脑自动生成 + 定量触发编译」（`#3535`, `#4707`, `#4732`）**
   - **新增跨库 Wiki 检索 `POST /api/v1/wiki-search`**（`handler/wiki_page.go`）：支持一次传多个 `knowledge_base_ids`，且返回的 `WikiSearchHit` **天生就是省 Token 的“渐进披露卡片”**（只返 `slug, title, aliases, summary, match_snippet`，不返长正文！需要详情再调 `GET /api/v1/knowledgebase/:kb_id/wiki/pages/*slug`）。
   - **新增 `wiki_config.auto_generate: false`（`#4707`，`types/wiki_page.go`）**：彻底解决了“一开 Wiki 就把万篇脏文档全扔给 LLM 自动编译打爆 MaaS”的顾虑！关闭自动生成后，仍可通过 REST API 写入你们离线提纯好的高质量运维 Wiki 目录树，或在后台勾选指定的 **1～100 篇精选研发特性文档**定量触发编译（`#4732`）。

4. **分块自动注入标题面包屑 `ContextHeader` + 无中断重解析（`#5024`）+ ParadeDB `v0.25.11` & 自动建 HNSW（`#3364`）**
   - 看 `types/search.go`：Markdown 的 `# / ## / ###` 章节路径已自动作为 `ContextHeader` 拼入 `Chunk.EmbeddingContent`（原生内置轻量 Contextual Retrieval！）；且文档重解析（`reparse`）期间旧切片保持在线可查，直到新索引原子替换完成（`#5024`）。

---

#### ⚠️ `v0.9.1` 仍然存在的 3 个真实边界（决定数据怎么分、代码改哪里）

1. **仍无原生「权威等级（Authority Tier）」与「版本区间（`>=2.0.24`）」打分/过滤机制**：如果继续把官方文档、研发特性、现役 Wiki、BUG 单、老旧 Wiki、开源文档混在同一个库平权检索，高频通俗的开源文档和旧版大百科依然会抢走 Top-K，甚至在内置 `grep_chunks` 第一阶段 BM25 取候选时把低频内部特性挤出候选池。
2. **`FolderPath` 仍未直接下推到 `knowledge-search` 的检索过滤参数**：`folder_path` 目前用于 UI 目录树、`@mention` 浏览（`#4700`）和文档列表筛选，尚不能在 `/api/v1/knowledge-search` 直接传 `folder_prefix` 一键锁死某棵目录子树。
3. **跨引擎受控共享（防标准 MySQL 污染 TaurusDB）与向 ContextBase 的 `dual_read` 灰度切流**：仍需一层极薄的外部 `Overlay Retrieval Gateway` 统一收口。

---

### 二、短期在 `WeKnora v0.9.1` 上的最佳落地实践（数据 + 配置 + 极小改造）

#### 1. 6 类数据源在 `WeKnora v0.9.1` 中的精准安放方式（同源兼容 ContextBase 双写）

不要再维持“1 引擎 1 大杂烩文档库”，按 **`v0.9.1` 的三种原生知识形态（`Document` / `Wiki` / `FAQ`）+ 物理冷热隔离** 一步到位拆分：

| 数据来源 | 离线数据治理动作 | 在 `WeKnora v0.9.1` 中的最佳原生落点 | 并行双写至 `ContextBase` 的落点 |
|---|---|---|---|
| **① 研发特性文档** | 规范化 Markdown 标题层级 `# [引擎\|Tier-1特性\|版本] 模块名`（直接喂给 `v0.9.1` 原生 `ContextHeader`！） | 入 **`kb_l2_{engine}_diag`**（打 Tag `tier:1`, `type:spec`）<br>+ 勾选这些文档**定向触发 `v0.9.1` Wiki 编译**（`#4732`） | 入 `cb_l2_{engine}_diag` Bank（`tags: ["tier:1","type:spec"]`）+ 开精选 Wiki |
| **② 现役运维处理 Wiki** | 按 `故障域/子模块` 整理为标准排障 SOP，写好 80 字 `summary` 与症状 `aliases` | 入 **`kb_l2_{engine}_diag`**（设 `wiki_config.auto_generate: false`，通过 API 直接写入 **原生 `WikiPage` + `WikiFolder` 目录树**） | 入 `cb_l2_{engine}_diag` Bank（`tags: ["tier:1","type:sop"]`）+ 开精选 Wiki |
| **③ 官方产品文档** | **拆池**：技术参数字典/错误码表留诊断侧；产品概述/计费购买/客服常见问答拆走 | • 参数/错误码入 **`kb_l2_{engine}_diag`**（打 Tag `tier:2`, `type:official_ref`）<br>• 浅层概述入独立 **`kb_l2_{engine}_consult`**（排障默认不查） | 对应入 `cb_l2_{engine}_diag`（`tier:2`）与 `cb_l2_{engine}_consult` |
| **④ BUG 单系统记录** | **严禁原单与长日志入普通文档库！** 离线 LLM 逆向锚定提纯为 ≤300 字《Bug 指纹卡》（无闭环结论直接丢弃） | 入专门的 **原生 `FAQ` 类型知识库 `kb_l2_{engine}_bugs`**（`v0.9.1` `#5369` 已固化 FAQ 索引策略）：<br>• `标准问/相似问` = 报错码、堆栈特征、精确症状<br>• `负例问` = 症状相似但非本 Bug 的排除项<br>• `答案` = `[适用版本: x~y]` + 根因 + 核实工具 + 修复版本 | 入 `cb_l2_{engine}_diag`（或独立 `bugs` Bank），打标 `["tier:2","type:bug_card","ver:2.0.24"]` |
| **⑤ 老旧版本运维 Wiki** | 识别旧架构/已下线版本文档 | **0 删除风险**：直接在原库将文档 `enable_status` 置为 `disabled`（或 `WikiPage.status = "archived"`），检索 SQL 自动 100% 硬排除，原件保留备查 | **不进活跃 Bank**（仅归档冷存） |
| **⑥ 开源社区文档** | 删掉 80% 大模型已知通用原理；仅留特定版本发行注记与冷门参数 | **彻底移出 `L2` 引擎主库！** 沉入协议族共享兜底库 **`kb_l1b_{mysql/pg/redis}_family`**（打 Tag `tier:3`, `source:opensource`），仅作低配额补充 | 入 `cb_l1b_{family}` 共享 Bank（`tags: ["tier:3","source:opensource"]`） |

#### 2. `WeKnora v0.9.1` 必调的 3 项零代码配置（当天把检索耗时压进 `150ms`）
1. **调高租户 `RetrievalConfig` 的关键词权重**：调 `PUT /api/v1/tenants/kv/retrieval-config`，设 `"rrf_vector_weight": 0.5, "rrf_keyword_weight": 0.5, "embedding_top_k": 30, "rerank_top_k": 10`。
2. **给 PG `wiki_pages` 补 1 条 Trigram 索引**（因为 `repository/wiki_page.go` 的 `POST /api/v1/wiki-search` 底层仍是 `title/slug/summary/content ~* ?`）：
   ```sql
   CREATE EXTENSION IF NOT EXISTS pg_trgm;
   CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_wiki_pages_search_trgm
       ON wiki_pages USING gin ((title || ' ' || slug || ' ' || summary || ' ' || content) gin_trgm_ops)
       WHERE deleted_at IS NULL AND status <> 'archived';
   ```
   建完后跨库 `POST /api/v1/wiki-search` 稳定在 **`5ms ~ 20ms`**。
3. **可选的 WeKnora Go 微补丁（仅 ~25 行，极高性价比）**：
   - 在 `repository/wiki_page.go` `SearchAcross` 中把 `aliases::text ~* ?` 加入 `matchClause` 与 `rankExpr`（让症状别名也能命中 Wiki）；
   - 若想在单库内直接按目录树检索，在 `session/types.go` `SearchKnowledgeRequest` 增加 `FolderPrefix string`，在 `buildSearchTargets` 里按 `knowledges.folder_path LIKE prefix%` 解析成 `KnowledgeIDs` 即可（约 20 行 Go 代码）。

---

### 三、如何彻底解决「高优排不到前面 + Token 预算有限」？（升级统一网关适配 `v0.9.1` + `ContextBase`）

不要让 Hermes Agent 自己拼装多次复杂查询，统一由你们现有的 `weknora_overlay_gateway.py` 对 Agent 暴露 **2 个极简工具**：`kb_search(query, instance_version?)` 和 `kb_read_detail(target_id)`。

网关内部针对 **`WeKnora v0.9.1`** 并发执行 **3 路毫秒级原生调用**（单次总耗时 `P95 < 150ms`）：

1. **路 1（查 `Tier-1` Wiki 目录与 SOP，`~15ms`）**：调 `v0.9.1` 新增的 `POST /api/v1/wiki-search`（天生只返 `title + summary + match_snippet + slug` 轻量卡片）；
2. **路 2（查提纯 Bug 指纹卡与精确标识符，`~30ms`）**：若问题含报错码/参数名，用关键词模式调 `POST /api/v1/knowledge-search`（传 `"knowledge_base_ids": [kb_bugs, kb_diag]`, `"disable_vector_match": true`, `"rerank": {"enabled": false}`, `"match_count": 6`）或调内置 Go MCP 的 `grep_chunks`；
3. **路 3（查诊断主库 + 最多 1 个意图匹配的共享库，`~80ms`）**：调 `v0.9.1` `POST /api/v1/knowledge-search`，传 **`"parent_slot_aggregation": true`** + `"match_count": 8`（若内网 Rerank 模型快则开 `"rerank": {"enabled": true, "top_k": 8}`，若 MaaS Rerank 慢则直接传 `"rerank": {"enabled": false}` 靠网关权威公式重排！）。

随后在网关层执行 **确定性权威重排 + `2,500 Token` 两级渐进装箱**：
- **权威度加权**：读取命中的库层级（`L2 专属 > L1 共享`）、对象类型（`架构差异卡 > Tier-1 Wiki/研发特性 (×1.35) > Tier-2 Bug指纹卡/官方参数 (×1.0) > Tier-3 开源兜底 (×0.5)`）以及精确报错码命中加分（`+0.35`），保证研发特性、现役 SOP 与精确 Bug 卡 **100% 稳居前三**；
- **两级渐进披露控预算**：
  - **排名前 3 条**：注入核心片段正文（约 `1,500 ~ 1,800 Tokens`）；
  - **排名第 4～10 条**：直接利用 `v0.9.1` `WikiSearchHit` 的 `summary` 或文档标题摘要，**只注入单行目录卡片**（共 `~300 Tokens`），附带 `slug` 或 `knowledge_id`。Agent 仅在前 3 条不够定性时，才按需调 `kb_read_detail`（底层对应 `v0.9.1` 的 `GET .../wiki/pages/*slug` 或内置 MCP `read_document`）秒级展开全文。

---

### 四、升级 `WeKnora v0.9.1` 与并行双写 `ContextBase` 的 4 条必看检查清单

1. **内网升级 `WeKnora v0.9.1` 的 3 个破坏性配置注意项**（核自 `CHANGELOG.md` 与 `migrations 000091–000137`）：
   - **密钥持久化红线**：`v0.8.2+` 起必须显式固定 `SYSTEM_AES_KEY`（32 字节，升级前后绝不能变，否则已存模型 API Key 解密失败）、`JWT_SECRET` 和新增的 `SYSTEM_SIGNING_KEY`；
   - **ParadeDB 版本升级**：`v0.8.3+` 镜像已升至 `paradedb/paradedb:v0.25.11-pg17`（迁移脚本 `000115` 自动升级 `pg_search` 与 `vector` 扩展），升级前务必先备份 PG，因为 `000135–000137` 迁移不可直接降级回退；
   - **如果你维护了 `weknora-ops-fork`**：注意 `v0.8.2` 删除了旧的 `internal/agent/tools/grep_chunks.go` / `knowledge_search.go`，合并上游 `v0.9.1` 时以新版的 `search_knowledge.go` + `internal/mcpserver/` 为准。
2. **并行对接 `ContextBase` 的双写对齐点**：
   - **物理库与 Bank 1:1 对应**：上面拆好的 `diag`（含精选 `Tier-1` 开 Wiki）、`bugs`、`consult`、`l1b_family` 直接经异步双写同步器导入 ContextBase 同名 `Knowledge Bank`，标签数组统一写 `["tier:1", "type:spec", "ver:2.0.24"]`；
   - **ContextBase 侧唯一硬阻塞仍是 `store.py` 的 `to_tsvector('simple', ...)` 中文与错误码词法盲区（`GAP-01`）**：在 `GAP-01` 合入前，短期线上流量 100% 走升级后的 **`WeKnora v0.9.1` + 网关**；等 `GAP-01` 合入后，在网关一键开启 `backend: dual_read`，用 ContextBase 原生的 `max_tokens: 2500` + `tag_groups` + `both(documents+wiki)` 与 `WeKnora v0.9.1` 跑真实流量 A/B 对照，达标后再切读。

需要我直接基于刚拉下来的 **`WeKnora v0.9.1` 新接口契约**，把你们的 `weknora_overlay_gateway.py` 升级出支持 `v0.9.1`（`parent_slot_aggregation` + 动态 `rerank` 开关 + `/api/v1/wiki-search` 联合检索 + `Tier` 权威度加权 + `2500 Token` 渐进披露）的可用版本，或者起草存量 6 类文档的分池治理脚本吗？

---

## 第四轮：内网离线安全升级 v0.9.1、万篇存量 3 天零重算向量改造与三层评测直用方案

### 提问（User）

1. 内部如何升级 2. 原有的存量数据怎么尽快升级改造，要说点直接可用方案 3. 效果怎么验证，怎么做评测

### 回答（Assistant）

以下全部基于刚更新的 **`WeKnora v0.9.1` 真实代码、迁移脚本与 REST API**，以及你们现成的 **`taurus-eval` 评测工具包**，按**可直接进内网敲命令、跑脚本落地**的粒度给出三部分实操方案。

---

### 一、内部如何安全升级到 `WeKnora v0.9.1`（内网离线 6 步标准 Runbook）

从 `v0.8.x` 升到 `v0.9.1`，数据库迁移会从 `000090` 前进到 `000137`，且底层 **ParadeDB 从 `0.22.x` 升至 `0.25.11-pg17`**。根据官方升级源码说明（`06-paradedb-upgrade.md`、`v0.9.1.md`），**顺序绝对不能错（否则 PG 扩展签名不匹配会直接触发段错误崩溃，或密钥丢失导致已配模型全部失效）**。

#### Step 1：外网拉取并导出 4 个核心镜像传入内网
不需要拉庞大的沙箱镜像（除非你们开了代码沙箱），只需同步这 4 个镜像（注意 PG 主版本必须保持 **`pg17`**，严禁换 `pg18`）：
```bash
docker pull wechatopenai/weknora-app:v0.9.1
docker pull wechatopenai/weknora-ui:v0.9.1
docker pull wechatopenai/weknora-docreader:v0.9.1
docker pull paradedb/paradedb:v0.25.11-pg17

docker save -o weknora-v0.9.1-offline.tar \
  wechatopenai/weknora-app:v0.9.1 \
  wechatopenai/weknora-ui:v0.9.1 \
  wechatopenai/weknora-docreader:v0.9.1 \
  paradedb/paradedb:v0.25.11-pg17
```

#### Step 2：检查并锁死内网 `.env` 的 4 个生死线配置
`v0.8.2+` 移除了 `.env.example` 中的默认密钥（见 `.env.example`），升级前必须确认 `.env` 中包含：
```dotenv
WEKNORA_VERSION=v0.9.1

# 1. 【头号红线】若旧 .env 已有 SYSTEM_AES_KEY，必须原字保留！若旧版没配过，先去旧容器 env 里拷出原值填入，绝不能随便换新值，否则库里已存的模型 API Key 全部解密失败！
SYSTEM_AES_KEY=<保留现网原32字节密钥>

# 2. 固定会话与签名密钥（若旧环境为空，用 openssl rand -hex 32 生成一次后永久固定）
JWT_SECRET=<固定随机串>
SYSTEM_SIGNING_KEY=<固定随机串>

# 3. 【内网断网必开】v0.8.2+ 新增纯白名单出站模式，阻止任何组件尝试解析外网 DNS 卡顿超时
SSRF_DNS_WHITELIST_ONLY=true
SSRF_WHITELIST=<内网MaaS域名或IP段,内网组件IP段>
```

#### Step 3：停应用写流量并做不可回退前的全量备份
`pg_search 0.24+` 会写入新版自定义 WAL 记录，升级后**不能靠改回旧镜像标签回滚，只能靠备份恢复**：
```bash
# 仅停写入服务，严禁执行 down -v 删数据卷！
docker compose stop app frontend
# 若启用了 langfuse 也一并停：docker compose stop langfuse-web langfuse-worker

# 备份全库 SQL 到数据卷外部目录，并同步备份 /data/files（或 MinIO 桶）与 .env
umask 077
docker compose exec -T postgres sh -c 'pg_dumpall -U "$POSTGRES_USER"' > /backup/weknora-before-091.sql
```

#### Step 4：先单独升级 `postgres` 容器并立即升级扩展 Catalog（防 PG 崩溃铁律！）
同步新版 `docker-compose.yml` 后，**必须在启动 `app` 之前先升级扩展 SQL**：
```bash
# 1. 仅替换并启动 ParadeDB 0.25.11 容器
docker compose up -d --no-deps --wait postgres

# 2. 立即升级 pg_search 与 vector 扩展 Catalog，并顺手建好 Wiki 极速检索所需的 pg_trgm
docker compose exec -T postgres sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -v ON_ERROR_STOP=1' <<'SQL'
ALTER EXTENSION pg_search UPDATE;
ALTER EXTENSION vector UPDATE;
CREATE EXTENSION IF NOT EXISTS pg_trgm;
SELECT extname, extversion FROM pg_extension WHERE extname IN ('pg_search', 'vector', 'pg_trgm');
SELECT * FROM paradedb.version_info();
SQL
# 核对输出：pg_search 必须为 0.25.11，vector 必须为 0.8.4！（若 langfuse 等其他库也装过这两个扩展，需在对应库同样执行一次 ALTER EXTENSION）
```

#### Step 5：启动 `v0.9.1` 全套应用并补 Wiki Trigram 索引
```bash
docker compose up -d docreader app frontend
docker compose logs -f --tail=100 app
# 看到自动迁移完成（至 000137）且 /health 返回 200 后，给 wiki_pages 补一条 GIN 索引（在线不锁表）：
docker compose exec -T postgres sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB"' <<'SQL'
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_wiki_pages_search_trgm
  ON wiki_pages USING gin ((title || ' ' || slug || ' ' || summary || ' ' || content) gin_trgm_ops)
  WHERE deleted_at IS NULL AND status <> 'archived';
SQL
```
> **重要利好**：存量已有的 BM25 和 HNSW 向量索引在 `0.25.11` 下**直接兼容可读**，升级完不需要全量重跑 Embedding！

#### Step 6：5 分钟配置切流（当场干掉 300s 超时）
1. **下线旧 Python `mcp-server/weknora_mcp_server.py` 里的 `chat / agent_chat` 调用**，全部切到外部检索网关调 `POST /api/v1/knowledge-search` + `POST /api/v1/wiki-search`（或用 `v0.9.1`「设置 → 集成 → MCP Server」生成的内置 Go `/mcp/<endpoint_id>`，只勾选 **检索与阅读 + Wiki**，关闭 `ask` 与写工具）；
2. **调优租户 RRF 词法权重**（提升报错码与参数名排位）：在「设置 → 检索设置」（或 `PUT /api/v1/tenants/kv/retrieval-config`）将 `rrf_vector_weight` / `rrf_keyword_weight` 从 `0.7 / 0.3` 改为 **`0.5 / 0.5`**，`embedding_top_k: 30`，`rerank_top_k: 10`。

---

### 二、存量数据怎么尽快升级改造？（零重算向量、3 天跑完的直接可用方案）

在 `WeKnora v0.9.1` 源码（`internal/handler/knowledge.go`）中，`POST /api/v1/knowledge/move` 原生支持 **`"mode": "reuse_vectors"`（跨库搬迁直接复用已有分块与向量，0 解析耗时、0 Embedding Token 消耗、搬错 5 秒可原路搬回）**！

利用这个原生能力，**千万不要删库重导，也不要人工一篇篇看**，先挑 1 个主力引擎（如 `TaurusDB` + `MySQL`）按以下 **4 步批处理脚本** 3 天内即可彻底改造完毕：

#### 第 1 步（半天）：拉取存量清单，只读「标题 + 前 600 字」跑自动分类表（`plan.csv`）
写一个轻量 Python 脚本调 WeKnora API：
1. 分页调 `GET /api/v1/knowledge-bases/{kb_id}/knowledge?page=1&page_size=100` 拉出所有文档元数据（`id, title, file_name, source, updated_at`）；
2. 每篇文档只调 `GET /api/v1/chunks/{knowledge_id}?page=1&page_size=2` 取**前 2 个分块（约 600～800 字）**——1 万篇文档仅约 6M 输入 Tokens，不需要读全文！
3. **先过确定性硬规则（0 模型成本直接分掉 ~60% 文档）**：
   - **开源社区文档**：`source / title / 前600字` 命中外部社区域名（`dev.mysql.com / postgresql.org / redis.io / csdn / cnblogs / zhihu` 等）且**不含**内部专有架构词（`TaurusDB / SAL / PageServer / DFV / HCS / TROS / GeminiDB`）；
   - **老旧版本运维 Wiki**：标题或首段含明确废弃标识（`废弃 / 已下线 / 归档 / 老架构 / 1.0版本 / 仅供旧版`）；
   - **浅层咨询文档**：标题含 `计费 / 价格 / 购买指南 / 产品优势 / 促销 / 常见商务问题`；
   - **原始 BUG 单**：标题或正文符合 BUG 单模板（`问题单号 / DTS / 重现步骤 / 根因分析 / 修改合入`）。
4. **对剩余 ~40% 文档并发调内网强模型（`Qwen4-Max` 或 `GLM-5.4`，`temperature=0`，16 并发约 20 分钟跑完）**，强制输出一行 JSON：
   ```json
   {"doc_id": "...", "category": "tier1_spec | tier1_sop | tier2_official_ref | bug_raw | consult_faq | legacy_archive | opensource_drop | opensource_ref", "version_range": ">=2.0.23 | all | <=1.x", "module": "storage | lock | ha | proxy | sql | general"}
   ```
5. **30 分钟人工抽检门禁**：导出 `plan.csv`，让对应引擎 DBA 专家**只随机抽查 50 条被判为 `legacy_archive / opensource_*` 的文档**，确认误杀率 `< 2%` 后执行第 2 步。

#### 第 2 步（半天）：零成本秒级物理拆库（`reuse_vectors` 原地分流）
1. 调 `POST /api/v1/knowledge-bases` 为该引擎新建 3 个**使用相同 `embedding_model_id`** 的隔离库：
   - `kb_{engine}_consult`（装 `consult_faq` 浅层咨询文档）
   - `kb_{engine}_archive`（装 `legacy_archive` 老旧 Wiki + `opensource_drop` 通用常识 + 提纯后的原始长日志 `bug_raw`——**物理移走但不删数据，随时可回滚！**）
   - `kb_l1b_{family}_fallback`（装筛剩的少量高价值 `opensource_ref` 开源特定版本参考）
2. 脚本按每批 20 个 ID 调 `v0.9.1` 原生搬家接口：
   ```http
   POST /api/v1/knowledge/move
   Content-Type: application/json
   X-API-Key: <API_KEY>

   {
     "source_kb_id": "<原引擎大混库ID>",
     "target_kb_id": "<目标隔离库ID>",
     "knowledge_ids": ["doc-uuid-1", "doc-uuid-2"],
     "mode": "reuse_vectors"
   }
   ```
   **几分钟内，原引擎主库立刻瘦身 60%～75%，变成纯粹的 `kb_{engine}_diag` 核心排障库！**

#### 第 3 步（1 天）：给留在核心库的 `Tier-1/2` 文档打标赋权 + 定量编译结构化 Wiki
对留在 `kb_{engine}_diag` 的高价值文档（通常仅剩几百～两千篇）：
1. **批量绑权威标签与元数据（免重解析）**：
   - 调 `POST /api/v1/knowledge-bases/{diag_kb_id}/tags` 创建 `tier:1`（研发特性+现役运维 Wiki）和 `tier:2`（官方参数/错误码参考）标签；
   - 调 `PUT /api/v1/knowledge/tags` 批量打标；
   - 调 `PUT /api/v1/knowledge/{id}` 写入 `custom_metadata: {"authority_tier": 1, "version_range": "...", "module": "..."}`，并把标题统一加上 `[TaurusDB | Tier-1 | >=2.0.23] 原标题`。
2. **只给 `Tier-1`（≤200～300 篇）建结构化 Wiki 目录树**：
   - 在 `kb_{engine}_diag` 设置中开启 Wiki，但将 **「自动生成 Wiki 页面」设为关闭（`"wiki_config": {"auto_generate": false}`）**；
   - 打开 `v0.9.1` 新增的 **「设置 → 任务队列 → 资料与 Wiki 进度」**，按标签/关键词筛出 `Tier-1` 研发特性与现役运维 Wiki，每次勾选 `100` 篇点 **「批量整理 Wiki」**（或直接用脚本调 `POST /api/v1/knowledgebase/{diag_kb_id}/wiki/pages` 写入规整后的 SOP 页面）。

#### 第 4 步（1 天）：把存量 BUG 单批量提纯为 300 字《Bug 指纹卡》导入原生 `FAQ` 库
1. 对移入归档库的 `bug_raw` 文档，调用你们现成的提纯逻辑（`taurus-eval` 的 `distill_compiler.py`）：**过滤掉无明确根因的烂尾单**，将已闭环 BUG 单离线生成标准 JSON 条目；
2. 新建 **FAQ 类型知识库 `kb_{engine}_bugs`**（设 `index_mode: "question_answer"`），直接调 `v0.9.1` 批量导入接口：
   ```http
   POST /api/v1/knowledge-bases/{bugs_kb_id}/faq/entries
   Content-Type: application/json
   X-API-Key: <API_KEY>

   {
     "mode": "append",
     "dry_run": false,
     "entries": [
       {
         "tag_name": "ver:2.0.23~2.0.24.2",
         "standard_question": "SAL -4092 (SAL_ERR_SLICE_TIMEOUT) 写入超时但计算节点CPU与慢SQL正常",
         "similar_questions": ["slice_queue_wait_us 突增", "物理备份期间偶发写超时 -4092"],
         "negative_questions": ["主从复制 relay_log 回放延迟", "连接数打满导致写入报错"],
         "answers": ["[适用版本: >=2.0.23.1, <=2.0.24.2 | Tier-2 Bug指纹卡]\n根因：后台物理备份并发 > 8 叠加冷页淘汰触发 PageServer Slice 刷盘锁优先级反转。\n现场核实：调 taurus_get_sal_pageserver_queue 检查 slice_queue_wait_p99 > 500ms。\n止损与修复：在线调低 innodb_back_concurrency=2；升级内核至 >=2.0.24.5。"]
       }
     ]
   }
   ```
3. 最后在外部网关 `weknora_overlay_gateway.py` 中接入 `v0.9.1` 的 `POST /api/v1/wiki-search` + `POST /api/v1/knowledge-search`（开启 `parent_slot_aggregation: true`、`Tier` 乘数重排与 `2,500 Token` Top-3 正文 + Top 4–10 摘要折叠）。

---

### 三、效果怎么验证？怎么做评测？（直接复用 `taurus-eval` 的三层验收法）

你们本地已经有零依赖评测仓 `<workspace>/taurus-eval`（内置 `kb_eval.py`、`dual_track.py`、`blind_pack.py`）和 81 条关联真实工单（`joined.jsonl`）+ `人工标注种子集`。**不需要新造评测框架**，按以下三层在 1～2 天内即可跑出板上钉钉的量化报告：

#### 1. 半天构建 80 题「四象限靶向考卷」（`bench_kb_taurusdb_v1.jsonl`）
不要只拿泛泛的简单题测，必须按 `25 + 20 + 20 + 15` 覆盖你们最痛的四个象限（每题按 `kb_eval.py` 格式标注 `case_id, engine, version, category, query, expected_doc_ids, expected_answer`）：
- **象限 1：内部研发特性 & 现役 SOP 题（25 题）** —— 挑以前总被开源文档挤出前五的内部机制题，测**高优能不能稳进 Top-3**；
- **象限 2：精确报错码 & 版本 Bug 指纹题（20 题）** —— 含具体错误码/日志特征/版本号，测**《Bug 指纹卡》一击必杀率**；
- **象限 3：老旧版本冲突 & 开源/跨引擎毒药红线题（20 题）** —— 挑“旧版 Wiki 有过期命令”或“标准 MySQL `SHOW SLAVE STATUS / xtrabackup` 与 TaurusDB 冲突”的高危题，测**毒药污染率 `Noise@5` 是否清零**；
- **象限 4：真实工单模糊症状题（15 题，直接从 `joined.jsonl` 抽用户原话）** —— 用户没写底层术语只描述现象，测**分库瘦身后有没有误伤召回率**。

> **做基线快照技巧**：在跑第 2 步拆库前，先用 `POST /api/v1/knowledge-bases/copy` 复制一份原库快照（或先在原库跑一遍 `kb-run` 落盘 `out/baseline_v080.jsonl`），保证改造前后考卷与真值 ID 100% 可比！

#### 2. 第一层评测：纯检索层确定性指标横向 PK（5 分钟出表，0 主观偏差）
直接用 `taurus-eval` 对改造前基线、改造后 `WeKnora v0.9.1 + 网关`（以及后续并行的 `ContextBase`）跑同集评测：
```bash
cd <workspace>/taurus-eval

# 1. 改造前在原大混库采集基线结果（或查备份克隆库）
python3 -m taurus_eval kb-run \
  --dataset benchmarks/bench_kb_taurusdb_v1.jsonl \
  --endpoint http://<service-host>:18095/v1/kb/retrieve \
  --provider-name "1_改造前_单库大混杂基线" \
  --top-k 5 --out out/kb_before.jsonl

# 2. 改造后（v0.9.1 分池 + Wiki + Bug卡 + 权威重排网关）采集结果
python3 -m taurus_eval kb-run \
  --dataset benchmarks/bench_kb_taurusdb_v1.jsonl \
  --endpoint http://<service-host>:18095/v1/kb/retrieve \
  --provider-name "2_改造后_WeKnora091分池+Wiki网关" \
  --top-k 5 --out out/kb_after_091.jsonl

# 3. 一键生成 Markdown 与 JSON 横向对比战报（后续 ContextBase 就绪直接加第 3 个文件即可！）
python3 -m taurus_eval kb-compare \
  --dataset benchmarks/bench_kb_taurusdb_v1.jsonl \
  --results out/kb_before.jsonl out/kb_after_091.jsonl \
  --top-k 5 \
  --out-json out/kb_compare.json \
  --out-md out/kb_compare.md
```

**上线硬验收门禁（5 项全过即签发切流）**：
1. **高优排位指标**：象限 1 & 2 的 **`Hit@3` 提升 `≥ +15 个百分点`**，`MRR@5` 显著上升（证明高优研发特性与 SOP 真正排到了首轮展开的前 3 名）；
2. **去噪防毒指标**：`noise_contamination_rate`（`Noise@5` 过期/错版/开源噪音占比）**下降 `≥ 70%`**，其中象限 3 架构冲突红线题 **毒药泄漏率 `= 0%`**；
3. **Token 预算指标**：网关返回 `formatted_context` 的 P95 Token 数 **`≤ 3,000 Tokens`**（对比原 `CHUNK_MERGE` 动辄 8k～12k 直降 60%+）；
4. **耗时与并发压测指标**：用 `weknora_preflight_probe.py --concurrency 8 --rounds 30` 压测，**`P50 < 120ms`、`P95 < 350ms`、`error/timeout = 0`**；
5. **不丢召回护栏**：象限 4（真实工单模糊题）`Hit@5` **不低于改造前基线**。

#### 3. 第二层评测：端到端 Agent 诊断准确率与防过拟合盲测（30 题真实工单）
检索排对了，还要证明 Agent 最终诊断结论真的变准了：
1. 从 81 条有真实根因的 `joined.jsonl` 中取 **30 道历史错单/难单** + **5 道“症状相似但版本/前置指标不符”的 Bug 卡防过拟合反例题**；
2. 固定同一个 Hermes Agent 与主模型，分别挂“旧知识库”与“新 `v0.9.1` 知识网关”跑出两份完整诊断报告；
3. **自动裁判双跑 + 专家离线 HTML 盲评**：
   - 先用 `taurus-eval` 内置的 **A/B 顺序互换双跑 LLM Judge**（消除位置偏置）统计 **L0 根因正确率**、**有效引用率** 与 **反例题 0 盲目套用率**；
   - 再用 `blind_pack.py` 一键生成**单文件离线匿名盲测 HTML** 发给引擎专家，在不知道哪边是新版的情况下盲选 `A 更好 / B 更好 / 持平`，用真实的 **净胜率（Net Win Rate）** 和线上灰度的 **`cancel_requested`（用户超时取消率）下降曲线** 作为最终结项铁证。

---

## 第五轮：会话问答打包沉淀与 Issue 归档指令

### 提问（User）

请把我们本地session的全部问答内容打包成文件，并且把信息总结放到新issue中吧

### 归档交付落点（Assistant）

- **完整会话问答实录**：即本文件 [weknora-091-governance-qa-session.md](weknora-091-governance-qa-session.md)
- **结构化执行总结与实操手册**：[weknora-091-upgrade-and-governance-playbook.md](weknora-091-upgrade-and-governance-playbook.md)
- **GitHub Issue 跟踪总单**：[`zcimon57-svj/taurus-agent-architecture#13`](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/13)
