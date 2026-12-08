# WeKnora v0.9.1 源码级能力审查、6类异构知识库治理与 ContextBase 并行演进实操手册

- **状态**：`DESIGN_SPEC`（`WeKnora v0.9.1` 与 `ContextBase Knowledge Bank` 源码级核查已完成；内网生产升级、存量迁移与评测执行为 `NOT_RUN`）
- **关联专题与架构文档**：
  - 顶层总纲与知识治理详设：[00-master-architecture.md](../architecture/00-master-architecture.md)（[#9](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/9)） · [06-knowledge-and-contextbase.md](../architecture/06-knowledge-and-contextbase.md)（[#6](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/6)）
  - 多引擎受控共享与双写计划：[10-multi-engine-kb-sharing.md](../architecture/10-multi-engine-kb-sharing.md) · [contextbase-dual-write.md](../plans/contextbase-dual-write.md)（[#10](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/10)）
  - **本次专题完整问答全文记录**：[weknora-091-governance-qa-session.md](weknora-091-governance-qa-session.md)
- **源码核查基线**：
  - `Tencent/WeKnora`：**`v0.9.1`（commit `71c32af92`）**
  - `RSIXDB/hindsight`（ContextBase）：`hindsight_api/knowledge/{routes,store,service}.py`
  - 独立评测底座：[`zcimon57-svj/taurus-eval`](https://github.com/zcimon57-svj/taurus-eval)（`kb_eval.py` / `distill_compiler.py` / `blind_pack.py`）

---

## 一、核心背景与第一性原理根因诊断

### 1.1 现网知识库三大痛点
按引擎建库并将 6 类异构来源文档（① 官方产品文档、② 现役运维处理 Wiki、③ 研发特性文档、④ BUG 单系统记录、⑤ 老旧版本运维 Wiki、⑥ 断网兜底开源社区文档）统一混灌入单引擎 WeKnora 库后，暴露三大系统性瓶颈：
1. **多源新旧混杂，单纯“文本清洗”无法去噪**；
2. **召回候选多但上下文 Token 预算有限，真正高优先级的研发特性与现役 SOP 排不到前面**；
3. **检索耗时长（曾出现长尾慢响应乃至 `300s` 级超时拖死诊断单）**。

### 1.2 第一性原理：三次信息坍缩（而非单纯检索算法不足）
在严格上下文 Token 预算 $B$ 与环境状态 $S$（引擎、内核版本、部署形态、问题意图）下，知识检索本质是受约束的期望效用最大化问题：

$$\max_{C \subseteq \mathcal{K},\; \text{tokens}(C) \le B} \sum_{c \in C} P(\text{Relevant} \mid c, Q) \times \mathbb{I}(\text{Valid} \mid c, S) \times \text{Authority}(c) \times \Delta\text{Info}(c \mid \theta_{\text{LLM}})$$

传统“单引擎扁平切片大锅炖（All-in-One Chunk Soup）”**仅计算第一项字面/语义相似度**，将后三项全部抹平为 `1`：
1. **认识论状态与适用性坍缩（$\mathbb{I}(\text{Valid})$ 与 $\text{Authority}$ 丢失）**：老旧版本运维 Wiki 与开源社区教程行文极通顺、关键词极密集，去噪算法不会将其判为垃圾；切碎成平权 Chunk 后丧失适用版本与权威边界，引发严重的版本混淆（`Version Conflation`）。
2. **私有信息差量倒挂（$\Delta\text{Info} \approx 0$ 吸干预算）**：基座大模型已内化 90%+ 开源数据库常识，但断网兜底灌入的开源社区文档体量最大、用词最通俗，天然霸占 Top-K，将真正具备内部私有差量（`Private Delta`）但术语冷门的研发特性与特定版本 Bug 指纹挤出截断线。
3. **调用入口错配导致延迟乘积爆炸**：十万～百万级切片的纯 `ParadeDB BM25 + pgvector HNSW` 物理检索仅需 `15ms ~ 80ms`；慢到数秒乃至 `300s` 超时的根因是外层诊断 Agent 误调了内部串入同步 LLM 改写/流式生成或无界重型 Rerank 的会话接口（“外层 Agent 套内层 LLM/Agent”）。

### 1.3 业界、官方与学界实证对照（`Grep + Wiki 目录树` vs `混合语义检索`）
- **Anthropic 官方双路线**：① **Claude Code** 放弃本地向量库改用 `CLAUDE.md + 目录树导航 + ripgrep`，根治了索引滞后与精确符号（函数/报错码）向量模糊化；② **Contextual Retrieval** 证明在切片头部注入 50～100 字适用域前缀（`Contextual BM25 + Embedding`）可将检索失败率压降 **67%**。
- **Cursor 官方基准（*Cursor Context Bench*）**：实测 **`Semantic Search + Grep` 混合架构比 `Pure Grep` 平均准确率高出 12.5%（最高 +23.5%）**——精确报错码/参数名由 `Grep/BM25` 一击必杀，而用户不含底层专有名词的自然语言症状描述必须靠语义混合索引跨越词面鸿沟。
- **Karpathy `LLM Wiki`、`PageIndex` 与学界 `VersionRAG`（EACL/arXiv 2025）、`ConRAG`、`CoALA`（TMLR 2024）**：原始脏素材（`/raw`）不得直接暴露给在线检索，应离线编译为带目录层级与版本谱系的结构化 Wiki/卡片（`/wiki`），并严格分离 **Semantic（特性/规格）**、**Procedural（运维 SOP）** 与 **Episodic（历史单点 BUG/案例）**。

---

## 二、`WeKnora v0.9.1`（`71c32af92`）源码级能力重审结论

更新核查 **`WeKnora v0.9.1`** 源码后确认，上游在 `v0.8.2 ~ v0.9.1` 已原生补齐 5 大关键底层能力（**可省去 80% Go 内核二开工作**）：

### 2.1 `v0.9.1` 已原生具备的 5 大核心武器
1. **旧 Python `mcp-server/` 已正式废弃（`#3371`），Go 内核原生内置高性能 MCP Server（`/mcp/<endpoint_id>`）与「索引加速版 `grep_chunks`」**
   - 源码：`internal/mcpserver/tools_retrieve.go`、`internal/mcpserver/tools_wiki.go`。
   - `v0.8.0` 全表顺序扫 `chunks.content ~* ?` 的旧实现已替换；`v0.9.1` 的 `handleGrepChunks` 通过 `grepPatternAndTerms` 提取正则中的字面词，**先走 ParadeDB BM25 倒排索引毫秒级拉取候选**，再用 Go `WithPatternFilter` 做 100% 精确 POSIX 正则核验；同时内置 `search_knowledge(mode=hybrid|semantic|keyword, knowledge_ids=...)`（`#4463`）、`read_document(offset/limit/query)`、`list_documents`、`wiki_index / wiki_search / wiki_read_page`。
   - **300s 超时物理清零**：旧 Python `weknora_mcp_server.py` 的 `/knowledge-chat` 硬编码默认 `WEKNORA_CHAT_TIMEOUT=300`。切回纯检索 API 或内置 Go MCP Endpoint（仅开 `retrieval & reading` + `wiki`，关闭 `ask` 与写工具），300s 超时彻底消除。
2. **`POST /api/v1/knowledge-search` 全面升级（`#3675`, `#4300`, `#4740`）——成为首选主力 REST 接口**
   - 源码：`internal/handler/session/types.go`（`SearchKnowledgeRequest`）、`internal/types/rerank.go`（`RerankOptions`）、`internal/types/retrieval_config.go`。
   - 新增请求级 **`rerank: {"enabled": false}`** 动态开关（或自定义 `top_k / threshold`）、**`parent_slot_aggregation: true`**（同一父块命中多子块时只占 Top-K 中 1 个槽位，防单篇长文霸屏）、`match_count`、`disable_vector_match: true`（纯 BM25 极速模式），且原生支持普通文档库的 `tag_ids` 过滤；租户级支持调节 `rrf_vector_weight / rrf_keyword_weight`。
3. **Wiki 子系统补齐「跨库渐进摘要检索 + 关闭无脑自动编译 + 定量批次生成」（`#3535`, `#4707`, `#4732`）**
   - 新增 **`POST /api/v1/wiki-search`**（`internal/handler/wiki_page.go`）：原生跨多库检索，返回的 `WikiSearchHit` **只含 `slug, title, aliases, summary, match_snippet` 不含长正文**，天然实现省 Token 的两级渐进披露；
   - 新增 **`wiki_config.auto_generate: false`（`#4707`）** 与 **任务队列单篇/小批量（1–100 篇）定向触发 Wiki 整理（`#4732`）**，杜绝万篇杂乱文档全量触发 LLM 编译打爆 MaaS。
4. **跨库零重算向量秒级搬迁 `POST /api/v1/knowledge/move`（`mode: "reuse_vectors"`）**
   - 源码：`internal/handler/knowledge.go`（`MoveKnowledgeRequest`）。同 Embedding 模型下跨库拆分存量文档直接复用已有分块与向量，**0 重新解析、0 Embedding Token 消耗、搬错 5 秒可原路迁回**。
5. **Markdown 标题面包屑自动注入向量 `ContextHeader` + 无中断重解析（`#5024`）+ ParadeDB `v0.25.11-pg17` & 自动建 HNSW（`#3364`）**。

### 2.2 `v0.9.1` 仍需外部网关与数据治理补齐的 3 个边界
1. **无原生文档权威阶梯（`Authority Tier`）乘数与版本区间（`version_range`）过滤**；
2. **`FolderPath` 目前用于 UI/列表浏览，尚未直接下推为 `knowledge-search` 的子树过滤入参**；
3. **多引擎受控共享（防父协议单机毒药污染存算分离衍生引擎）及向 `ContextBase` 的 `dual_read` 切流**仍由薄层 `Overlay Retrieval Gateway` 统一收口。

---

## 三、6 类数据源治理规范与 `WeKnora v0.9.1 ↔ ContextBase` 双写对齐表

| 数据来源 | 离线治理与转换动作 | `WeKnora v0.9.1` 原生载体落点 | `ContextBase Knowledge Bank` 并行双写落点 |
|---|---|---|---|
| **① 研发特性文档** | 标题规范补齐 `# [引擎\|Tier-1\|版本]` 触发原生 `ContextHeader` | **`kb_l2_{engine}_diag`**（打标 `tier:1, type:spec`）+ 勾选定向触发 `v0.9.1` Wiki 编译（`#4732`） | `cb_l2_{engine}_diag`（`tags: ["tier:1","type:spec"]`）+ 开精选 Wiki |
| **② 现役运维处理 Wiki** | 按故障域规整为标准 SOP，补 80 字 `summary` 与症状 `aliases` | **`kb_l2_{engine}_diag`**（设 `auto_generate: false`，API 写入 **原生 `WikiPage + WikiFolder` 目录树**） | `cb_l2_{engine}_diag`（`tags: ["tier:1","type:sop"]`）+ 开精选 Wiki |
| **③ 官方产品文档** | **咨询/诊断拆池**：参数字典/错误码留诊断；购买/计费/概述拆走 | 技术参考留 `kb_l2_{engine}_diag`（`tier:2`）；浅层文档 `reuse_vectors` 迁入 **`kb_l2_{engine}_consult`** | 对应拆入 `cb_l2_{engine}_diag`（`tier:2`）与 `cb_l2_{engine}_consult` |
| **④ BUG 单系统记录** | **严禁原单长日志留主库！** 离线逆向锚定提纯为 ≤300 字《Bug 指纹卡》（烂尾单丢弃） | 原单迁归档；提纯卡批量 `POST /faq/entries` 导入 **原生 `FAQ` 库 `kb_l2_{engine}_bugs`**（启用 `similar_questions` + `negative_questions` 反例防误召回） | 入 `cb_l2_{engine}_diag`（或独立 `bugs` Bank），打标 `["tier:2","type:bug_card","ver:x.y"]` |
| **⑤ 老旧版本运维 Wiki** | 识别旧架构/淘汰版本文档 | `reuse_vectors` 迁入冷库 **`kb_{engine}_archive`**（或置 `disabled / archived`，0 误删风险、默认 0 召回） | **不入活跃 Bank** |
| **⑥ 开源社区文档** | 剔除 80% 基座已知常识；仅留特定版本发行注记与冷门参数 | **彻底移出引擎主库！** 沉入共享兜底库 **`kb_l1b_{family}_fallback`**（`tier:3` 低配额兜底） | 入 `cb_l1b_{family}_fallback`（`tags: ["tier:3","source:opensource"]`） |

> **ContextBase 并行侧代码关键点**：直接复用 ContextBase `Knowledge Bank` 原生 **`max_tokens` 贪心预算装箱**、**`tag_groups` 布尔复合过滤**与**精选 `Tier-1`（≤300 篇/引擎）`both(documents+wiki)` 联合检索**；切流前须优先合入 **`GAP-01`**（修复 `hindsight_api/knowledge/store.py` L1084–1146 硬编码 `to_tsvector('simple', ...)` 导致的无空格中文与报错码词法盲区，补齐中文分词与 `pg_trgm` 精确匹配臂）。

---

## 四、直接可执行的三大落地方案（内网升级 · 3 天存量改造 · 三层评测）

### 4.1 内网离线安全升级 `WeKnora v0.9.1`（6 步零事故 Runbook）
1. **离线镜像同步**：导出 `wechatopenai/weknora-{app,ui,docreader}:v0.9.1` + **`paradedb/paradedb:v0.25.11-pg17`**（必须保持 `pg17`，严禁跨主版本升 `pg18`）。
2. **`.env` 四项红线核对**：
   - **原字保留 `SYSTEM_AES_KEY`**（升级前后严禁改动，否则已保存模型 API Key 全部解密失败）；
   - 固定 `JWT_SECRET` 与 `SYSTEM_SIGNING_KEY`（未配置则用 `openssl rand -hex 32` 生成并永久固定）；
   - 内网断网必开 `SSRF_DNS_WHITELIST_ONLY=true` 与 `SSRF_WHITELIST`；
   - 设置 `WEKNORA_VERSION=v0.9.1`。
3. **停写全量备份**：`docker compose stop app frontend`（严禁执行 `down -v`），执行 `pg_dumpall > weknora-before-091.sql` 并备份文件存储卷（`pg_search 0.24+` 写入新 WAL 记录，回滚只能通过备份恢复）。
4. **先升 ParadeDB 并立即升级扩展 Catalog（防 Segfault 崩溃铁律）**：
   先执行 `docker compose up -d --no-deps --wait postgres`，**在启动 `app` 前**立即执行：
   ```sql
   ALTER EXTENSION pg_search UPDATE;
   ALTER EXTENSION vector UPDATE;
   CREATE EXTENSION IF NOT EXISTS pg_trgm;
   SELECT extname, extversion FROM pg_extension WHERE extname IN ('pg_search', 'vector', 'pg_trgm');
   SELECT * FROM paradedb.version_info();
   ```
   确认 `pg_search = 0.25.11`、`vector = 0.8.4`。
5. **拉起 `v0.9.1` 应用并补 Wiki Trigram 索引**：
   `docker compose up -d docreader app frontend`，确认迁移至 `000137` 后在线建索引（存量 BM25/HNSW 直接兼容无需重跑 Embedding）：
   ```sql
   CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_wiki_pages_search_trgm
     ON wiki_pages USING gin ((title || ' ' || slug || ' ' || summary || ' ' || content) gin_trgm_ops)
     WHERE deleted_at IS NULL AND status <> 'archived';
   ```
6. **配置切流降耗时**：停调 `/knowledge-chat`，统一经 `Overlay Gateway` 并发调用 `POST /api/v1/wiki-search` + `POST /api/v1/knowledge-search`（开启 `parent_slot_aggregation: true`、网关 `Tier` 权威乘数重排与 `2,500 Token` Top-3 正文 + Top 4–10 摘要折叠）；租户检索配置设为 `rrf_vector_weight: 0.5, rrf_keyword_weight: 0.5`。

### 4.2 万篇存量数据 3 天快速升级改造流水线（零重算向量）
- **Day 1 上午（自动盘点出表）**：脚本分页拉取全量文档元数据 + 前 2 个分块（前 600 字），先过确定性域名/标题硬规则（直接分流 ~60%），剩余 ~40% 并发调用内网强模型（`temperature=0`）输出 6 类标签 JSON 生成 `plan.csv`；引擎专家 **30 分钟随机抽检 50 条归档项**（误杀率 `< 2%` 放行）。
- **Day 1 下午（`reuse_vectors` 秒级物理拆库）**：新建同 `embedding_model_id` 的 `consult / archive / fallback` 库，按每批 20 篇调 `POST /api/v1/knowledge/move`（`"mode": "reuse_vectors"`），数分钟内使原诊断主库瘦身 **60%～75%**。
- **Day 2（主库赋权 + 定量建 Wiki）**：对留存核心文档批量绑定 `tier:1 / tier:2` 标签与 `custom_metadata`；开启 Wiki 并设 `auto_generate: false`，仅对 `Tier-1`（≤200～300 篇）分批（每批 ≤100 篇）触发或通过 API 写入结构化 `WikiPage` 目录树。
- **Day 3（BUG 单提纯入原生 FAQ 库）**：用 `distill_compiler.py` 过滤无闭环烂尾单，将已闭环 BUG 单离线编译为 300 字《Bug 指纹卡》，调 `POST /api/v1/knowledge-bases/{bugs_kb_id}/faq/entries` 批量导入。

### 4.3 效果验证与三层评测门禁（直接复用 `taurus-eval`）
1. **构建 80 题四象限靶向考卷（`bench_kb_v1.jsonl`）**：内部研发特性与冷门 SOP（25 题）+ 精确报错码与版本 Bug 卡（20 题）+ 新旧冲突与跨架构毒药红线（20 题）+ 历史已闭环真实工单模糊症状原话（15 题）。
2. **第一层：检索层确定性指标横向 PK**（`python3 -m taurus_eval kb-run` & `kb-compare`，后续 `ContextBase` 就绪直接加入第 3 列同集对比）：
   - 象限 1 & 2 高优权威 **`Hit@3` 提升 `≥ +15 个百分点`**，`MRR@5` 显著上升；
   - 过期/开源/跨引擎 **`Noise@5` 污染率下降 `≥ 70%`**，架构冲突红线题 **毒药泄漏率 `= 0%`**；
   - 首轮注入上下文 **`P95 ≤ 3,000 Tokens`**；
   - 8 并发压测检索延迟 **`P50 < 120ms`、`P95 < 350ms`、超时错误率 `= 0%`**；
   - 模糊症状题 `Hit@5` **不低于改造前基线**。
3. **第二层 & 第三层：端到端 30 题真实工单回放 + 专家离线 HTML 双盲评测 + 线上灰度监控**：
   - 加入 5～10 道“同症状但版本/监控前置指标不符”防过拟合反例题（要求 **0 盲目套用历史 Bug 结论**）；
   - 运行 `taurus-eval` A/B 顺序互换双跑 Judge + `blind_pack.py` 单文件离线匿名盲测 HTML 交引擎专家终审净胜率，并监控灰度后线上检索超时归零与用户主动取消率下降曲线。
