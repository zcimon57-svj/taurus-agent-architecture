# 00｜Taurus 专家系统：顶层全景架构、大小飞轮体系与双紧迫并行推进总纲（v2 深水区强化版）

- **文档编号**：`ARCH-20261207-00`（总设计 / Master Epic · 关联 **[Issue #9](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/9)** · 前置问题全景 **[Issue #11](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/11)** / [PROBLEM-ANALYSIS.md](../overview/PROBLEM-ANALYSIS.md)）
- **状态**：`DESIGN_SPEC`（工程设计与深水区实证验收总纲；内部生产改造与验收 `NOT_RUN`）
- **适用范围**：Taurus 专家系统全产品线（首期聚焦 `TaurusDB / MySQL / PostgreSQL / DCS(Redis)` 四大主力引擎，架构原生支撑扩展至 `GeminiDB / DDS / HCS` 等 8+ 引擎及 20w+ 现网实例）

---

## 一、第一性原理、模型训练/推理视角校准与终极目标

### 1.1 从「排障第一性原理 × 模型训练/推理数据工程」看透深水区四大陷阱
前期规划若只停留在“洗知识、修 MCP、写 Skill、建题库”的表层动作，极易掉入领域 Agent 研发的四个深水区陷阱：
1. **Skill 过拟合陷阱（In-Context Overfitting）**：把具体历史个案的根因或开源教科书常识塞进常驻 `SKILL.md`（现网已膨胀至 `~20k 字`），在概率上等价于推理期**单样本强先验锚定**——不仅稀释注意力，更导致遇到“同症状、不同根因”的新故障时严重隧道视野（Confirmation Bias），甚至不如裸模型；
2. **咨询与诊断混池陷阱**：把海量浅层客服/产品规格 FAQ 与深度故障排障知识混在同一向量池、共用同一执行链，导致纯咨询调重工具变慢，而深度诊断检索 Top-5 全被浅层概念文档占满；
3. **脏语料直灌陷阱**：外部工单含 75%+ 对客安抚辞令（“网络抖动/已重启恢复”），WeLink 应急大群前 80% 楼层是错误头脑风暴猜测，本地开发机记录含海量废命令与敏感凭据——不经逆向锚定与结构化分流编译直接切片入库，只会系统性毒害模型；
4. **易逝现场下的评测与定界死穴（Off-Policy Eval under Ephemeral State）**：生产故障 15 分钟就被恢复、瞬时内存态物理湮灭，生产环境禁重放故障、类生产复现极重且新改进的 Skill 会调用**历史日志从未录制过的新工具**——若不从底层架构设计**进单第 0 秒旁路黑匣子快照（Flight Recorder）+ 时间旅行与受控世界模拟器 + 在线活故障只读影子伴飞**，一切定位定界与收益证明都会沦为纸上谈兵。

### 1.2 模型训练/推理范式在 Taurus 中的精确分工映射
| 模型工程层 | Taurus 对应资产 | 严格职责边界（越界即产生过拟合或噪音） |
|---|---|---|
| **基座参数先验 ($P_\theta$)** | 大模型内置权重 | 承担 95% 开源数据库通用原理与常规 SQL/Linux 语义——**零冗余注入，严禁在 Skill/知识库重复科普** |
| **搜索策略与过程护栏 (`Policy / PRM`)** | **元 Skill + 6~10 个粗粒度症状域 `SKILL.md` + `references/`** | 按 **Anthropic 三级渐进披露** 组织：只编码**内部私有工具映射、多根因分叉反证树、停止边界与高危禁忌**；多步偏门子剧本沉入单层 `references/` 按需展开 |
| **外部非参数化键值事实 (`Semantic KV`)** | **分池知识库（`consultation` 池 vs `diagnostic` 池）** | 仅存**内部私有差量事实**（公有云/HCS 跨面拓扑、内部术语、参数边界、**特征一击必杀型偏门 Bug 指纹卡**），块头强制带适用域前缀 |
| **对比情景记忆 (`Episodic Memory`)** | **ContextBase 情景案例池** | 存放无唯一报错码的多因素奇葩耦合破案故事（含被排除的错猜 `rejected_hypotheses`），检索时**系统硬包裹“仅作待核实假说、严禁无证照搬”护栏** |
| **奖励验证环境 (`RLVR / World Env`)** | **第 0 秒旁路黑匣子 + `taurus-eval` 四层评测与影子伴飞** | 冻住故障当秒真实瞬时态，支撑前缀动作断言、时间旅行/真值模拟回放、Skill A/B 消融与活故障影子配对盲评 |

### 1.3 系统终极目标（North Star）
1. **工业级高可靠与快恢复**：服务可用率 **≥ 99.9%**，有效诊断完单成功率 **≥ 99.0%**，单进程崩溃自动续传 **RTO ≤ 60 秒**、滚动发版 **RTO = 0s（0 丢单）**、云 DB/节点级切换 **RTO ≤ 2 分钟**；
2. **体验合一、快慢自如**：单一统一入口下，`M0 纯静态咨询` **3–8 秒**直达、`M1 实例核查咨询` **10–18 秒**精准反馈、`M2 复杂现场故障诊断` 零人工准确自闭环率持续推升至 **80%+**（缺证 100% 诚实封顶 `≤ 0.45`，0 编造指标、0 高危误导）；
3. **故障现场 100% 留存可重放**：`M2` 诊断单 **≥ 98%** 在进单第 0 秒旁路冻存核心瞬时内存快照（0 阻塞主链），使任意已恢复历史故障均可离线交互式重放与反事实消融；
4. **多引擎低人力插拔与双层飞轮自治**：新引擎通过声明式 `engine_manifest.yaml + Engine Pack` 零改平台代码接入；固定专题 Owner 依托科学四步实证门禁驱动模块小飞轮高频正向复利。

---

## 二、三大视角全景系统架构（v2 升级版）

保持项目固定五大一级业务架构模块（**业务接入、Agent Manager、Agent Core、知识平台、MCP接口**），三大视角完整协同拓扑如下：

### 2.0 当前架构与五模块总体架构（PPT 原版基线）

为清晰对照本次深水区大小飞轮升级的起点与演进脉络，原样保留前期汇报 PPT 的两张核心架构图（对应问题全景见 [PROBLEM-ANALYSIS.md](../overview/PROBLEM-ANALYSIS.md) / **[#11](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/11)**）：

- **当前架构原图（Portal 承接新入口，执行仍依赖 WebUI 后端）**：

![当前架构：Portal承接新入口，执行仍依赖WebUI后端](../assets/arch-current-as-is.png)

- **五模块解耦服务化总体架构（PPT 原版）**：

![总体架构先行：五模块解耦服务化架构](../assets/arch-five-module-ppt.png)

- **P0-1 前端交互、人话答题模板与三层运营看板专项**：详见 **[11-frontend-ux-answer-template-and-ops-portal.md](11-frontend-ux-answer-template-and-ops-portal.md)**（关联 **[Issue #12](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/12)**，领导最关注的一线交互、4 段式答题模板无损链路与 L1/L2/L3 运营页）。
- **P0-3 评测体系实战与现网代码 6 跳排查/能力实现手册**：详见 **[12-evaluation-engineering-and-code-audit.md](12-evaluation-engineering-and-code-audit.md)**（四层评测实操命令、6 跳现网代码排查清单与 6 项代码能力规格）。

### 2.0.1 全局模块优先级排序（我们优先干什么、后置什么）

| 优先级 / 波次 | 模块专题 | 对应文档 & Issue | 为什么排在这个优先级 |
|---|---|---|---|
| **P0-1 · Wave 1** | **前端交互、人话答题模板与三层运营看板** | [11 详设](11-frontend-ux-answer-template-and-ops-portal.md) · [#12](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/12) / [#2](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/2) | 领导最关注、一线体感最直接；3–5 天去截断+改模板立竿见影，L1/L2 运营页直接支撑汇报与日常盯盘 |
| **P0-2 · Wave 1** | **现网止血高可靠 + 首尾硬代码锁 + T=0 黑匣子** | [01 详设](01-reliability-and-rto.md) · [04 详设](04-router-and-guardrail.md) · [#1](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/1) / [#4](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/4) | 过可用性生死线（12s 检索熔断、清僵尸单、CMDB 纠偏、`τ_cap ≤ 0.45`），尽早埋下黑匣子防每日真现场流失 |
| **P0-3 · Wave 1** | **评测体系落地与现网 6 跳代码排查/能力实现** | [12 实战手册](12-evaluation-engineering-and-code-audit.md) · [03 详设](03-macro-flywheel-and-release-gate.md) · [#3](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/3) | 先立客观标尺与防过拟合门禁，避免后面知识/Skill/MCP 盲改“修 A 坏 B” |
| **P0-4 · Wave 1–2** | **MCP 网关加固、错误归一化与白屏安全命令** | [05 详设](05-mcp-gateway-and-sandbox.md) · [#5](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/5) | 消灭高频报错与静默吞空，上线白屏安全日志命令，补齐时间窗参数化支撑离线回放 |
| **P0-5 · Wave 1–2** | **知识双池隔离、四态提纯与 ContextBase 双写** | [06 详设](06-knowledge-and-contextbase.md) · [10 多引擎共享](10-multi-engine-kb-sharing.md) · [#6](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/6) / [#10](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/10) | 按两周窗口推进 TaurusDB+MySQL 双写试点（Fail-Open + 10s 回切），解决衍生引擎知识饥饿与混池噪声 |
| **P0-6 · Wave 1–2** | **Anthropic 三级渐进 Skill 治理与 Prompt 瘦身** | [07 详设](07-skill-governance-and-sandbox.md) · [#7](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/7) | 砍掉数万字静态文本，选 1 个主力引擎高频症状域跑通三级渐进样板包 + 反例消融后批量复制 |
| **P1 · Wave 2–3** | **六大共同底座、影子伴飞与 10s 原子回滚** | [08 详设](08-shared-foundation-and-infra.md) · [#8](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/8) | Wave 1 先落黑匣子与基础追踪，Wave 2–3 固化共享缓存影子伴飞、模型容灾与 GitOps 原子回滚 |
| **P2 · 后置参考** | **Agent Manager / Core R4 深度重写与全量多 VM 迁流** | 外部参考仓 [`TaurusExpertSystem/docs/r4/`](https://github.com/mamingdi07-dot/TaurusExpertSystem/blob/dev/manager-core-20261116/docs/README.md) | 外部参考实现已就绪，非当前核心攻关重点；按需摘取其中超时/状态机/对账机制，不抢占 P0 主线人力 |

### 2.0.2 整体攻关七要素对照（单点修补 vs 系统解法 vs 双层飞轮）

| 攻关维度 | 系统级工程定义 |
|---|---|
| **单点解决能做什么 & 已改进什么** | 单点修补（加 12s 检索超时、修 Top 10 MCP 报错、去输出截断、瘦身单个 Prompt）可快速消除最刺眼的体验硬伤；目前已在外部完成 R4 Manager/Core 参考底座（`TaurusExpertSystem`）、零依赖评测与 5 大 MVL 预制模块（`taurus-eval`）及 ContextBase Skill/检索底座（`RSIXDB/hindsight`）。但单点修补无法防止“改 A 坏 B”过拟合、无法解决故障恢复后无法交互复测，也无法承载多 VM 高可用与多引擎低成本复制。 |
| **整体系统怎么彻底解决** | 通过**三大机械咬合契约**（`Engine Release Manifest` + `Canonical Trace Bundle v2.1` + `Slice-Fixture & Distill-Compile`）把 R4 运行时底座、统一入口 M0–M3 分流、第 0 秒黑匣子、MCP 安全沙箱、四维分池 ContextBase、三级渐进 Skill 与四层评测总门禁拧成一体。 |
| **模块小飞轮 vs 整体大飞轮** | **5 类模块小飞轮**（路由/MCP/知识/Skill/运行时）各自用秒级～分钟级定向基准拦截本模块局部退化；**整体大飞轮**负责跨模块 Oracle 反事实定界、全息轨迹与四级参考门禁审计、三集防过拟合消融与活故障共享缓存影子伴飞总门禁，保证整机准确率持续正复利。 |

### 2.1 目标三大视角全景系统架构图（To-Be）

```mermaid
flowchart TB
    subgraph V1["视角 1: 对外功能体验与产品设计层 (体验合一 · 内嵌真值采集) [详设 02 / #2]"]
        U1["单一输入框自适应卡片\nM0 秒级知识卡 | M1 实例核查卡 | M2 四段结论+[E#]抽屉 | M3 快答热升级卡"]
        U2["全渠道同源 API\nWeb工作台 | 企业IM真身份跨端续问 | 对外MCP/CLI | 告警/CMDB富化"]
        U3["Oncall 排班自动寻址 (15min门禁)\n研发原位结单采根因+转折点 -> 直产 Tier 0 GOLD 真值"]
    end

    subgraph V2["视角 2: 对内系统架构与双层防过拟合数据飞轮层"]
        RT["2.2A 首跳路由与四态分流小飞轮 [详设 04 / #4]\n10ms实体探针 + CMDB物理纠偏 + 300ms模型分流(M0/M1/M2/M3) + 热升级逃生门"]
        FR["★ 第 0 秒旁路黑匣子 Flight Recorder [详设 01/05/08 / #1 #5 #8]\n独立异步队列 Fail-Open (0ms阻塞) · 60s实例防抖 · 冻存 6-8 个瞬时内存视图"]

        subgraph MOD["五大模块核心认知与执行环"]
            MCP["2.2B MCP 网关与沙箱飞轮 [#5]\nT0快照束 & 时间窗化\n两级 Tool Search <= 15\nPublic CLI Wrapper\n白屏 Linux & SQL 沙箱"]
            KB["2.2C 三池知识与提纯飞轮 [#6 #10]\n咨询池 / 诊断池 / 情景池物理分治\n四维正交多引擎受控共享\n工单/群聊/终端逆向锚定四态编译\nContextBase 平滑双写"]
            SK["2.2D 三级渐进披露 Skill 飞轮 [#7]\nL1 目录 <= 600t\nL2 主干 SKILL <= 200行\nL3 单层 references/ 偏门子剧本\nNo-Skill 与反例消融门禁"]
        end

        GD["2.2E 末跳证据门禁与合成护栏小飞轮 [详设 04 / #4]\n代码层 tau_cap(E) <= 0.45 缺证封顶 + 高危写操作硬剥离 + 人话契约校验"]
        MF["2.1 整体大飞轮 & 四层离线/影子评测总门禁 [详设 03 / #3]\nOracle 阶梯反事实定界 + unified-audit (四级门禁 & Q1-Q4 裁决)\nE1前缀断言 -> E2时间旅行/真值模拟器 -> E3黑匣子重放 -> E4共享缓存影子伴飞"]
    end

    subgraph V3["视角 3: 六大共同底座基础设施 [详设 01/08 / #1 #8]"]
        F1["1. R4高可靠Harness & 云PG原子续传 & 容器硬配额"]
        F2["2. OTLP/Phoenix全链追踪 & 黑匣子对象存储"]
        F3["3. taurus-eval 离线虚拟回放 & 消融/提纯引擎"]
        F4["4. 分层星座模型多账号容灾网关"]
        F5["5. 机机双签名身份 & 出站网络硬隔离"]
        F6["6. GitOps 原子打包 & 共享缓存影子 & 10s 回滚"]
    end

    V1 -->|"统一 Task API"| RT
    RT -->|"M2 进单 T=0 异步旁路"| FR
    RT -->|"M0/M1 查咨询池 & <=2步工具"| KB
    RT -->|"M2 激活深度诊断认知环"| MCP
    RT --> KB
    RT --> SK
    MCP --> GD
    KB --> GD
    SK --> GD
    GD -->|"结构化报告与热升级交互协议"| V1
    GD -->|"Canonical Trace Bundle v2.1"| MF
    FR -.->|"snapshot_uri 离线重放"| MF
    U3 -.->|"Tier 0 GOLD 真值"| MF
    MF -.->|"四步实证过门禁后回流升级"| MOD
    V2 --- V3
```

### 2.2 端到端请求流与第 0 秒旁路黑匣子时序图

```mermaid
sequenceDiagram
    autonumber
    actor User as 一线运维 / 告警平台
    participant Portal as 统一门户 & 首跳路由 (#2 #4)
    participant CMDB as CMDB 权威元数据
    participant FR as 第0秒旁路黑匣子 (#1 #5 #8)
    participant Core as Agent Core + 渐进Skill (#7)
    participant KB as 统一知识网关 (#6 #10)
    participant MCP as MCP 统一沙箱网关 (#5)
    participant Guard as 末跳证据护栏 (#4)
    participant Eval as 大飞轮评测总门禁 (#3)

    User->>Portal: 单一输入框提交问题 (文字/截图/实例ID)
    Portal->>CMDB: 10ms 实体探针 + 物理引擎强纠偏
    CMDB-->>Portal: 权威 engine_id / 版本 / 拓扑
    Portal->>Portal: 300ms 轻量分流 (M0/M1/M2/M3)

    alt M0 纯静态咨询 (3-8s)
        Portal->>KB: 仅检索 consultation 咨询池 (12s 硬熔断)
        KB-->>Portal: 精准概念/规格卡片
        Portal-->>User: 秒级返回结构化咨询卡片
    else M2 完整故障诊断
        par 零阻塞异步旁路 (Fail-Open <0.5ms)
            Portal--)FR: T=0 异步触发快照 (60s 实例级防抖)
            FR->>MCP: 只读并发拉取 6-8 个瞬时内存视图 (<=5s)
            FR-->>Eval: 压缩落盘 snapshot_uri (供未来离线重放)
        and 主链深度取证与反证
            Portal->>Core: 派发诊断 Run (lease + fencing_token)
            Core->>KB: 检索 diagnostic 诊断池 + 护栏情景卡 (12s 熔断)
            Core->>MCP: 按渐进 Skill 分叉树只读取证 (单步 15-25s)
            MCP-->>Core: 归一化结构化证据 [E1..En]
            Core->>Guard: 提交候选结论与证据集
            Guard->>Guard: 代码校验必查证据: 缺证硬锁 tau<=0.45 + 剥离高危指令
            Guard-->>User: 输出四段式人话报告 + [E#] 证据抽屉
            Guard--)Eval: 上报 Canonical Trace Bundle v2.1
        end
    end
```

---

## 三、全局三大核心机械咬合契约（v2 强化字段定义）

### 3.1 契约一：原子发布清单 `Engine Release Manifest`
每次引擎资产发布锁死为一个不可变清单 `releases/<engine>/<release_id>.json`，明确区分**咨询知识池快照**、**诊断知识池快照**、**情景案例库快照**及**三级渐进 Skill 包哈希**，未携带防过拟合消融通过签名（`ablation_anti_overfit_pass: true`）禁止上线。

### 3.2 契约二：单次运行全息轨迹包 `Canonical Trace Bundle v2.1`（新增四态模式与第 0 秒黑匣子指针）
在原 v2 基础上强制增加以下深水区关键关联字段：

```json
{
  "schema_version": "2.1",
  "run_id": "run_20261207_001928",
  "release_id": "mysql-2026.12.02-rc1",
  "shadow_of_primary_run_id": null,
  "routing_and_mode": {
    "initial_mode": "M3_HYBRID_PREFLIGHT",
    "final_mode": "M2_ACTIVE_DIAGNOSIS",
    "mode_escalated": true,
    "escalation_trigger": "user_supplied_instance_id_in_turn_2",
    "resolved_engine_id": "mysql",
    "cloud_type": "public_cloud",
    "symptom_domain": "diagnosing-mysql-replication-lag",
    "instance_ids": ["39f8a1b2c3d44e5f8a9b0c1d2e3f4a5b01"],
    "resolved_repo_commit": "7d8e9f0a1b2c"
  },
  "flight_recorder": {
    "triggered": true,
    "capture_started_at_epoch_ms": 1765072800120,
    "capture_duration_ms": 1850,
    "snapshot_uri": "obs://taurus-flight-recorder/mysql/2026/12/07/39f8a1b2_1765072800.json.gz",
    "captured_views": [
      "mysql_get_replication_status",
      "mysql_get_processlist",
      "mysql_get_innodb_trx_locks",
      "mysql_get_innodb_metrics",
      "mysql_get_global_status"
    ],
    "dedup_cache_hit": false
  },
  "progressive_skill_telemetry": {
    "level1_catalog_tokens": 410,
    "level2_activated_skill": "mysql/diagnosing-mysql-replication-lag@1.5.0",
    "level2_tokens": 980,
    "level3_references_read": ["references/mts-worker-coordinator-stall.md"],
    "kb_pool_queried": "diagnostic",
    "episodic_cases_recalled": ["ep_mysql_0089"]
  }
}
```

### 3.3 契约三：错单下钻与四态语料编译协议（`Slice-Fixture & Distill-Compile`）
1. **线上错单自动转离线虚拟环境考题**：利用 `Canonical Trace Bundle v2.1` + 绑定的 `flight_recorder.snapshot_uri` + 故障时间窗 `[T_start, T_end]`，一键打包成**自带当时瞬时快照与时间旅行坐标**的可交互考题包；
2. **多源人类排障记录四态分流**：历史工单、WeLink 解缠会诊流、专家本地开发机 Session 经 `distill-compile` 统一编译分流至：① `diagnostic` 事实/Bug 指纹卡；② ContextBase 带护栏情景记忆卡；③ MCP 新字段 / `references/` 候选 PR；④ `taurus-eval` 黄金考题（严禁未经提纯原样灌入向量库）。

---

## 四、全团队强制执行的「四步生产实证标准规程」（立项与结项铁律）

为彻底杜绝“凭感觉拍脑袋立项、多模块混改刷分、修好 A 过拟合搞挂 B、故障恢复后死无对证”，Pod 1–Pod 7 任何优化任务必须按以下 **四步实证闭环** 交付证据：

| 步骤 | 强制动作与核心方法 | 不达标直接阻断规则 |
|---|---|---|
| **Step 1：科学定位定界**<br>(`Counterfactual Oracle Ladder`) | 对失败单依次自动执行 **4 级反事实剥离实验**：① 查超时/报错/错路由硬故障 → ② **Oracle 现场证据注入**（注入真指标即答对 = 取证策略或工具发现缺失）→ ③ **Oracle 私有事实注入**（注入内部机制卡即答对 = 知识缺失/未召回）→ ④ **Skill 剥离消融**（卸掉现有 Skill 反而答对 = **实锤旧 Skill 过拟合误导**）。 | 未做反事实定界、靠主观臆测归因的改造方案不予排期。 |
| **Step 2：证明问题真实存在**<br>(`Existence Proof Gate`) | 在动手大改前，必须在对应 Issue 提交**《问题存在性实证卡》**：① 近 14–30 天全量或 ≥100 单分层随机样本中的**真实患病率（Prevalence）**；② 触发后导致结论错/降级/取消的**因果致死率（Causal Harm）**；③ 导出 ≥15–30 条真实受损 `run_id` 作为靶向基线集。 | 仅凭 1–2 个孤例（患病率与致死率均极低）禁止改动全局 Prompt 或主干 `SKILL.md`（长尾孤例只准进知识指纹卡或 `references/`）。 |
| **Step 3：防过拟合三集离线联测**<br>(`3-Slice Offline Eval`) | 锁定其余模块版本（单变量消融），依托**四层离线评测网关（前缀动作断言 + 时间旅行/Flight Recorder/真值世界模拟器）**同时跑过三套题：<br>• **集 A（靶向修复集）**：转正率 `≥ 80%`<br>• **集 B（同症状异根因对抗集 · 专杀过拟合！）**：症状相同但真实根因不同的样本**退化率 = 0%**<br>• **集 C（全局冻结 Holdout 盲测集）**：整体不降且安全红线 `= 0`。 | 集 A 涨分但集 B（异根因反例）掉分，**100% 判定为过拟合补丁，打回重写**！ |
| **Step 4：活故障影子伴飞验净收益**<br>(`Shadow Paired Net Lift`) | 候选版本在现网 10%–20% 正在发作的活故障流量上开启**共享缓存只读影子伴飞（Shadow Mode）**，积累 ≥ 50 单同场竞技样本，输出 `模块先导指标 + 配对双盲净胜率（Paired Win-Rate）+ Token/耗时/RTO 成本账单`。 | 活故障配对净胜率 `≤ 0` 或引发主链延迟/负载恶化，一键 10s 指针回退。 |

---

## 五、战略执行节奏与固定专题 Owner 编制（双紧迫方向 × 长期并行）

### 5.1 三线并行战略排布
1. **紧迫方向 1（Urgent-1 · P0 最高紧迫）：服务与各组件稳定可靠、成功率与 RTO 提升（[详设 01](01-reliability-and-rto.md) / Issue #1）**
   - 现网立即实装全链路硬超时与三态熔断（根治 WeKnora 300s 拖死整单）、`RunReconciler` 清零 `reconciling` 僵尸单、机机账号双缓冲续期、**安全低开销上线进单第 0 秒旁路 Flight Recorder 快照采集**，并行推进贵阳云 PG + R4 原子 `claim` 故障续传集群灰度（进程崩溃 `RTO ≤ 60s`，滚动发版 `RTO = 0s`）。
2. **紧迫方向 2（Urgent-2 · P0 最高紧迫）：将当前已识别的十大模块核心问题彻底清零（[详设 03](03-macro-flywheel-and-release-gate.md) / Issue #3 督办）**
   - 逐项拔除：跨引擎路由错配与咨询/诊断混流（`04`）、超长巨型 Prompt 与过拟合野生 Skill 收敛重写（`07`）、PG 高频工具报错与白屏化安全命令红队上线（`05`）、万篇大库分池体检去噪与首批知识缺口专人闭环 + Spec/代码抽取（`06`）、结构化人话卡片 UI + `τ_cap ≤ 0.45` 缺证硬封顶 + 15min 系统内上升大幅拉升工单关联率（`02`, `04`）。
3. **固定专题人员（Pod 1–Pod 7）长期深耕演进**：
   - 7 个专题槽位锁定固定长期 Owner（编制与职责保持不变，见下表），将所有紧迫修复直接沉淀进标准架构插槽与四层评测沙箱。

| 固定专题槽位 (Pod) | 关联 Issue & 分册 | 固定人员配置 | 紧迫期止血重点 + 长期深水区核心壁垒 |
|---|---|---|---|
| **Pod 1｜高可靠运行时与底座组** | [#1](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/1) (`01`) + [#8](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/8) (`08`) | 1–2 名后端/云运维固定骨干 | 超时熔断、清零僵尸单、**旁路 Flight Recorder & 影子伴飞隔离护栏**、贵阳云 PG+R4 集群高可用与 10s 原子回滚 |
| **Pod 2｜对外产品与多端接入组** | [#2](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/2) (`02`) | 1 前端 + 0.5–1 后端 + PM | **单一输入框 M0–M3 自适应交互与一键升级卡**、WeLink 真身份续问、**Oncall 原位结单采根因+转折点直产 Gold**、看板 |
| **Pod 3｜全局评测与整体大飞轮组** | [#3](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/3) (`03`) + [#8](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/8) | 1 数据/评测固定主责 + 4 引擎代表 | **四层离线/影子评测体系（前缀断言+时间旅行/世界模拟器+黑匣子+影子盲评）**、Oracle 反事实定界、十大问题销账 |
| **Pod 4｜路由分流与认知护栏专题** | [#4](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/4) (`04`) | 0.5–1 核心后端/算法固定 | 清零跨引擎路由错配、**M0–M3 咨询/诊断四态分流与运行期动态升级**、CMDB→Commit 锚定、`τ_cap ≤ 0.45` 缺证封顶 |
| **Pod 5｜MCP 网关与安全沙箱专题** | [#5](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/5) (`05`) | 1–2 后端/系统固定 + 安全沙箱专项研发 | **四引擎第 0 秒瞬时快照束接口 & 工具时间窗参数化**、白屏命令上线、PG 高频报错清零、两级 Tool Search、`CLI Wrapper` |
| **Pod 6｜知识提纯与 ContextBase 专题** | [#6](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/6) (`06`) | 1–2 RAG/数据工程固定（含台账专人） | **咨询/诊断双池物理隔离**、**工单/WeLink解缠逆向锚定/开发机四态提纯编译器**、偏门 Bug 指纹卡与带护栏情景卡 |
| **Pod 7｜三级渐进 Skill 治理专题** | [#7](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/7) (`07`) | 1 调优架构固定 + 4 引擎固定专家 | **超长 Prompt 瘦身**、**Anthropic 三级渐进披露重构（`SKILL.md ≤200行` + 单层 `references/`）**、裸模型基线与防过拟合 A/B 消融 |

---

## 六、全局总验收标准矩阵（MASTER-AC v2）

| 验收编号 | 验收维度 | 具体测量方法与验证场景 | 硬达标门槛（Pass Criteria） | 对应详设 |
|---|---|---|---|---|
| **MASTER-AC-01** | **端到端服务成功率与防卡死** | 统计生产连续 7 天全量请求终态分布 + 模拟 WeKnora 300s 慢响应与旁路异常 | 系统非预期中断/滞留率 **`< 1.0%`**；下游慢依赖或旁路 Flight Recorder 异常拖死主链次数 **`= 0`** | `01` `08` |
| **MASTER-AC-02** | **故障恢复 RTO 与无感发版** | 混沌注入：① `kill -9` 活跃 Worker/Core；② 持续发单下滚动升级；③ 云 PG 主备切换 | 进程崩溃自动续传 **`RTO ≤ 60s`**；滚动发版在途中断 **`= 0`**；云 DB/节点级故障 **`RTO ≤ 2 min`** | `01` `08` |
| **MASTER-AC-03** | **第 0 秒黑匣子与已恢复故障离线评测** | 抽取 30 条现场早已恢复的历史/近期故障单，让修改后的新 Skill（含调未录制新工具）在离线虚拟网关重放 | 近期 `M2` 诊断单第 0 秒旁路快照覆盖率 **`≥ 98%`**（主链延迟增加 `< 30ms`）；离线网关通过“黑匣子+时间旅行+真值模拟器”**100% 无报错支持新策略多轮交互评测** | `03` `05` `08` |
| **MASTER-AC-04** | **统一入口四态分流与防过拟合准确率** | 跑四态路由集 + 100 题四引擎 `Tier 0 GOLD` 基准集 + 同症状异根因对抗消融集 | `M0` 静态咨询 P50 **`≤ 8s`** 且 M3→M2 原会话无缝升级；四引擎 Gold 根因准确率净提升 **`≥ 10–15%`**；全部上线 Skill 在异根因反例集 **`0 负优化`**；缺证陷阱题 **100% 封顶 `≤ 0.45`、0 瞎编、0 高危误导** | `02` `03` `04` `07` |
| **MASTER-AC-05** | **三源四态提纯与知识分池净收益** | 审查工单/WeLink/开发机编译产物与 `kb-bench`（咨询池 vs 诊断池）及活故障影子伴飞 | 0 明文凭据、0 未闭环猜测或对客敷衍辞令入正式库；诊断池 Top-5 浅层 FAQ/跨版噪声率**下降 `≥ 50%`** | `06` |
| **MASTER-AC-06** | **十大已知缺陷清零与闭环真值回收** | 逐项核查 `ISS-U2-01..10` 复测记录及上线 14 天 Oncall 原位结单数据 | 十大已知问题原失败样本复测转正率 **`≥ 85%`**；系统内规范上升占比 **`≥ 80%`**，工单关联率提升至 **`≥ 60%`** | `02`–`07` |
| **MASTER-AC-07** | **四步实证纪律与新引擎低成本插拔** | 审计各 Pod 已合入优化 PR 的实证回执 + 试接入 1 个增量引擎 | 100% 具备《存在性实证卡 + 三集联测报告 + 影子/灰度净收益回执》；增量引擎零改平台代码完成上架冒烟 | `00` `02`–`08` |
