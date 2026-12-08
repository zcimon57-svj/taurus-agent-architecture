# Taurus 专家系统：顶层全景架构、大小飞轮体系与双紧迫并行工程设计集（v2 深水区强化版 · 2026-12-07）

本目录沉淀 Taurus 数据库智能运维专家系统的**完整系统性工程设计蓝图（v2 深水区强化版）**，彻底扭转“按零散症状打补丁、Skill 写成个案过拟合、脏语料盲目塞向量库、故障恢复后无法可靠评测”的四大深水区困局，确立 **「1 个对外体验合一产品层 ×（1 个四层离线/影子评测驱动的大飞轮 + 5 类防过拟合模块独立小飞轮）× 6 大含第 0 秒旁路黑匣子的共同底座」** 长久正循环框架，并在执行节奏上贯彻 **「双紧迫方向止血优先 + 固定专题 Owner 长期并行建架」**。

> **证据与状态声明（严格遵循 [AGENTS.md](../../AGENTS.md)）**：
> - 本文档集性质为**正式工程设计与可执行验收规格（`DESIGN_SPEC`）**；
> - 本仓库仅保留抽象后的共性工程痛点与可量化目标验收门槛（不包含任何内部原始运行导出、原始工单样本、本地实验过程或个人会话记录）；
> - 外部 R4 解耦底座与 `taurus-eval` 评测工具包已有本地实测证据，**内部生产部署、旁路黑匣子快照上线、双紧迫方向修复验收与贵阳集群全切当前均为 `NOT_RUN`**，严格按各分册四步实证门禁与硬验收矩阵（`*-AC-*`）实测签收后方可变更状态。

---

## 一、v2 深水区五大核心机制突破（贯穿全套分册）

1. **进单第 0 秒旁路黑匣子快照（`Incident-Time Wide Flight Recorder`）+ 四层离线/影子评测体系**（破解“故障现场已恢复、不能碰生产、类生产复现太重、新策略调未录制新工具”的评测死结）：
   - **第 0 秒旁路黑匣子**：故障进单第 0 秒异步并发采集该引擎 6–8 个极轻量易逝瞬时内存视图（~50KB/单，实例 60s 防抖缓存，0 阻塞主链）冻入对象存储；
   - **四层评测组合拳**：① **历史轨迹前缀截断 + 单步动作断言**（秒级、0 环境依赖）→ ② **时间旅行归档回查（覆盖 ~65% 历史监控/日志）+ 锚定根因受控世界模拟器（覆盖已湮灭瞬时态）** → ③ **Flight Recorder 真实快照离线重放** → ④ **现网活故障共享缓存只读影子伴飞（`Live Shadow Mode` 配对净胜率）**。
2. **用户体验 100% 合一、后台四态自适应咨询/诊断分流（`M0–M3 Adaptive Routing`）**：
   - 前端保持**单一输入框**；后台由 `10ms 实体探针 + 300ms 轻量路由模型 + 运行期动态升级逃生门` 分流至 `M0 纯静态咨询（3–8s）`、`M1 实例核查型咨询（≤2 步工具）`、`M2 完整故障诊断`、`M3 缺实例症状快答 + 一键原会话升级诊断`，物理隔离咨询知识池与诊断知识池。
3. **Anthropic 三级渐进披露（`Progressive Disclosure`）Skill 治理与偏门经验三向安放**：
   - 每引擎收敛至 **6–10 个粗粒度症状域 Skill**（严禁按事后根因建窄 Skill）；`Level 1 Frontmatter (≤600 tokens)` → `Level 2 主干 SKILL.md (≤200行/1500 tokens，只写分叉反证树与私有工具映射，0 开源常识)` → `Level 3 references/ (单层按需读取)`；
   - **偏门真经验一条不丢**：多步长尾子剧本沉入 `references/`、特征一击必杀型偏门 Bug 转诊断库**异常指纹卡**、多因素奇葩耦合案转 ContextBase **带防照搬护栏的情景记忆卡**；全部 Skill 强制过 `No-Skill 裸模型基线` 与 `同症状多根因对抗消融门禁`。
