# Taurus Agent Architecture｜智能运维专家系统顶层架构与竞争力蓝图

> **定位**：面向团队共享与跨组宣贯的**唯一架构真源（SSOT）**，聚焦 Taurus 多引擎数据库智能运维专家系统的**核心竞争力蓝图、大小飞轮工程体系、演进决策（ADR）与执行规划**。纯文本轻量维护，不含个人笔记、本地实验现场与原始导出数据。

---

## 一、为什么这套工程体系构筑了长期竞争力？（4 大深水区壁垒）

当大模型基座与通用 Agent 框架日趋同质化，真正拉开代差的不是零散 Prompt 或堆工具，而是**可验证、可复利、防退化的闭环工程体系**：

1. **第 0 秒旁路黑匣子 + 四层离线/影子评测体系** — 彻底破解“故障恢复后现场湮灭、无法交互评测新策略”的行业死结，做到任何改动上线前可量化证明净收益且 `0 负优化`（详见 [详设 03](docs/architecture/03-macro-flywheel-and-release-gate.md) · [详设 08](docs/architecture/08-shared-foundation-and-infra.md)）。
2. **体验 100% 合一 + 后台 M0–M3 自适应分流与证据护栏** — 单一输入框无感承接极速咨询（3–8s）到深度诊断与原会话热升级；代码层硬锁物理路由、缺证置信度封顶（`τ_cap ≤ 0.45`）与高危指令硬拦截（详见 [详设 02](docs/architecture/02-product-experience-and-oncall.md) · [详设 04](docs/architecture/04-router-and-guardrail.md)）。
3. **三源脏语料四态提纯 + 多引擎四维知识网络（ContextBase）** — 将工单、大群会诊、专家终端记录逆向锚定编译为指纹卡/护栏情景卡/工具候选/考题，实现多引擎“物理隔离 + 意图门控受控共享”（详见 [详设 06](docs/architecture/06-knowledge-and-contextbase.md) · [详设 10](docs/architecture/10-multi-engine-kb-sharing.md)）。
4. **Anthropic 三级渐进披露 Skill 治理 + 大小飞轮持续复利** — `SKILL.md ≤ 200 行` + 单层 `references/` 无损安放长尾经验，强制过裸模型基线与同症状异根因对抗消融门禁，让每一次生产排障都自动反哺系统进化（详见 [详设 07](docs/architecture/07-skill-governance-and-sandbox.md) · [竞争力全景](docs/overview/COMPETITIVENESS.md)）。

---

## 二、快速阅读导航（按场景直达）

| 你想了解什么 | 推荐入口 |
|---|---|
| **★ 向团队/管理层宣讲后续竞争力** | [核心竞争力与工程护城河全景](docs/overview/COMPETITIVENESS.md) |
| **★ 5 分钟看懂架构如何一步步走到今天** | [五阶段架构演进路线](docs/overview/EVOLUTION.md) · [架构决策记录 ADR](docs/adr/README.md) |
| **★ 顶层全景架构与 10 份模块详设** | [全景索引](docs/architecture/README.md) · [00 顶层总纲](docs/architecture/00-master-architecture.md) · [09 首圈 MVL 启动指南](docs/architecture/09-mvp-loop-bootstrap.md) |
| **★ 当前活跃执行计划与任务书** | [计划索引](docs/plans/README.md) · [ContextBase 双写切换两周计划](docs/plans/contextbase-dual-write.md) · [21 项深度任务书](docs/plans/master-task-matrix.md) |
| **★ 诊断评测方法论与实操手册** | [评测手册索引](docs/playbooks/README.md) · [统一主链诊断分析手册](docs/playbooks/diagnosis-eval-playbook.md) |
| **★ 10 条常青第一性工程原则** | [业务 Agent 工程第一性原则](docs/principles/ENGINEERING-PRINCIPLES.md) |
| **★ 当前状态、路线图与 Agent 协作** | [当前状态快照](.harness/STATE.md) · [演进路线图](.harness/ROADMAP.md) · [协作规约 AGENTS.md](AGENTS.md) |

