# Taurus Agent Architecture｜智能运维专家系统顶层架构与竞争力蓝图

> **定位**：面向团队共享与跨组宣贯的**唯一架构真源（SSOT）**，聚焦 Taurus 多引擎数据库智能运维专家系统的**当前架构与问题全景、核心竞争力蓝图、大小飞轮工程体系、演进决策（ADR）与执行规划**。纯文本轻量维护（仅保留 2 张核心原版架构图），不含个人笔记、本地实验现场与内部原始导出数据。

---

## 一、架构全景：当前架构 → 五模块总体架构 → 深水区大小飞轮

### 1.1 当前架构原图（PPT 原版：Portal 承接新入口，执行仍依赖 WebUI 后端）

![当前架构：Portal承接新入口，执行仍依赖WebUI后端](docs/assets/arch-current-as-is.png)

### 1.2 五模块解耦服务化总体架构（PPT 原版）

![总体架构先行：五模块解耦服务化架构](docs/assets/arch-five-module-ppt.png)

### 1.3 深水区升级架构：三视角 × 大小飞轮 × 六大公共底座（To-Be）

```mermaid
flowchart TB
    subgraph V1["视角 1: 对外体验合一产品层 (#2)"]
        UI["统一单输入框: M0秒级咨询 / M1轻量核查 / M2深度诊断 / M3快答热升级"]
        CH["全渠道同源接入: Web工作台 / 企业IM真身份续问 / 对外MCP-CLI / 告警预诊断"]
        OC["Oncall 排班原位结单: 自动采集专家根因与转折点 -> 直产 GOLD 真值"]
    end

    subgraph V2["视角 2: 大小飞轮与防过拟合数据工程层 (#3 - #7)"]
        RT["2.2A 首跳路由与四态分流 (#4)\n10ms实体探针 + CMDB物理纠偏 + 300ms分流 + 热升级"]
        FR["第 0 秒旁路黑匣子 Flight Recorder (#1 #5 #8)\nFail-Open 异步冻存 6-8 个易逝瞬时内存视图 (60s防抖)"]
        MCP["2.2B MCP 网关与沙箱 (#5)\n错误归一化 / 两级Tool Search / 白屏Linux命令"]
        KB["2.2C 四维知识与提纯 (#6 #10)\n咨询-诊断双池隔离 / 三源四态提纯 / ContextBase"]
        SK["2.2D 三级渐进 Skill (#7)\nSKILL<=200行 + references/ + 反例消融门禁"]
        GD["2.2E 末跳证据护栏 (#4)\n缺证硬封顶 tau<=0.45 / 高危指令硬剥离 / 人话契约"]
        MF["2.1 整体大飞轮与四层离线/影子评测总门禁 (#3)\nE1前缀断言 -> E2时间旅行/模拟器 -> E3黑匣子回放 -> E4共享缓存影子伴飞"]
    end

    subgraph V3["视角 3: 六大共同底座基础设施 (#1 #8)"]
        INF["R4高可靠Harness & RTO<=60s | OTLP追踪 & 黑匣子存储 | taurus-eval虚拟回放 | 分层模型容灾 | 机机双签名隔离 | GitOps 10s原子回滚"]
    end

    V1 -->|"统一 Task API"| RT
    RT -->|"M2 进单第0秒旁路(0阻塞)"| FR
    RT --> MCP
    RT --> KB
    RT --> SK
    MCP --> GD
    KB --> GD
    SK --> GD
    GD -->|"结构化结论卡片 + [E#] 证据抽屉"| V1
    GD -->|"Canonical Trace Bundle v2.1"| MF
    FR -.->|"snapshot_uri 离线复放"| MF
    OC -.->|"Tier 0 GOLD 真值"| MF
    MF -.->|"四步实证过门禁后回流升级"| V2
    V2 --- V3
```

---

## 二、核心问题分类速览（详析见 [PROBLEM-ANALYSIS.md](docs/overview/PROBLEM-ANALYSIS.md) · [Issue #11](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/11)）