4. **CoALA / LangMem / Contextual Retrieval 多源脏语料四态提纯编译器**：
   - 针对历史工单、WeLink 大群（先会话解缠 + 末尾 20% 逆向锚定找转折点，早期错猜转 `rejected_hypotheses` 负样本）、本地开发机 Session（强脱敏 + 折叠刷屏 + 提有效命令），编译为 **4 类结构化终态资产**（诊断事实/Bug 指纹卡、带护栏情景案例卡、MCP 工具/`references/` 候选 PR、离线评测黄金考题）。
5. **四步生产实证立项与结项铁律（`4-Stage Production Proof Protocol`）**：
   - 任何专题改动遵循：① **Oracle 阶梯反事实定界** → ② **问题存在性证明（患病率 × 因果致死率 × 靶向切片，无数据禁立项）** → ③ **单变量三集联测（靶向集 + 同症状异根因防过拟合反例集 + 未见 Holdout）** → ④ **影子伴飞三维净收益账本**。

---

## 二、设计文档全景与 GitHub Issue 对应目录

| 序号 | 关联 Issue | 设计文档 | 所属视角 / 战略定位 | 映射固定一级模块 | 核心解决的工程问题 |
|---|---|---|---|---|---|
| **前置** | **[#11](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/11)** | **[PROBLEM-ANALYSIS.md](../overview/PROBLEM-ANALYSIS.md)** | **★ 现状问题全景与根因总账** | 全局立项依据 | 四大深水区结构性困局、高可靠生死线断点、十大核心问题总账（`ISS-U2-01..10`）与正交二维定界模型 |
| **总纲** | **[#9](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/9)** | **[00-master-architecture.md](00-master-architecture.md)** | **顶层全景总设计 + 四步实证铁律 + 双紧迫并行战略** | 五大一级模块全局统筹 | 第一性原理、三大视角全景架构、含 Flight Recorder 与四态路由的全局契约、四步生产实证协议、Pod 1–7 固定专人编制 |
| **01** | **[#1](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/1)** | **[01-reliability-and-rto.md](01-reliability-and-rto.md)** | **★ 紧迫方向 1 统筹专项**：稳定可靠、成功率与 RTO 提升 | Agent Manager / Agent Core / MCP接口 / 知识平台 | 全链路硬超时与熔断（WeKnora 12s）、清零 `reconciling` 僵尸单、**旁路 Flight Recorder 与影子伴飞限流防反噬隔离**、贵阳 R4 原子续传 RTO ≤ 60s |
| **02** | **[#2](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/2)** | **[02-product-experience-and-oncall.md](02-product-experience-and-oncall.md)** | **视角 1**：对外功能体验与产品设计 | 业务接入 / Agent Manager | **统一输入框 M0–M3 自适应交互与一键升级卡片**、全渠道真身份续问、`engine_manifest` 准入、**Oncall 排班植入+原位结单采转折点直产 `GOLD` 真值**、三层看板 |
| **03** | **[#3](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/3)** | **[03-macro-flywheel-and-release-gate.md](03-macro-flywheel-and-release-gate.md)** | **视角 2.1**：整体大飞轮 + **四层离线/影子评测** + **紧迫方向 2 总账** | 跨五模块全局闭环 | **破解现场已恢复的四层评测架构（前缀断言 + 时间旅行/真值世界模拟器 + 第 0 秒黑匣子 + 活故障影子伴飞）**、Oracle 阶梯反事实定界、十大已知问题销账 |
| **04** | **[#4](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/4)** | **[04-router-and-guardrail.md](04-router-and-guardrail.md)** | **视角 2.2A & 2.2E**：引擎路由、**咨询/诊断四态分流**与证据护栏 | 业务接入 / Agent Core | 清零**跨引擎路由错配**、**10ms 探针+300ms 模型四态分流与运行期动态升级逃生门**、CMDB→Commit 锚定、`τ_cap ≤ 0.45` 封顶与高危操作硬拦截 |
| **05** | **[#5](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/5)** | **[05-mcp-gateway-and-sandbox.md](05-mcp-gateway-and-sandbox.md)** | **视角 2.2B**：MCP 网关、**第 0 秒快照束**、Tool Search 与沙箱 | MCP接口 | **四引擎第 0 秒旁路瞬时快照工具束规格 & 时间窗参数化（支撑时间旅行回放）**、白屏化安全命令上线、PG 高频报错清零、两级 Tool Search、`Public CLI Wrapper` |
| **06** | **[#6](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/6)** | **[06-knowledge-and-contextbase.md](06-knowledge-and-contextbase.md)** | **视角 2.2C**：**咨询/诊断分池**、**三源四态提纯编译**与 ContextBase | 知识平台 | **咨询池 vs 诊断池 vs 情景池物理分治**、**工单/WeLink解缠逆向锚定/开发机四态提纯 Schema 与模板**、偏门 Bug 指纹卡与带护栏情景卡、万篇库先检后洗 |
| **07** | **[#7](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/7)** | **[07-skill-governance-and-sandbox.md](07-skill-governance-and-sandbox.md)** | **视角 2.2D**：**三级渐进披露 Skill 治理**、防过拟合消融与沙箱 | Agent Core / 知识平台 | **Anthropic 三级渐进披露规范（`SKILL.md ≤200行` + 单层 `references/` 安放偏门子剧本）**、`skill-creator` 裸模型基线与同症状异根因 A/B 消融、正反完整范本、超长 Prompt 瘦身 |
| **08** | **[#8](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/8)** | **[08-shared-foundation-and-infra.md](08-shared-foundation-and-infra.md)** | **视角 3**：共同底座（**Flight Recorder 存储 / 虚拟回放引擎 / 影子底座**） | 全模块共享基础设施 | **第 0 秒黑匣子对象存储底座**、`taurus-eval` 扩展（`prefix-assert` / `virtual-mcp-env` / `distill-compile` / `skill-ablation`）、**共享缓存只读 Shadow Mode** 与 10s 回滚 |
| **09** | **[#9](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/9)** | **[09-mvp-loop-bootstrap.md](09-mvp-loop-bootstrap.md)** | **★ 内网首圈闭环起手指南 & 外部 6 阶段实测报告** | 内网 5–7 天最小正循环（MVL） | 内网从“单点”到“跑通第一圈循环”的先后 5 步与禁碰清单、`taurus-eval` 预制可复制代码模块映射及外部 6 阶段全链路仿真 `PASS` 回执 |
| **10** | **[#6](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/6)** · **[#10](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/10)** | **[10-multi-engine-kb-sharing.md](10-multi-engine-kb-sharing.md)** | **`P0-5` 专题补充**：多引擎知识库“隔离 + 受控共享”四维正交架构 | 知识平台 | `L0 / L1a / L1b / L2` 四维 DAG + 外部统一检索网关意图剪枝（单次 ≤ 2 路）+ 毒药过滤 + 平滑迁入 ContextBase |
| **11** | **[#12](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/12)** · **[#2](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/2)** | **[11-frontend-ux-answer-template-and-ops-portal.md](11-frontend-ux-answer-template-and-ops-portal.md)** | **`P0-1` 领导重点专项**：前端交互体验、结构化“人话”答题模板与三层运营看板 | 业务接入 | 单一输入框四态交互、4 段式标准答题模板与三字段无损透传、L1 领导价值页 / L2 质量飞轮页 / L3 全链排障页 |
| **12** | **[#3](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/3)** | **[12-evaluation-engineering-and-code-audit.md](12-evaluation-engineering-and-code-audit.md)** | **`P0-3` 评测攻关实战**：评测怎么做 + 现网代码 6 跳排查 + 6 项评测能力规格 | 全局评测 / 全模块 | 端到端评测实操命令、现网代码 6 跳体检清单（路由/Prompt/截断/MCP吞错与时间窗/超时状态机/轨迹）与 6 项代码能力实现 |

---

## 三、推荐阅读与落地路径

1. **架构师 / 技术负责人 / PM 统筹全局**：先读 [00-master-architecture.md](00-master-architecture.md)，锁死三大全局契约、四步生产实证门禁与 Pod 1–Pod 7 固定专人编制。
2. **立刻启动「紧迫方向 1（稳服务/提成功率/降 RTO + 旁路黑匣子安全落盘）」**：按 [01](01-reliability-and-rto.md)、[05](05-mcp-gateway-and-sandbox.md)、[08](08-shared-foundation-and-infra.md) 上线超时熔断、状态机对账、**第 0 秒旁路 Flight Recorder 快照采集**与贵阳集群灰度。
3. **立刻启动「紧迫方向 2（清零十大已知问题）」并按深水区规范立住五大模块小飞轮**：各固定 Pod 严格按 `02`～`07` 的 **存在性基线证明 → Phase U 止血 → 三集防过拟合联测 → Phase F 飞轮固化** 推进。
