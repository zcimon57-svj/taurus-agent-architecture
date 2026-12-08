# ContextBase 双写切换两周硬执行计划（Knowledge Bank + Governed Skill Space）

- **关联专题 Issue**：[#10](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/10)（联动 [#9](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/9) 总纲、[#6](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/6) 知识治理、[#7](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/7) Skill 治理）
- **关联上游底座仓**：`RSIXDB/hindsight`（ContextBase） · 独立评测仓 [`zcimon57-svj/taurus-eval`](https://github.com/zcimon57-svj/taurus-eval)

> **状态**：`DRAFT_FOR_REVIEW`（2026-12-07 晚起草，待 2026-12-08 审阅可行性与补人拍板后正式启动）  
> **关联总纲与专题**：关联 #9（总纲 Epic）、#6（Pod-6 知识与 ContextBase）、#7（Pod-7 Skill 治理）  
> **目标节奏**：**本周（12-08 ~ 12-12）完成切换准备与封版 → 下周（12-14 ~ 12-18）启动生产双写切换与对外演示交付**

---

## 一、硬边界与范围声明

1. **彻底剔除 Memory（记忆）模块**：专家系统不需要 Memory Bank / 情景记忆 / 用户记忆隔离（`RSIXDB/hindsight#177` 不纳入范围、不占工时、不作为依赖）。
2. **本次唯一接入范围**：
   - **Knowledge Bank（替代/双写 WeKnora）**：承接专家系统多引擎知识文档存储、解析与检索；**Wiki 能力下周仅对精选高价值诊断文档（≤ 300 篇）按需开启编译**，全量万篇文档先走原文 Knowledge Bank 索引，避免 LLM 编译打爆 MaaS 额度与队列。
   - **Governed Skill Space（受治理 Skill 空间）**：承接 TaurusDB 等引擎排障 SOP 管理、审批发布、轨迹自进化与 `yank 410` 秒级下架。
3. **首批双写试点范围**：下周率先以 **TaurusDB（主力引擎）+ MySQL（对照/共享父库）** 执行生产双写与旁路双读切换，达标后 W3–W4 按模板批量复制至 PG / DCS 及其他引擎。
4. **零破坏红线**：所有写路径遵循 **WeKnora 主写 + ContextBase 异步双写（Fail-Open，绝不阻塞现网录入）**；读路径经统一检索网关支持 `weknora | dual_read | contextbase` 配置切换与 **10 秒一键回切**；Skill 宿主默认关闭，按 `legacy → shadow → active` 灰度，10 秒可回切。

---

## 二、全员最新代码/PR 基线核对（截至 2026-12-07 晚）

基于 `RSIXDB/hindsight` 全体同事最新主干提交与 Open PR 核实（已剔除 Memory 线）：

| 负责人 | 最新真实进展（`RSIXDB/hindsight`） | 对本次切换的状态判断 |
| :--- | :--- | :--- |
| **`ContextBase 核心检索与 Wiki 组`** | **已合入 `main`**：`#168`/`#182`（多库检索 `bank_ids`、用途发现、控制台多库搜/看原文、统一只读 MCP `search_knowledge_banks`）；`#164`/`#185`/`#187`/`#194`（知识库内置 Wiki 首版：存储、编译、控制台、跨库联合检索 `documents/wiki/both`、备份）。<br>**Open PR/Issue**：`#198`（Wiki 编译 Token 可配，可合）、`#197`（Wiki 控制台体验优化，可合）、`#193`/`#195`（Agent 范围引导 & 306 段/8 库 Wiki 评测，Draft）、`#189`/`#191`/`#196`（安装器发版与千段 Wiki 编译容量压测）。 | 底座主体已进主干；只需本周合并 `#197/#198`，千段 Wiki 压测未完故下周先限精选文档开 Wiki。 |
| **`Docling 文档解析专项`** | **Open PR `#156`**（`codex/complex-pdf-knowledge-ingest`，12-07 已 `Merge main`）：Docling 多格式文档（PDF/DOCX/XLSX/PPTX/EPUB/图片 OCR）、多级表头表格、分块定位、原件下载、失败 PDF 分批重试与重新解析。 | **强依赖未合**：当前 `CONFLICTING`，且 `代码评审与架构把关` 给出 `CHANGES_REQUESTED`（4 项具体缺陷）+ 待补真实 Docling+Worker 恢复验收。 |
| **`检索评测模块专项`** | **Open PR `#183`**（`codex/knowledge-retrieval-evaluation`，12-07 已 `Merge main`）：控制台内置批量检索评测（JSONL 导入、Worker 续跑、Recall@5/10、MRR@10、nDCG@10、P50/P95、双轮对照）。 | **强助力未合**：当前 `Draft` + `CONFLICTING`，本周解冲突合入即可支撑下周验收与演示。 |
| **`Skill 治理底座专项`** | **已合入 `main`**：Skill V1.0 完整底座（`#134/#144/#145/#147/#157/#166/#175/#176`），含 Skill 双表中文 BM25、12 套标定 TaurusDB SOP、`contextbase-skills-client.whl`、`TaurusSkillHostAdapter`（`legacy/shadow/active` 一键回切）与 Prometheus 指标。<br>**Open PR `#186`**（Skill V1.1：`#178` KB 合成 Skill + `#179` 轨迹自进化 + `#180` Hermes/Claude Code 深度宿主集成，`MERGEABLE`、`Draft`），已过 Stage 2 联合验收。 | V1.0 已在主干；`#186` 去 Draft 合主干，并同步修老 Skill 导入误杀（YAML 深度限制、`SEC01` 文档占位符误报）。 |
| **`代码评审与架构把关`** | **已合入 `main`**：`#124`（按 Bank 中文 BM25，仅覆盖 Memory Bank）。<br>**在途**：`#177`（用户记忆隔离，**不需要**）、`#181`（工作空间整合与知识晋升人工审核，非下周硬前置）。 | 本周主要需协助 2 小时复核 `#156` 4 项修复签放，主线开发不受打断。 |
| **专家系统侧（内网现网）** | 现网仍为 WeKnora 8+ 单引擎独立库（存在 300s 超时硬伤）+ Hermes `0.21.3` + 20k 字老 Skill；已有 `weknora_overlay_gateway.py` 雏形与 `taurus-eval` 零依赖评测套件。 | **双写工程为空白**：缺存量迁移/增量双写同步器、缺网关 `contextbase/dual_read` 适配、缺 Hermes `0.21.3` 宿主挂接、缺内网实例。 |

---

## 三、真实剩余的 8 项 P0 硬缺口（跟踪清单）

### A. ContextBase 代码侧（本周四 12-10 18:00 前必须合入 `main` 封版 `rc-taurus-switch-v1`）
- [ ] **GAP-01【头号技术盲区】Knowledge Bank 补齐中文词法检索**：实查最新 `main` 的 `hindsight_api/knowledge/store.py`（L928/1000/1338–1411）仍写死 `to_tsvector('simple', ...)`（`#124` 仅做 Memory Bank，`#145` 仅做 Skill 双表，`#122` 测试用的双字补丁未合主干）。需补齐 `zhparser + pg_textsearch` BM25（或若内网 PG 暂缺插件，先落 `pg_trgm` / 中文双字索引保底），保证中文排障文档、错误码与长参数表召回不低于 WeKnora。
- [ ] **GAP-02 PR `#156`（Docling 复杂文档解析）修复 4 项 Review 缺陷并合入 `main`**：① `test_complex_pdf.py` 导入路径改 `from tests.aiohttp_stub import stub_server`；② 重解析失败后清理残留旧子文档；③ 超长表格行继续分块防超 Embedding 上限与预算丢弃；④ 跨页来源范围贯通；解冲突并补齐真实 Docling+Worker 恢复验收。
- [ ] **GAP-03 PR `#183`（批量检索评测）+ PR `#197` / `#198`（Wiki 控制台与编译 Token 限额）合入 `main`**。
- [ ] **GAP-04 PR `#186`（Skill V1.1）去 Draft 合入 `main` + 放宽老 Skill 导入阻断**（`_MAX_YAML_DEPTH` 与文档占位符 `SEC01` 误报）。

### B. 专家系统双写切换 & 运维侧（本周从 0 到 1 建成）
- [ ] **GAP-05 WeKnora → ContextBase 存量迁移 + 增量双写同步器（Dual-Write Syncer）**：
  - 存量导出、去噪/分池过滤（`consultation` vs `diagnostic`）与批量 `files/ingest` 导入脚本；
  - 增量文档新增/更新/删除异步双写通道（Fail-Open 不阻塞 WeKnora 主写）、`weknora_doc_id ↔ contextbase_doc_id + content_sha256` 映射表、死信重试与每日一致性对账脚本。
- [ ] **GAP-06 检索网关 `Overlay Gateway` 扩展 `contextbase` 与 `dual_read` 后端**：
  - 基于现有 `weknora_overlay_gateway.py` 保持 `POST /v1/kb/retrieve` 契约不变，接入 `/v1/default/knowledge-banks/search`（支持 `documents/wiki/both` 与 **12s 硬超时熔断**）；
  - 实现 `backend: weknora | dual_read | contextbase` 配置切换与 10s 回滚；外层保留多引擎意图门控、MySQL 毒药过滤、分库配额与差异卡置顶（补齐当前多库搜索不支持 `tag_groups`/`excluded_engines` 限制）。
- [ ] **GAP-07 现网 Hermes `0.21.3` 宿主挂接 Skill 客户端 + 真实 SOP 替换**：
  - 验证 `contextbase-skills-client.whl` 在现网 Hermes `0.21.3` 容器/执行器中的兼容性并挂接 `TaurusSkillHostAdapter`（默认 `legacy`，支持 `shadow/active` 秒级切换）；
  - 12 套标定 TaurusDB SOP 替换为 DBA 脱敏签收的生产原稿，并同步瘦身现网 20k 字老 Skill。
- [ ] **GAP-08 内网云环境实例拉起、模型/扩展对齐与压测**：
  - 拉起 1 套内网独立预发/准生产 ContextBase + Docling 实例，打通云 PG（确认 `vector/pg_trgm/zhparser/pg_textsearch`）、OBS、内网 MaaS（LLM/Embedding/Reranker 维度与并发限流）、TLS/鉴权、Prometheus 告警与定时备份。

---

## 四、补人清单（锁定 2 周全脱产，12-08 上午到岗）

现有 ContextBase 研发均在收口主线（`ContextBase 检索/Wiki 组` / `Docling 文档解析专项` / `检索评测模块专项` / `代码评审与架构把关`），专家系统侧双写与内网运维当前无人专职承接，**必须补充以下 5 个坑位**（如缺任一坑位，对应里程碑需明确延期或裁剪范围）：

- [ ] **补人 1｜ContextBase 检索/PG 后端（1 人全职）**：D1–D3 攻克 **GAP-01（Knowledge Bank 中文词法检索）** 合主干，协助 `#156/#183` 解冲突与压测调优。
- [ ] **补人 2｜专家系统后端：双写 + 网关（1 人全职）**：交付 **GAP-05（存量搬迁 + 增量双写同步器 + 对账）** 与 **GAP-06（`Overlay Gateway` `dual_read/contextbase` 适配与 12s 熔断）**，下周值守双写切流。
- [ ] **补人 3｜专家系统运行时/Agent 研发（1 人全职）**：交付 **GAP-07（内网 Hermes `0.21.3` 挂接 `contextbase-skills-client.whl` / `TaurusSkillHostAdapter` 与老 Skill 瘦身配合）**。
- [ ] **补人 4｜内网 SRE / 云部署运维（1 人，W1 全职 + W2 半职）**：D1–D2 48h 内交付 **GAP-08（内网云 PG/OBS/Docling/MaaS/网关/告警/备份）**，负责发版与回滚保障。
- [ ] **补人 5｜测试评测专人（1 人全职）+ TaurusDB DBA 专家（1 人半职签收）**：产出 50 题检索集（30 通用 + 20 架构红线）+ 20–30 历史真实工单，签收 12 套生产 SOP，跑通 `taurus-eval kb-compare`、`#183` 批量评测与 `shadow` 盲评。

---

## 五、两周逐日硬执行作战表

### 第一周：切换准备与封版（12-08 周二 ~ 12-12 周六）

| 日期 | 硬里程碑（18:00 验收） | 核心动作 | 主责人 | 阻断升级红线 |
| :--- | :--- | :--- | :--- | :--- |
| **D1（12-08 周二）** | ① 5 补人到位开战<br>② `#197/#198/#186` 合入 `main`<br>③ 内网云资源清单落定 | • 拍板补人名单与作战看板<br>• `ContextBase 检索/Wiki 组` 合 `#197/#198`；`Skill 治理底座专项` 合 `#186`<br>• `Docling 文档解析专项` 修 `#156` 4 项意见；`检索评测模块专项` 解 `#183` 冲突<br>• **补人 4** 落实内网云 PG/OBS/Docling/MaaS 资源<br>• **补人 1** 启动 GAP-01 中文词法方案 | 全员 + 补人 1/4 | 18:00 前云 PG/OBS/MaaS 未审批落定，当晚直接升级特批。 |
| **D2（12-09 周三）** | ① `#156`、`#183` 合入 `main`<br>② 内网 ContextBase+Docling 实例就绪<br>③ 双写同步器初版完成 | • `代码评审与架构把关` 签放 `#156` 并合主干；`#183` 合主干<br>• **补人 4** 拉起内网环境并验通 `files/ingest` + `search` + `/metrics` + OBS<br>• **补人 2** 完成存量导出清洗 + 增量双写同步器与对账表<br>• **补人 3** 实测 Hermes `0.21.3` 挂接 `contextbase-skills-client.whl`<br>• **DBA** 交付 12 套生产 SOP 原稿与 20 道红线题 | 解析与评测专项 / 补人 2/3/4 / DBA | 若内网 PG 暂不支持 `zhparser`，当晚切 `pg_trgm`/双字保底，不干等插件审批。 |
| **D3（12-10 周四）** | ① GAP-01 中文词法合入 `main`<br>② 切出封版 Tag `rc-taurus-switch-v1`<br>③ 网关 `dual_read` + Skill 宿主测试通过 | • **补人 1** 合入 KB 中文词法 PR；**补人 4** 升级内网预发至 `rc-taurus-switch-v1`<br>• **补人 2** 完成网关 `contextbase/dual_read` 适配与 12s 熔断联调<br>• **补人 3** 完成 `TaurusSkillHostAdapter` 挂接与 10s 回切演练<br>• **Skill 治理底座专项** 完成 12 套生产 SOP 入库审批发 `stable` | 补人 1/2/3/4 + Skill 治理底座专项 | GAP-01 若 18:00 未合入，周四晚连夜收口。 |
| **D4（12-11 周五）** | ① TaurusDB + MySQL 存量全量导入对账 100%<br>② 50 题检索 PK + 并发压测完成<br>③ 故障注入与 10s 回滚通过 | • **补人 2/4** 全量导入 TaurusDB & MySQL 存量文档（分池去噪）+ 精选 ≤ 300 篇诊断文档编 Wiki，对账 0 丢失<br>• **补人 5** 用 `taurus-eval kb-compare` + `#183` 跑 50 题（WeKnora vs ContextBase `documents/wiki/both`）<br>• 压测 P95（目标 ≤ 2s）+ ContextBase 断网/超时故障注入验证主链 0 阻塞 | 补人 2/4/5 + Skill 治理底座专项 | 若 Recall@5 低于基线或红线污染 > 0%，D5 专攻调优复测。 |
| **D5（12-12 周六，缓冲/签发）** | 签发《下周生产双写切换令》 | • 收口 D4 尾部问题并复跑过线；冻结切换/回滚 Runbook 与值班表；彩排对外演示脚本 | 全员 | 签发门禁：对账 100% + 双写 Fail-Open 通过 + 回滚 ≤ 10s + 评测不低于基线。 |

### 第二周：生产双写切换与对外演示交付（12-14 周一 ~ 12-18 周五）

| 日期 | 切换动作 | 读写拓扑 | 验收标准 |
| :--- | :--- | :--- | :--- |
| **D6（12-14 周一）** | **开启 TaurusDB + MySQL 生产增量双写** | 写：WeKnora 主写 + ContextBase 异步双写（Fail-Open）<br>读：100% WeKnora | 24h 新增/更新/删除双写成功率 ≥ 99.5%（死信补偿后 100% 一致），现网录入延迟增量 = 0ms |
| **D7（12-15 周二）** | **开启网关 `dual_read` + Skill `shadow`** | 读：主返 WeKnora，旁路镜像异步查 ContextBase 落盘比对<br>Skill：只读 `shadow` 双跑 | 采集 ≥ 100 次真实生产双读样本；0 次 300s 超时；对现网宿主机与成功率 0 副作用 |
| **D8（12-16 周三）** | **出 48h 真实流量战报 + 小比例切读（10%→30%）+ Skill 10% `active`** | 写：保持双写热备<br>读：TaurusDB 10%→30% 切 `contextbase`（超时/故障自动降级 WeKnora） | 召回/准确率持平或提升、架构红线污染 **= 0%**、P95 ≤ 2s；实战通过 1 次 10s 一键回切演练 |
| **D9（12-17 周四）** | **TaurusDB 扩量 50%→100% ContextBase 主读 + PG/DCS 启动存量导入 + 对外演示就绪** | TaurusDB 知识与 Skill 全量由 ContextBase 承载（保留 WeKnora 双写热备 1–2 周后再停写） | 交付面向领导的**真实生产对外演示**：① 真实排障对比战报；② 控制台多库+Wiki+批量评测 `#183`；③ Skill 审批发布 + 轨迹提炼 + `yank 410` 秒级止血 |
| **D10（12-18 周五）** | **首周切换复盘 + 锁定 W3–W4 剩余引擎切主排期** | 核验 7×24 告警、备份恢复与双写对账零差异 | 输出《TaurusDB 双写切换验收报告》+《全量 8+ 引擎切换排期表》 |

---

## 六、2026-12-08 评审可行性待拍板项（审阅清单）

- [ ] **决策 1（补人确认）**：5 个补人坑位是否可于 12-08 到位并锁定 2 周全脱产？（若无法补齐，须明确延期节点或缩减首批范围）
- [ ] **决策 2（资源确认）**：内网云 PG（含扩展权限）、OBS、Docling 算力与 MaaS 额度能否在 48 小时内审批落位？
- [ ] **决策 3（范围确认）**：同意首批仅切 **TaurusDB + MySQL**，且 Wiki 仅对精选诊断文档（≤ 300 篇）开启、全量走原文 Knowledge Bank？
- [ ] **决策 4（跨仓同步）**：本计划可行性确认后，是否需将 ContextBase 代码侧子项（GAP-01/02/03/04）同步拆单至 `RSIXDB/hindsight` 联动跟踪？
