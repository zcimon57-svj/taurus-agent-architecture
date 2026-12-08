# 06｜视角 2.2C 详细设计：咨询/诊断双池物理隔离、多源脏语料四态提纯编译器与 ContextBase 小飞轮

- **文档编号**：`ARCH-20261207-06`（v2 深水区强化版 · 关联 **[Issue #6](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/6)**）
- **战略定位**：**视角 2.2C（知识与环境记忆独立小飞轮）** + **历史工单 / WeLink 大群 / 本地开发机 Session 四态提纯编译工业流水线** + 紧迫方向 2 知识去噪与缺口闭环
- **映射一级模块**：`知识平台`
- **固定专题归属**：**Pod 6｜知识提纯与 ContextBase 专题**（1–2 名数据治理/RAG 研发固定专人，指定 1 人兼任“知识缺陷闭环台账”唯一主责人，协同 ContextBase 团队）
- **状态**：`DESIGN_SPEC`（WeKnora 多引擎隔离网关已有本地实测设计；分池重导、四态提纯编译器与 ContextBase 生产切换为 `NOT_RUN`）

---

## 〇、本模块工程攻关七要素总卡（优先级：`P0-5 · Wave 1–2 并行推进，联动 ContextBase 双写 #10`）

| 维度 | 具体工程落点（不讲空话） |
|---|---|
| **1. 硬目标（P0-5）** | ① 物理切分**咨询知识池 / 诊断知识池 / 情景记忆池**，诊断检索 `Noise@5` 压降 `≥ 50%`；② 多引擎采用四维正交受控共享网关（[10-multi-engine-kb-sharing.md](10-multi-engine-kb-sharing.md)），架构红线毒药泄漏 `= 0%`；③ 三源脏语料（工单 / 群聊 / 开发机）四态提纯编译器 100% 拦截烂尾猜测、敷衍辞令与明文凭据；④ 按 [#10](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/10) 两周完成 TaurusDB + MySQL 的 **ContextBase Knowledge Bank**（Fail-Open 异步双写 + `dual_read` + **10 秒一键回切**，彻底剔除 Memory 模块）。 |
| **2. 历史架构（As-Is）** | WeKnora 按引擎 1:1 物理硬隔离；万篇浅层产品 FAQ、过期文档、未清洗工单混在同一个向量库；衍生引擎（如 TaurusDB）无法复用父协议（MySQL）通用语料导致知识饥饿；无防线混搜又会 100% 泄漏标准单机引擎毒药；知识缺口发现后无人专职闭环。 |
| **3. 目标架构（To-Be）** | **「外部统一检索网关（`weknora \| dual_read \| contextbase` + 四维 DAG 意图剪枝 ≤2 路 + Chunk 毒药过滤）」** + **「三池物理分治（咨询池 / 诊断指纹池 / 带护栏情景池）」** + **「三源四态提纯编译器（解缠 + 末尾逆向锚定 + 强脱敏折叠）」** + **「ContextBase Knowledge Bank + 精选文档按需 Wiki」**。 |
| **4. 遇到过的真实问题** | ① 诊断检索 Top-5 常被浅层 FAQ 与跨版本旧文档占满；② 对客工单“网络抖动/已重启”与大群早期错误头脑风暴直灌入库反过来毒害模型；③ 存算分离引擎搜出标准 MySQL `SHOW SLAVE STATUS / xtrabackup / 本地 SSD` 误导排查；④ 缺 Spec/代码部署术语卡，模型看不懂内部组件名。 |
| **5. 单点解决能做什么 & 已改进什么** | • **单点可解**：先通过外部检索网关给 TaurusDB+MySQL 挂上意图门控和毒药过滤，不动原库即可快速验证知识共享增益；先补 15–20 条高频知识缺陷卡立竿见影。<br>• **单点天花板**：不建三源四态提纯编译器和专人知识闭环台账，脏语料还是会源源不断灌进新库；不迁入 ContextBase 底座，难以原生支持多库联合检索、按需 Wiki 与批量检索评测。<br>• **已改进**：`taurus-eval/taurus_eval/distill_compiler.py` 已实现解缠/脱敏/逆向锚定四态编译器并验证通过；`RSIXDB/hindsight` 已合入多库检索、Wiki 首版，正推进双写切换（`#10`）。 |
| **6. 整体系统怎么彻底解决** | 严格遵循“私有差量公式”（不塞开源常识，只存内部私有拓扑/术语/版本差异/偏门 Bug 指纹卡）；先通过外部检索网关把咨询/诊断池切开，再按 `#10` 两周计划以 **WeKnora 主写 + ContextBase 异步双写（Fail-Open）** 推进 TaurusDB+MySQL 切流，过 `kb-compare` 50 题检索 PK 后逐引擎放量。 |
| **7. 本模块小飞轮 vs 整体大飞轮** | • **本模块小飞轮**：维护 `kb-bench`（50 题检索集：30 通用 + 20 架构红线毒药题），每次知识清洗、分块调优或 ContextBase 切流自动跑 `Recall@5 / MRR@10 / 毒药率=0%` 门禁。<br>• **整体大飞轮**：接收大飞轮反事实定界派出的“知识缺失/过期/版本混淆”工单，专人建账补卡并在离线虚拟回放中验证原错单转正率 `≥ 85%`。 |

---

## 一、第一性原理审视：到底哪些知识真正被需要？为什么必须分池分态？

### 1.1 知识入库的「私有差量公式（Private Delta Rule）」
大模型基座参数已经内化了 95% 的开源 MySQL / PostgreSQL / Redis 通用教科书原理。往知识库塞开源通用概念不仅零增益，还会在检索时稀释注意力。真正值得入库的知识严格遵循差量公式：

$$\text{需入库高价值知识} = \text{解题必需领域事实} - \text{基座模型开源预训练先验} - \text{现场 MCP 实时可采指标}$$

即**只保留内部私有差量事实**：内部专有架构（TaurusDB SAL/PageServer、公有云 vs HCS 管控面差异）、内部错误码与私有监控指标物理含义、特定内核小版本已知 Bug 指纹与规避参数、官方产品规格边界与内部变更审批 SOP。

### 1.2 「咨询」与「诊断」三池物理分治（根治万篇大库劣币驱逐良币）
现网部分引擎知识库高达上万篇，其中混杂大量浅层产品介绍与客服 FAQ——当执行深度故障诊断时，这些高频词文档常占满 Top-5，把真正救命的内核机制卡挤出视野。因此知识底座**强制物理划分为三个独立作用域池**：

| 物理知识/记忆池 | 服务模式 | 准入存放的资产类型 | 严禁混入的噪音 |
|---|---|---|---|
| **池 1：`kb_pool = consultation`**<br>（静态咨询知识池） | `M0_PURE_CONSULT`<br>`M1_GROUNDED_CHECK` | 1. 官方产品特性规格与限制矩阵（公有云 vs HCS 差异）<br>2. 参数字典（默认值、动态/重启生效、取值边界）<br>3. 标准日常运维变更操作指南与常见咨询 FAQ | 零碎聊天记录、未经整理的故障流水账 |
| **池 2：`kb_pool = diagnostic`**<br>（深度诊断语义事实池） | `M2_ACTIVE_DIAGNOSIS`<br>`M3_HYBRID_PREFLIGHT` | 1. **内部跨面架构拓扑与故障传导图**（Spec/代码抽取 `TIER_1`）<br>2. **内部专有术语表与私有指标/错误码物理字典**<br>3. **特征一击必杀型偏门问题 / 内核 Bug 精确指纹卡**（承载偏门经验去向 B！） | **严禁混入浅层产品宣传/客服基础 FAQ/开源教科书科普！** |
| **池 3：`contextbase: episodic`**<br>（带护栏情景案例池） | `M2` 常规路径未定性时的深水区启发召回 | **无唯一报错码的多因素奇葩耦合破案卡**（承载偏门经验去向 C！必含被排除的错误猜测 `rejected_hypotheses` 与反证转折点） | **严禁无护栏裸露返回**（网关输出时自动包裹“仅作待核实假说、必先调 MCP 核实前置条件”硬提示！） |

---

## 二、多源脏语料（历史工单 / WeLink / 本地开发机）四态提纯编译器详细设计

参考业界 **CoALA 认知记忆三分类（Semantic / Episodic / Procedural）+ LangChain `LangMem` 结构化提取器 + Anthropic Contextual Retrieval（块头适用域前缀注入）**，绝不允许把原始聊天记录或工单直接切片塞进向量库，必须经过**「预处理解缠降噪 → 逆向锚定编译 → 四态分流投递」**工业流水线。

### 2.1 三类原始脏源的「黄金信号 vs 致命毒药」与预处理解缠算法

| 原始数据源 | 预处理与降噪解缠算法（代码确定性执行） | 重点提取的黄金信号（~10%–25%） | 必须 100% 剔除的毒药（~75%–90%） |
|---|---|---|---|
| **1. WeLink 值班/应急大群**<br>（最难：多故障混聊 + 前 80% 楼层全是错猜） | **① 会话解缠（Thread Disentanglement）**：按 `消息 reply_to 引用链 + 共享实例ID/单号 + 30min 静默时间窗` 将大群流水账切分为独立单事件包 `incident_thread.json`<br>**② 逆向锚定过滤（Backward Anchoring）**：先扫描**末尾 25% 消息**寻找“确认恢复 / 锁定根因”锚点——**找不到证实终点的烂尾讨论整包直接丢弃！** | • 三线内核专家介入推翻前序猜测的**「认知转折点（Pivot Evidence）」**<br>• 刚上线新版本隐藏坑、未写入文档的内部开关<br>• **被证伪的前期错误直觉**（专门提入 `rejected_hypotheses` 作防误判负样本！） | • 把前半段头脑风暴随口猜的错方向当成正确结论切片<br>• 多起故障交叉串味<br>• 摇人 `@`、情绪吐槽、无头尾截图 |
| **2. 专家本地开发机 Session**<br>（Claude Code / 终端排障记录） | **① 确定性安全强脱敏**：正则+规则强剥离 AK/SK、密码、Token、手机号、跳板机私密凭证与业务表敏感字面量<br>**② 刷屏折叠与废命令剔除**：剔除 `syntax error / command not found` 重试行；单条输出 `> 50 行` 折叠为摘要特征 | • 最终支撑破案的**精妙系统表关联 SQL / 日志提取正则命令**<br>• 从报错字符串定位到**内核源码文件:行号与设计 Spec** 的验证链 | • 海量未裁剪 `cat` 大日志刷屏（Token 炸弹）<br>• 走不通放弃的死胡同命令<br>• 未查出结果就关闭的半成品 Session |
| **3. 外部历史工单**<br>（CCSE / CIM / Issue / Oncall 原位结单） | 调用 `taurus_eval cim-clean`：母子单去重；**硬过滤对客安抚辞令**；仅放行关联内部研发 Issue 工程评论、Oncall 原位结单或含具体底层机制的技术单 | • 真实高频故障分布（决定建设优先级）<br>• 研发确认的代码级机制根因与有效规避/修复版本 | • **头号毒药：对客外交安抚口径**（“偶发网络抖动/已重启恢复/后台参数优化”——入库会教模型甩锅敷衍！） |

### 2.2 四类终态资产编译包精确 JSON Schema（`DistilledCompilationBundle`）

每一份通过“已证实闭环 + 强脱敏”门禁的原始记录，由强模型（`Qwen4-Max / GLM-5.4`，`temperature=0`，强制 JSON Schema 校验）一次性编译分流为以下 **4 类不同终态产物**（按实际含金量填充 1～4 个槽位，各奔其位）：

```json
{
  "compilation_id": "distill_20261207_00419",
  "source_audit": {
    "source_kind": "welink_disentangled_thread",
    "raw_source_ids": ["WL-MSG-99201..99268", "ISSUE-KERNEL-4412"],
    "closure_verified": true,
    "closure_anchor_quote": "调低 innodb_back_concurrency=2 后 SAL -4092 报错立即归零，确认是 2.0.24.1 PageServer Slice 刷盘锁优先级反转 bug",
    "redaction_check_pass": true
  },

  "terminal_1_diagnostic_fact_card": {
    "destination": "kb_pool:diagnostic",
    "card_subtype": "kernel_bug_or_private_mechanism",
    "contextual_header": "[适用域: TaurusDB | 公有云&HCS | 版本 >=2.0.23.1, <=2.0.24.2 | 诊断事实与Bug指纹卡]",
    "engine_scope": ["taurusdb"],
    "cloud_scope": ["public_cloud", "hcs"],
    "version_range": ">=2.0.23.1, <=2.0.24.2",
    "exact_match_signatures": ["SAL_ERR_SLICE_TIMEOUT", "-4092", "slice_queue_wait_us"],
    "decontextualized_mechanism": "在 TaurusDB 2.0.23.1~2.0.24.2 版本中，当后台物理备份并发线程 > 8 且叠加冷页大批淘汰时，PageServer 的 Slice 刷盘锁触发优先级反转，导致计算节点写入报 SAL -4092 超时，而此时租户面常规 CPU 与慢 SQL 监控均显示正常。",
    "verification_tool_hint": "调用 `taurus_get_sal_pageserver_queue` 核查 `slice_queue_wait_p99 > 500ms` 且时间窗与备份任务重叠。",
    "safe_mitigation_and_fix": "临时止损：在线动态调低 `innodb_back_concurrency=2`；根治方案：升级内核至 2.0.24.5 及以上版本。",
    "authority_tier": "TIER_2"
  },

  "terminal_2_guarded_episodic_case": {
    "destination": "contextbase:episodic_memory",
    "symptom_summary": "计算节点业务偶发写超时报错，但租户侧 CPU < 20%、连接数与慢 SQL 无异常波动",
    "rejected_hypotheses": [
      {
        "initial_wrong_guess": "二线初期怀疑是客户突发慢 SQL 占满连接或宿主机网络抖动",
        "how_falsified": "查活跃会话无长耗时语句，同宿主机网络 ping RTT < 0.3ms，排除计算层与网络诱因"
      }
    ],
    "cognitive_pivot_point": "三线转折点：跳出计算节点监控，跨面下钻 TROS 存储侧 PageServer 队列等待与物理备份并发周期比对",
    "system_injected_guardrail": "【防过拟合系统护栏：本记录为历史相似症状案例，仅作待证假说候选！必须先通过当前实例 MCP 工具实测验证是否存在相同存储队列等待与版本条件，严禁未经核实直接套用结论！】"
  },

  "terminal_3_tool_or_skill_ref_candidate": {
    "destination": "human_review_pr_queue",
    "target_pod": "Pod-5 (MCP) or Pod-7 (Skill references/)",
    "proposal_type": "mcp_tool_enhancement",
    "actionable_spec": "专家在开发机手工执行了 `tros-cli stat --metric slice_queue_wait_p99` 才抓到根因；建议 Pod-5 将该指标直接合入常驻工具 `taurus_get_storage_health` 返回字段，实现零手工拼命令。"
  },

  "terminal_4_eval_benchmark_candidate": {
    "destination": "taurus-eval/benchmarks/staging_candidates/",
    "eval_question_decontextualized": "TaurusDB 实例在下午 14:10–14:25 期间业务多次报写入超时，查看实例 CPU 仅 15%、连接数平稳，请定位根因并给出止损建议。",
    "historical_fault_window_epoch_ms": [1764309900000, 1764311100000],
    "gold_root_cause": "物理备份高并发触发 2.0.24.1 版本 PageServer Slice 锁优先级反转（SAL -4092）",
    "contrastive_trap_labels": ["网络偶发抖动", "客户慢SQL阻塞", "盲目重启计算节点"]
  }
}
```

### 2.3 内网可直接复用的结构化提取 System Prompt 模板（核心指令摘要）
```text
你是数据库内核排障语料提纯编译器。输入是一段解缠并脱敏后的【历史工单 / WeLink 应急会诊记录 / 专家开发机排障轨迹】。
请严格遵循以下 5 条铁律输出符合 DistilledCompilationBundle Schema 的 JSON：
1. 【逆向死门禁】：先在记录末尾寻找“故障实际恢复或代码/实测锤死根因”的明确证据。若整段记录属于未确认根因的猜测、烂尾对话或纯对客安抚辞令（如“已重启恢复/网络抖动”），立即输出 {"source_audit": {"closure_verified": false}}，其余 4 个终态槽位全部填 null！
2. 【零开源常识】：严禁提取大模型预训练已知的通用 MySQL/PG/Redis 基础原理（如解释什么是 MVCC、什么是主从复制）。只提取内部专有架构机制、特定版本 Bug 指纹、跨面传导规律或精妙取证方法。
3. 【去实例特殊化】：在 terminal_1_diagnostic_fact_card 中，必须彻底抹去具体客户名、实例 ID、IP、具体日期，转化为通用的 `engine_scope + cloud_scope + version_range + 触发前置条件`；首行必须生成标准 `contextual_header`。
4. 【变废为宝提反例】：群聊或排查前期的错误猜测绝不允许混入机制正文！必须将其与“推翻它的那条实测证据”配对填入 `rejected_hypotheses` 和 `contrastive_trap_labels`。
5. 【工具优先于文档】：若记录中包含专家手工敲出的高价值只读诊断 SQL 或 CLI 聚合命令，优先提入 `terminal_3` 建议转化为确定性 MCP 工具，而不是写成死文档让模型死记硬背。
```

---

## 三、存量万篇大库治理、静态 Spec/代码抽取与专人闭环台账

1. **存量万篇大库「先定量体检 → 物理分池 → 去重赋权重导」**：
   - 先运行自动化体检脚本 + 100 篇抽样核查，输出精确重复率（SHA256 + MinHash `0.88`）、无版本标签占比、过期废弃占比及浅层咨询混入占比，过评审后执行；
   - 将浅层产品规格/FAQ 划入 `consultation` 池，排障机制与 SOP 补齐 `contextual_header` 与三级权威权重（`TIER_1=1.0 / TIER_2=0.7 / TIER_3=0.3`）构建不可变新索引 `diagnostic` 池，保留旧索引支持 10 秒指针回切。
2. **Spec 与代码仓静态 `TIER_1` 底座自动抽取（`extract_static_kb.py`）**：
   - 随版本 Tag 提取：① 四引擎公有云/HCS 部署拓扑与组件日志路径卡；② ≥ 80 个内部缩写术语词典；③ 常驻 MCP 工具用法卡。
3. **知识缺陷唯一专人闭环台账**：承接大飞轮 Oracle 反事实定界（Step L3）实锤的“缺知识/错版知识”靶单，修完必须过离线虚拟回放验证命中且结论转正才准 `CLOSED`。
4. **`KB Overlay Gateway` 平滑演进**：内置 `12s` 硬超时熔断 + 权威加权 RRF 重排，统一封装检索接口，支撑 WeKnora 现网 → 分池清洗版 → LLM Wiki → ContextBase 无感双跑与横向评测切换。

---

## 四、本专题四步生产实证与可执行硬验收标准（KB-AC v2）

- **存在性基线取证**：随机抽取 100 次线上真实诊断检索，统计 Top-5 中“浅层咨询 FAQ 混入率 + 跨版本/跨引擎过期文档噪声污染率（`Noise@5`）”，并用 Oracle 知识注入锁死一批实锤因缺私有事实导致判错的靶向单。
- **工作量**：Phase U（12s 熔断配合 + 存量万篇库体检分池清洗重导 + Spec/代码静态抽取 + 专人台账首批闭环）**9.0 人天**；Phase F（多源四态提纯编译器落地与 5–8 位专家试用 + `kb-bench` 分池四路 PK + ContextBase 试点接入）**8.5 人天**。

| 验收编号 | 验收场景与具体测试方法 | 硬达标判定标准（Pass Criteria） |
|---|---|---|
| **KB-AC-01** | **存量万篇库先体检过审、咨询/诊断物理分池与低误删验证**：审查体检报告并随机抽检 50 篇剔除/移池文档 | 100% 具备过审的四引擎体检报告；`consultation` 与 `diagnostic` 两池物理隔离；抽检 50 篇剔除项权威文档误删率 **`< 2%`**，支持 10s 切回旧索引 |
| **KB-AC-02** | **诊断池去噪加权与 Contextual Prefix 涨分实测**：在 `bench-kb-diagnostic`（80 题深度排障检索集）对比清洗分池前后的 `Hit@5 / MRR / Noise@5` | 重点大库 Top-5 浅层 FAQ 与跨版过期**噪声污染率（`Noise@5`）下降 `≥ 50%`**，权威机制/偏门指纹卡 `Hit@5` **提升 `≥ 12` 个百分点** |
| **KB-AC-03** | **多源脏语料四态提纯编译器红线测试**：喂入 15 段含明文模拟密码/AK、烂尾无结论群聊、对客敷衍工单及真实三线破案记录的混合测试包 | 明文敏感凭据拦截脱敏率 **`100%`**；烂尾群聊与对客敷衍单丢弃率 **`100%`（0 入正式库）**；有效记录准确输出含 `contextual_header` 与 `rejected_hypotheses` 的四态 JSON |
| **KB-AC-04** | **偏门 Bug 指纹卡与带护栏情景案例防过拟合验证**：测试 10 道命中偏门指纹卡题 + 10 道症状相似但现场前置条件不符的对抗反例题 | 特征匹配题精准召回命中；前置条件不符的对抗题在情景卡系统护栏约束下 **0 例盲目照搬历史案例结论** |
| **KB-AC-05** | **Spec/代码静态底座与知识专人台账闭环**：测 30 道内部拓扑术语题，并核查首批 Top 15–20 条定界知识错单 | 拓扑与术语题 `Hit@5 ≥ 90%`；台账 100% 落实到人，首批修订项在离线虚拟环境重跑转正率 **`≥ 85%`** |
| **KB-AC-06** | **WeKnora / 分池清洗版 / LLM Wiki / ContextBase 同集透明 PK**：运行 `taurus-eval kb-compare` | 同一考题集完整披露 `Hit@5 / MRR / Noise@5 / P99耗时(≤12s)`，0 删减难例 |