---

## 三、关联仓库协同拓扑

完整分工与分支/PR 联动机制见 [.harness/REPO-TOPOLOGY.md](.harness/REPO-TOPOLOGY.md)：

| 仓库 | 角色定位 | 协作边界 |
|---|---|---|
| **[taurus-agent-architecture](https://github.com/zcimon57-svj/taurus-agent-architecture)**（本仓） | **顶层架构、竞争力蓝图、ADR 与执行规划真源** | 纯文本轻量仓；维护全景设计、执行计划、评测方法论与核心 Issues |
| **[TaurusExpertSystem](https://github.com/mamingdi07-dot/TaurusExpertSystem)** | **外部产品原型与 R4 解耦参考实现仓** | 承载 Portal + Paperclip + Core + Hermes R4 参考代码与[内部实施指南](https://github.com/mamingdi07-dot/TaurusExpertSystem/blob/dev/manager-core-20261116/docs/r4/internal/README.md) |
| **[taurus-eval](https://github.com/zcimon57-svj/taurus-eval)** | **零依赖独立评测引擎与 MVL 预制组件仓** | Python 标准库评测框架、黑匣子/路由/提纯/Skill 治理预制模块、虚拟回放网关与离线盲测台 |
| **ContextBase (`RSIXDB/hindsight`)** | **多引擎知识库与受治理 Skill 平台底座** | 承载 Knowledge Bank（替代/双写 WeKnora）、Wiki 编译与 Governed Skill Space |

---

## 四、专题 Issues 跟踪总览

| 编号 | 专题方向 | 对应设计文档 |
|---|---|---|
| **[Epic #9](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/9)** | 顶层全景架构、大小飞轮体系、深水区评测与双紧迫并行总纲 | [00 总纲](docs/architecture/00-master-architecture.md) · [09 首圈 MVL](docs/architecture/09-mvp-loop-bootstrap.md) |
| **[#1](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/1)** | 紧迫方向 1｜高可靠运行时、成功率拉升、RTO 压降与旁路防反噬 | [01 高可靠与 RTO](docs/architecture/01-reliability-and-rto.md) |
| **[#2](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/2)** | 视角 1｜统一输入框四态交互、全渠道接入、Oncall 原位结单与看板 | [02 产品体验与 Oncall](docs/architecture/02-product-experience-and-oncall.md) |
| **[#3](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/3)** | 视角 2.1｜整体大飞轮、四层离线/影子评测、反事实定界与总门禁 | [03 整体大飞轮与门禁](docs/architecture/03-macro-flywheel-and-release-gate.md) |
| **[#4](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/4)** | 视角 2.2A&E｜引擎物理路由、M0–M3 自适应分流与输出证据护栏 | [04 路由与护栏](docs/architecture/04-router-and-guardrail.md) |
| **[#5](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/5)** | 视角 2.2B｜MCP 统一网关、第 0 秒快照束、Tool Search 与沙箱 | [05 MCP 网关与沙箱](docs/architecture/05-mcp-gateway-and-sandbox.md) |
| **[#6](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/6)** | 视角 2.2C｜咨询/诊断双池隔离、三源四态提纯与 ContextBase | [06 知识治理与 ContextBase](docs/architecture/06-knowledge-and-contextbase.md) |
| **[#7](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/7)** | 视角 2.2D｜Anthropic 三级渐进披露 Skill 治理与防过拟合消融 | [07 Skill 治理与沙箱](docs/architecture/07-skill-governance-and-sandbox.md) |
| **[#8](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/8)** | 视角 3｜六大共同底座（黑匣子存储 / 虚拟回放 / 共享缓存影子 / 10s 回滚） | [08 共同底座与基础设施](docs/architecture/08-shared-foundation-and-infra.md) |
| **[#10](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/10)** | 双写切换专项｜Taurus 接入 ContextBase 两周硬执行计划 | [ContextBase 双写切换计划](docs/plans/contextbase-dual-write.md) |

---

*本仓库由自动化 Harness 门禁守护，提交前请运行 `python3 scripts/validate_harness.py`。*