| 问题分类 | 核心现状痛点（对照五模块架构） | 对应解决 Issue |
|---|---|---|
| **1. 架构耦合与单机运维瓶颈** | Portal 仍借旧 WebUI 启会话；管理/调度混在一起；单机共跑引擎/知识/PG，缺乏故障接管与 RTO 保障；长任务黑盒不可见 | [#1](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/1) · [#8](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/8) |
| **2. 入口割裂、路由错配与交互体验** | IM 任务记助手账号跨端难续问；手选引擎易错配；咨询与诊断混流；报告可读性差；上升入口弱导致真实根因流失私聊 | [#2](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/2) · [#4](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/4) |
| **3. 知识混池、活经验难沉淀与跨引擎冲突** | 资料重复/孤岛/缺版本条件；咨询 FAQ 与诊断混池；三源脏语料（敷衍工单/群聊错猜）直灌；衍生引擎知识饥饿与毒药污染 | [#6](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/6) · [#10](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/10) |
| **4. Skill 膨胀过拟合与缺证乱答** | 野生 Skill 散落无版本、单文件极度膨胀，靠个案补丁堆叠导致“同症状异根因”过拟合退化；缺证或鉴权失败仍自信输出高危建议 | [#7](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/7) · [#4](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/4) |
| **5. 工具准稳安、代码错版与评测进化断环** | MCP 错参/EOF/报错静默吞空、个人 Token 刷新与越权风险；全仓错版扫代码慢；故障恢复后瞬时现场湮灭导致无法离线交互评测 | [#5](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/5) · [#3](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/3) |

---

## 三、快速阅读导航（按宣讲与研发角色直达）

| 阅读目的 | 推荐入口 |
|---|---|
| **★ 1. 先看痛点：现状问题、7类基础问题与深水区瓶颈** | [问题全景与根因分析](docs/overview/PROBLEM-ANALYSIS.md) · [Issue #11](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/11) |
| **★ 2. 讲清壁垒：后续核心竞争力与护城河全景** | [核心竞争力与工程护城河](docs/overview/COMPETITIVENESS.md) |
| **★ 3. P0-1 重点专项：前端交互、人话答题模板与三层运营页** | [11 前端/模板/运营详设](docs/architecture/11-frontend-ux-answer-template-and-ops-portal.md) · [Issue #12](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/12) |
| **★ 4. P0-3 评测攻关：评测怎么做 + 现网代码 6 跳排查与能力实现** | [12 评测实战与代码排查手册](docs/architecture/12-evaluation-engineering-and-code-audit.md) · [评测手册索引](docs/playbooks/README.md) |
| **★ 5. 深入设计：顶层总纲、优先级排期与全套模块详设** | [全景索引](docs/architecture/README.md) · [00 顶层总纲](docs/architecture/00-master-architecture.md) · [09 首圈 MVL](docs/architecture/09-mvp-loop-bootstrap.md) |
| **★ 6. 演进决策、活跃计划与协同控制面** | [演进路线](docs/overview/EVOLUTION.md) · [ADR](docs/adr/README.md) · [计划索引](docs/plans/README.md) · [当前状态](.harness/STATE.md) · [AGENTS.md](AGENTS.md) |

---

## 四、四仓协同拓扑与模块攻关优先级（按优先级排序）

完整协作边界见 [.harness/REPO-TOPOLOGY.md](.harness/REPO-TOPOLOGY.md)：**本仓（架构真源）** ↔ [`TaurusExpertSystem`](https://github.com/mamingdi07-dot/TaurusExpertSystem)（外部 R4 原型，P2 按需参考） ↔ [`taurus-eval`](https://github.com/zcimon57-svj/taurus-eval)（零依赖评测引擎与 MVL 预制模块） ↔ `RSIXDB/hindsight`（ContextBase 底座）。

| 优先级 | Issue | 专题模块 | 核心落地交付与文档 |
|---|---|---|---|
| **总账** | **[#11](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/11)** · **[#9](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/9)** | **问题全景 & 顶层总纲** | 7类现状问题+5类深水区瓶颈（[PROBLEM-ANALYSIS](docs/overview/PROBLEM-ANALYSIS.md)） · 总纲（[00](docs/architecture/00-master-architecture.md) · [09 MVL](docs/architecture/09-mvp-loop-bootstrap.md)） |
| **P0-1** | **[#12](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/12)** · **[#2](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/2)** | **前端交互、人话答题模板与三层运营页** | 领导重点：单一入口四态交互、4段式模板无损透传、L1/L2/L3 运营看板与 Oncall 结单（[11 详设](docs/architecture/11-frontend-ux-answer-template-and-ops-portal.md) · [02](docs/architecture/02-product-experience-and-oncall.md)） |
| **P0-2** | **[#1](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/1)** · **[#4](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/4)** | **现网止血高可靠 + 路由/护栏 + T=0 黑匣子** | 12s 检索熔断、清僵尸单、CMDB 物理纠偏、`τ_cap ≤ 0.45` 缺证封顶、50行黑匣子埋点（[01](docs/architecture/01-reliability-and-rto.md) · [04](docs/architecture/04-router-and-guardrail.md)） |
| **P0-3** | **[#3](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/3)** | **评测体系实战 + 现网 6 跳代码排查与能力** | 四层离线/影子评测、代码 6 跳体检清单与 6 项评测基础设施能力实现（[12 实战手册](docs/architecture/12-evaluation-engineering-and-code-audit.md) · [03](docs/architecture/03-macro-flywheel-and-release-gate.md)） |
| **P0-4** | **[#5](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/5)** | **MCP 网关加固、错误归一化与白屏安全命令** | 消灭吞错空返、白屏 Linux 命令红队上线、四引擎 T=0 快照束与时间窗参数化（[05 详设](docs/architecture/05-mcp-gateway-and-sandbox.md)） |
| **P0-5** | **[#6](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/6)** · **[#10](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/10)** · **[#13](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/13)** | **知识双池隔离、四态提纯与 ContextBase 双写** | 咨询/诊断物理分池、`WeKnora v0.9.1` 零重算向量存量分池、多引擎受控共享、两周双写切换（[06](docs/architecture/06-knowledge-and-contextbase.md) · [10](docs/architecture/10-multi-engine-kb-sharing.md) · [v0.9.1 升级与分池实操](docs/playbooks/weknora-091-upgrade-and-governance-playbook.md) · [双写计划](docs/plans/contextbase-dual-write.md)） |
| **P0-6** | **[#7](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/7)** | **Anthropic 三级渐进 Skill 治理与 Prompt 瘦身** | 砍超长静态文本，`SKILL.md ≤ 200 行` + `references/` + 反例消融门禁（[07 详设](docs/architecture/07-skill-governance-and-sandbox.md)） |
| **P1** | **[#8](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/8)** | **六大共同底座、影子伴飞与 10s 原子回滚** | 黑匣子长期存储、共享缓存影子伴飞、双层观测与 GitOps 原子回滚（[08 详设](docs/architecture/08-shared-foundation-and-infra.md)） |

---

*本仓库由自动化 Harness 门禁（CI）守护，提交前请运行 `python3 scripts/validate_harness.py`。*
