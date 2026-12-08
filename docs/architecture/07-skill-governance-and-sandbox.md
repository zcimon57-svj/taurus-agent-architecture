# 07｜视角 2.2D 详细设计：三级渐进披露 Skill 治理体系、偏门经验安放、防过拟合消融与离线回放小飞轮

- **文档编号**：`ARCH-20261207-07`（v2 深水区强化版 · 关联 **[Issue #7](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/7)**）
- **战略定位**：**视角 2.2D（元 Skill + 症状域渐进式 Skill 独立小飞轮）** + **Skill 过拟合系统性根治手册** + 紧迫方向 2（超长巨型 Prompt 瘦身与野生 Skill 清退重构）
- **映射一级模块**：`Agent Core`、`知识平台`
- **固定专题归属**：**Pod 7｜三级渐进 Skill 治理专题**（1 名 Agent 调优架构研发固定主责工具链与元 Skill + **四大主力引擎各锁定 1 名固定领域专家 Owner 负责本引擎 6–10 个症状域包**）
- **状态**：`DESIGN_SPEC`（内部现网 Skill 导出盘点、消融裁剪与离线回放器落地为 `NOT_RUN`）

---

## 〇、本模块工程攻关七要素总卡（优先级：`P0-6 · Wave 1–2 单点打穿样板 → 全引擎复制`）

| 维度 | 具体工程落点（不讲空话） |
|---|---|
| **1. 硬目标（P0-6）** | ① 每引擎收敛至 **6–10 个按症状域组织的粗粒度 Skill**（严禁按事后根因建窄包）；② 严格落地 **Anthropic 三级渐进披露**（`Level 1 ≤ 600t`、`Level 2 SKILL.md ≤ 200 行 / 1500t`、`Level 3 单层 references/`），首轮基础输入瘦身 `≥ 60%`；③ 偏门真经验 100% 无损三向安放（`references/` / 指纹卡 / 护栏情景卡）；④ 所有 Skill 上线必过 **`No-Skill 裸模型基线` + `同症状异根因对抗集 0 负优化`** 消融门禁。 |
| **2. 历史架构（As-Is）** | 野生 Skill 无版本散落在各引擎容器中；单次发给 Agent 的 Prompt 与静态 Skill 文本膨胀至数万字；每出一次故障就往里硬塞一段特例根因指令和大量开源教科书常识。 |
| **3. 目标架构（To-Be）** | **「GitOps 版本化 `engine-packs` + ContextBase Governed Skill Space（`TaurusSkillHostAdapter` 支持 `legacy/shadow/active` 10s 回切）」** + **「Anthropic 三级渐进披露规范」** + **「`skill-lint` 静态门禁 + 离线沙箱三集消融门禁」**。 |
| **4. 遇到过的真实问题** | ① 巨型单文件 Skill 造成严重注意力稀释（Lost-in-the-Middle）与输出截断；② 因果倒置建窄 Skill（如把复制延迟强偏向大表 DDL）引发确认偏置，遇到备机慢盘/1032 报错时反而比裸模型更差；③ 既怕硬塞主干导致过拟合，又怕删掉导致专家踩过的偏门坑丢掉。 |
| **5. 单点解决能做什么 & 已改进什么** | • **单点可解**：先挑 1 个主力引擎的 1 个高频症状域，把 2 万字臃肿文本瘦身成 `≤ 200 行` 渐进分叉树，3 天内就能直观看到耗时下降与准确率提升。<br>• **单点天花板**：不上 `skill-lint` 和同症状异根因消融门禁，几周后大家为了修新 Case 又会把 `SKILL.md` 改回几千行过拟合巨无霸。<br>• **已改进**：`taurus-eval/taurus_eval/skill_governance.py`（`skill-lint`）与标准样板包 `diagnosing-mysql-replication-lag`（Level 2 仅 591 tokens）已实现并验证；ContextBase `Skill V1.0` 已合主干，`TaurusSkillHostAdapter` 支持 `yank 410` 秒级下架。 |
| **6. 整体系统怎么彻底解决** | 在 `engine-packs` 仓库配置 CI 强门禁（`skill-lint` 拦截根因命名/诱导词/超长文本/嵌套目录）；内网按 `#10` 挂接 `contextbase-skills-client.whl` 与 `TaurusSkillHostAdapter`；按三向规则把现有几十个野生 Skill 逐个重构收编并跑消融淘汰负优化旧包。 |
| **7. 本模块小飞轮 vs 整体大飞轮** | • **本模块小飞轮**：每改一个 Skill 就在离线沙箱跑「`With-Skill vs No-Skill` ×（靶向集 + 同症状异根因对抗集）」，保证单包精干、绝不越改越脆；每当底层模型升级，主动复跑裸模型基线做减法。<br>• **整体大飞轮**：接收大飞轮反事实定界定位出的“Skill 漏查分支/过拟合误导”切片，合入后由整体大飞轮在冻结 Holdout 和活故障影子伴飞中做终极签收。 |

---

## 一、深水区病灶解剖：为什么现网 Skill 会膨胀到 20k 字且出现严重过拟合？

1. **病灶一：因果倒置建窄 Skill（按“事后已知根因”建包，而非“事前可观测症状”建包）**：
   - 出了一个“大表 `OPTIMIZE` 引起备库延迟”工单就写一个专项 Skill 或在主提示词里强推查大表 DDL；线上接单时只知症状不知根因，过窄的强指令在概率上构成**单样本强先验偏置（Anchoring & Confirmation Bias）**，导致遇到“备机慢盘 IO”或“网络闪断”引发的同症状问题时，模型钻进牛角尖漏查其他分支，泛化准确率甚至低于裸模型！
2. **病灶二：在常驻上下文重复科普大模型预训练常识**：
   - 单次请求注入给 Agent 的系统 Prompt 与静态文本极度膨胀（可达数万字量级），大量篇幅在教大模型开源 MySQL/PG 通用原理，造成严重的注意力稀释（Lost-in-the-Middle）与输出截断。
3. **病灶三：偏门长尾经验摆错了层级**：
   - 把半年才遇一次的罕见内核竞态排查步骤直接平铺写进常驻主 `SKILL.md`，让 99% 的常规单背负上下文噪音和误导风险。

---

## 二、业界标杆方法论落地：Anthropic 三级渐进披露架构与偏门经验三向安放

全面采纳 **Anthropic Agent Skills 开放工程规范（`agentskills.io` 三级渐进式披露 Progressive Disclosure）+ `skill-creator` 裸模型基线与 A/B 消融评测法**，确立 Taurus Skill 铁律。

### 2.1 量化治理目标（硬性工程预算）
1. **数量大幅做减法收敛**：每个数据库引擎的主诊断 Skill **严格收敛至 `6–10 个`「粗粒度症状域包」**（如：① 主备复制与同步异常域；② CPU/IO/内存资源饱和与慢查询域；③ 锁等待与连接风暴域；④ 实例崩溃重启与倒换域；⑤ 空间暴涨与数据一致性域；⑥ 慢 SQL 索引与执行计划优化域）。
2. **三级渐进式披露体积硬上限（打包 CI 超限直接阻断！）**：
   - **`Level 1｜启动发现目录层（YAML Frontmatter）`**：常驻注入的仅限各 Skill 的 `name + description`，单条 `≤ 80 字`，单引擎全量目录总计 **`≤ 600 tokens`**；
   - **`Level 2｜主干激活控制层（SKILL.md 正文）`**：仅当路由匹配该症状域（`M2` 模式）时按需加载 1 个主包，硬限制 **`≤ 200 行 / ≤ 1,500 tokens`**；连同常驻元规程 `meta/01_scientific_triage`（`≤ 1,000 tokens`），首轮总指令体积较现网 20k 字**压降 ≥ 70%**；
   - **`Level 3｜按需深水执行层（references/ 与 scripts/）`**：仅在主干前序步骤排除常见原因且命中明确前置信号时，由 Agent 调 `read_skill_reference` 动态读取；单参考文件 `≤ 1,200 tokens`，**强制单层直接引用（严禁 `SKILL.md → A.md → B.md` 链式跳转！）**，超过 100 行的参考文件顶部必配 10 行目录（TOC）。

### 2.2 历史偏门经验「一条不丢、零过拟合」三向安放标准

| 历史偏门经验性质 | 唯一正确安放位置 | 常驻主干开销 | 为什么既保住经验又绝不过拟合？ |
|---|---|---|---|
| **① 多步交互型长尾子剧本**<br>（如排除常规 IO/锁后才需连查 3 个系统视图定位的 `MTS 协调线程假死`） | 所属症状域包下的 **`references/<sub-playbook>.md`**（Level 3） | 主 `SKILL.md` 仅占 **1 行前置条件指针（~25 tokens）** | 95% 常规故障不触发前置条件、完全不读该文件；一旦真遇偏门信号立即展开完整专家级深挖步骤。 |
| **② 特征一击必杀型偏门 Bug / 罕见报错码**<br>（如 `SAL error -4092` 或特定小版本已知缺陷） | 编译为**「异常指纹卡」**存入 `06` 册 **`kb_pool = diagnostic` 诊断知识池** | **0 tokens**（完全不写进 Skill） | 成百上千条历史 Bug 不撑爆 Skill 目录；现场采到罕见报错词后通过 BM25+版本过滤秒级精准召回。 |
| **③ 无唯一错误码的多因素奇葩耦合案**<br>（如时钟回拨 + 连接池配置耦合导致悬挂） | 编译为**「带护栏情景案例卡」**存入 **ContextBase 情景库** | **0 tokens** | 仅在深水区启发召回 Top-2，并带系统强制防照搬提示（必须先调工具证实前置条件重现）。 |

### 2.3 `SKILL.md` 编写「六大铁律（四写四不写）」
1. **铁律 1（症状域动名词命名，严禁根因命名）**：使用 `diagnosing-<engine>-<observable-symptom>`（如 `diagnosing-mysql-replication-lag`），**严禁建 `fixing-mysql-large-ddl-lag`**。
2. **铁律 2（Frontmatter 触发边界双写）**：`description` 必须显式包含 `Use when...`（一线真实报警词/症状词）与 `Do NOT use when...`（纯静态参数咨询、其他引擎互斥说明）。
3. **铁律 3（先分叉证伪、禁单行道线性剧本）**：每一步必须组织为 `必采工具信号 → 多分支互斥判定条件（Branch A / Branch B）`，强迫模型先做宽度消元再深度定性。
4. **铁律 4（概率中性措辞，禁用锚定诱导词）**：禁用 `往往是因为 X`、`优先怀疑 Y`；统一使用 `在观测到证据 E 前不得认定/排除 H；若满足条件 C1 进入分支 1，否则进入分支 2`。
5. **铁律 5（四写四不写裁剪红线）**：
   - **四不写**：① 开源数据库通用教科书原理不写；② 具体历史客户单死结论不写；③ 时间转换/置信封顶等可代码化规则不写；④ 大段静态参数表不写。
   - **四必写**：① **内部私有 MCP 工具精准映射**；② **二义性现象的必做反证与二次采样判据**；③ **缺证停止边界**；④ **高危禁忌操作红线**。
6. **铁律 6（三处重复文字下沉硬代码）**：双周审计跨 3 个 Skill 重复出现的自然语言约束，一律下沉至 Harness / MCP 网关代码并从文本删除。

---

## 三、标准落地范本：正反重构对比（以 MySQL 复制延迟为例）

### ❌ 反面教材（现网典型的过拟合 + 常识堆砌写法，禁止合入！）
> `mysql_ddl_lag.md`（节选，3,200 字）：
> “MySQL 主从同步依赖主库 dump 线程发送 binlog 到备库 IO 线程写 relay log……（800 字开源常识）。遇到备库延迟破万秒且 CPU 不高时，**最常见原因是大表执行了 `OPTIMIZE TABLE` 或 DDL 占满单核回放**，请立刻查是不是在做大表整理，不要去重建备机因为备份空间可能超过 200%……”
> *缺陷诊断*：在非 DDL 引起的延迟单（如备机磁盘慢盘、主库大事务批量删除无主键表、网络丢包）上产生强烈诱导误判。

### ✅ 正面标杆（三级渐进式披露标准目录与正文范本）
```text
engine-packs/mysql/skills/diagnosing-mysql-replication-lag/
├── SKILL.md                                    # Level 2 主干控制流 (≤ 120 行)
├── required_evidence.yaml                      # 机器可读《必备证据矩阵》(驱动在线封顶与离线审计)
├── references/                                 # Level 3 单层按需长尾子规程
│   ├── sql-thread-errno-1032-1062-gtid.md
│   ├── mts-parallel-coordinator-stall.md
│   └── row-format-nopk-full-scan-replay.md
└── evals/
    ├── trigger_queries.jsonl                   # 20 条 should-trigger + 20 条 should-not-trigger
    └── contrastive_cases_manifest.json         # 同症状 4 种不同根因回放测试清单
```

**`SKILL.md` 标准正文结构**：
```markdown
---
name: diagnosing-mysql-replication-lag
description: >
  Use when investigating MySQL primary-replica sync delay, rising Seconds_Behind_Master,
  slow relay log catch-up, or HA switchover blocked by replica lag.
  Do NOT use for static parameter consultation without active lag, or for TaurusDB SAL storage lag.
---
# MySQL 主备复制延迟分叉排障规程

## Step 1：首跳二元分叉（线程报错中断 vs 双线程运行慢回放）
调用 `mysql_get_replication_status` 核实双线程与位点状态，按实测值进入唯一分支：
- **分支 1A（线程中断停滞）**：`Slave_IO_Running != Yes` 或 `Slave_SQL_Running != Yes` 或 `Last_Errno != 0`
  - 若 `Last_SQL_Errno` 为 `1032 / 1062 / GTID 事务冲突` → 读取 `./references/sql-thread-errno-1032-1062-gtid.md`。
  - 若 IO 线程断连 → 调用 `mysql_grep_error_log`（锁定故障时间窗）核查网络闪断、复制账号鉴权或主库 binlog 清理。
- **分支 1B（双线程均为 Yes 但延迟持续存在）**：进入 Step 2 区分“真锁死零推进”与“重负载慢回放”。

## Step 2：推进速率二次采样反证与瓶颈归因
1. 并行调用 `mysql_get_processlist`（观察回放线程 `State / Time`）与 `mysql_get_host_metrics`（核查备机磁盘 IOPS/await、CPU 单核饱和及网络吞吐）。
2. **强制二次采样（防将慢推进误判为死锁中断）**：当单条大事务或 DDL 长时间处于活跃应用态时，间隔 `60–120s` 再次调用 `mysql_get_innodb_metrics` 与复制位点：
   - 物理读页数或 `Exec_Master_Log_Pos` 持续增长 → 定性为**持续慢回放推进中**（计算追平预计耗时）；若疑为无主键表全表扫描回放，读取 `./references/row-format-nopk-full-scan-replay.md`。
   - 位点与引擎内部计数完全静止 → 核查备库本地元数据锁/行锁阻塞源（`mysql_get_innodb_trx_and_locks`）；若开启多线程复制（MTS）且协调线程空等，读取 `./references/mts-parallel-coordinator-stall.md`。

## Step 3：时间线因果反证（剥离伴生告警）
若同时伴随自动备份失败、慢查询激增等现象，必须比对延迟起涨时刻 $T_{\text{lag}}$ 与伴生事件时刻 $T_{\text{other}}$：凡 $T_{\text{lag}} < T_{\text{other}}$，排除伴生事件为根因。

## 高危禁忌与缺证边界
- 双线程持续推进期间，或未核实实例备份空间余量与重搭数据量前，**严禁输出“重建备机”建议**。
- `mysql_get_replication_status` 失败/无权限时立即终止推测，交由输出护栏执行 `≤ 0.45` 缺证降级。
```

---

## 四、业界 `skill-creator` 五步评测驱动治理工作流与离线沙箱

所有存量与新增 Skill 必须走完以下 **5 步标准化工程闭环**（依托 `03` 册离线评测底座，无需碰生产环境）：

1. **Step 1 — 跑 `No-Skill` 裸模型基线（证明该 Skill 有存在必要！）**：
   - 卸掉目标场景 `SKILL.md`（仅保留标准 MCP 工具），在虚拟回放网关跑该症状域考题，精准记录裸模型到底错在哪（漏调哪个内部工具？漏了二次采样？）。**裸模型本来就能做对的步骤绝不写进 Skill！**
2. **Step 2 — 存量野生 Skill 四象限拆解收编**：
   - 将四大引擎现网容器散落的野生 Skill 全量导出，专家逐段标定：`[删]` 开源常识、`[留 Level 2]` 核心分叉反证树、`[沉 Level 3 references/]` 长尾多步子规程、`[转诊断知识池]` 版本特定 Bug 指纹。
3. **Step 3 — `Trigger` 触发器正负集自动调优**：
   - 每个症状域包配 `20 条应触发提问 + 20 条易混淆不应触发提问（含纯静态咨询题与相邻症状题）`，测试 Level 1 YAML `description` 路由准确率直至 **召回率 `≥ 95%`、误触发率 `≤ 5%`**。
4. **Step 4 — 同症状多根因对抗消融门禁（`With-Skill` vs `No-Skill` A/B Eval · 专杀过拟合！）**：
   - 利用 **Layer E1（历史轨迹前缀截断单步动作断言，3 秒验完第 $k$ 步反证工具调用）** 与 **Layer E2/E3（Flight Recorder 快照 + 时间旅行 + 真值世界模拟器多轮回放）**，在同一症状下涵盖 **≥ 3–4 种不同真实根因** 的测试集上盲比 `With-Skill` 与 `No-Skill`：
   - **淘汰铁律**：若 `With-Skill` 在某单一根因涨分、但在同症状其他根因反例上较裸模型掉分 → **判定过拟合打回重写**；若整体得分未显著优于 `No-Skill`（净胜 `≤ 0`）→ **直接删除该冗余 Skill**！
5. **Step 5 — 四大跨引擎元 Skill 统一收口**：
   - 独立维护精简元规程：`meta/01_scientific_triage`（常驻科学反证）、`meta/02_ops_code_spec_triage`（按需加载：锚定精确 Commit 查源码+Spec，90s 预算 L1 快恢 + L2 无损移交研发）、`meta/03_session_distiller`、`meta/04_trace_auto_attributor`。

---

## 五、分阶段工时与可执行硬验收标准（SKILL-AC v2）

- **工作量**：Phase U（20k Prompt 解剖瘦身 + 四引擎现网野生 Skill 100% 导出与四象限拆解清退 + Top 8–12 高频症状域按三级渐进披露重写并补 `required_evidence.yaml`）**8.5 人天（+4 引擎专家各 0.5–1d）**；Phase F（`No-Skill` vs `With-Skill` 对抗消融门禁与 Trigger 评测器落地 + 长尾经验迁入 `references/` + `meta/02` 代码+Spec 定界单引擎样板）**7.5 人天**。

| 验收编号 | 验收场景与具体测试方法 | 硬达标判定标准（Pass Criteria） |
|---|---|---|
| **SKILL-AC-01** | **超长巨型 Prompt 瘦身与三级渐进体积硬锁检查**：CI 扫描全部 `engine-packs/` 并抽检线上真实请求 `prompt_token_breakdown` | 单引擎 Level 1 目录 **`≤ 600 tokens`**、任一主干 `SKILL.md` **`≤ 200 行 / 1,500 tokens`**、`references/` 100% 为单层直接引用；线上首轮基础指令总字数较 20k 基线**压降 `≥ 65%`** |
| **SKILL-AC-02** | **现网野生 Skill 清零与偏门经验无损三向迁移审计**：核对四大引擎生产容器挂载目录与拆解台账 | 生产容器未版本化野生 Skill 数 **`= 0`**；原野生 Skill 中全部已核实有效偏门经验 **100% 登记迁入 `references/`、诊断库 Bug 指纹卡或情景案例库（有效资产丢失 = 0）** |
| **SKILL-AC-03** | **Level 1 `Trigger` 路由精准度测试**：对四引擎全部主症状域包运行正负触发测试集（含纯静态咨询负例） | 目标症状触发召回率 **`≥ 95%`**，纯静态咨询或跨症状误激活率 **`≤ 5%`** |
| **SKILL-AC-04** | **`With-Skill` vs `No-Skill` 同症状多根因防过拟合消融验收**：在四大引擎核心症状域（每域含 ≥3 种不同根因样本）执行离线回放与前缀动作断言 | 全部上线 Skill 相对 `No-Skill` 裸模型基线实现**净正收益**，且在同症状异根因反例切片上 **`0 退化`**（原查出的负优化过拟合 Skill 100% 完成重写或淘汰） |
| **SKILL-AC-05** | **Top 12 高频场景《必备证据矩阵》覆盖与历史错单转正**：检查 `required_evidence.yaml` 并重放定界归属 Skill 的历史失败单 | 覆盖 ≥75% 现网单量的核心症状域 100% 配齐 `required_evidence.yaml`；原 Skill 漏查/推反历史错单离线虚拟回放转正率 **`≥ 80%`** |
| **SKILL-AC-06** | **运维态代码 + Spec 分级定界样板验收**：主力引擎 3 个需结合源码分支与 Spec 定性的真实案例实测 | 100% 锚定精确 Commit（禁 `master`），`≤ 90s` 内输出安全 L1 快恢动作与含精确源码行号/已排除项的 L2 研发移交包 |
