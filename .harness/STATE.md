# 当前项目状态快照（覆盖更新制）

> **最后刷新**：2026-12-08 ｜ **当前主线**：顶层大小飞轮架构宣贯 + 内网 MVL 首圈点火 + ContextBase 两周双写切换  
> **维护原则**：本页只反映此刻生效状态，更新时直接覆盖对应行，历史里程碑见 [CHANGELOG.md](CHANGELOG.md)。

---

## 一、全局能力与专题状态矩阵

| 专题 / 工作线 | 关联 Issue | 核心文档 | 当前状态 | 关联仓库 | 下一步关键动作 |
|---|---|---|---|---|---|
| **现状问题全景与根因总账** | [#11](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/11) | [问题全景分析](../docs/overview/PROBLEM-ANALYSIS.md) | `DESIGN_SPEC` | 本仓 | 作为全员对齐起点，联动 `#1`–`#10` 按四步实证逐项销账 |
| **顶层全景架构与竞争力蓝图** | [#9](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/9) | [竞争力全景](../docs/overview/COMPETITIVENESS.md) · [00 总纲](../docs/architecture/00-master-architecture.md) | `DESIGN_SPEC` | 本仓 | 面向团队与管理层宣讲后续竞争力并锁定 Pod 1–7 专人编制 |
| **内网首圈最小闭环（MVL）** | [#9](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/9) | [09 MVL 启动指南](../docs/architecture/09-mvp-loop-bootstrap.md) | `EXTERNAL_E2E_VERIFIED`（内网 `NOT_RUN`） | [`taurus-eval`](https://github.com/zcimon57-svj/taurus-eval) | 内网按 Step 1–5 接入硬超时、首尾双锁与第 0 秒旁路黑匣子 |
| **紧迫 1｜高可靠与 RTO 压降** | [#1](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/1) | [01 高可靠与 RTO](../docs/architecture/01-reliability-and-rto.md) | `DESIGN_SPEC` / 生产 `NOT_RUN` | `TaurusExpertSystem` / 内部现役仓 | 现网上线 12s 检索熔断、状态机对账与 R4 集群灰度 |
| **视角 1｜产品体验与 Oncall** | [#2](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/2) | [02 产品体验与 Oncall](../docs/architecture/02-product-experience-and-oncall.md) | `DESIGN_SPEC` / 生产 `NOT_RUN` | 内部现役仓 | 统一输入框 M0–M3 交互升级与 Oncall 原位结单采真值 |
| **视角 2.1｜大飞轮与四层评测** | [#3](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/3) | [03 大飞轮与门禁](../docs/architecture/03-macro-flywheel-and-release-gate.md) | `EXTERNAL_E2E_VERIFIED`（内网 `NOT_RUN`） | [`taurus-eval`](https://github.com/zcimon57-svj/taurus-eval) | 内网接入统一过程审计主链与虚拟回放消融门禁 |
| **视角 2.2A&E｜路由与护栏** | [#4](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/4) | [04 路由与护栏](../docs/architecture/04-router-and-guardrail.md) | `EXTERNAL_E2E_VERIFIED`（内网 `NOT_RUN`） | [`taurus-eval`](https://github.com/zcimon57-svj/taurus-eval) | 嵌入 CMDB 物理路由强纠偏与末跳 `τ_cap ≤ 0.45` 硬护栏 |
| **视角 2.2B｜MCP 网关与沙箱** | [#5](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/5) | [05 MCP 网关与沙箱](../docs/architecture/05-mcp-gateway-and-sandbox.md) | `DESIGN_SPEC` / 生产 `NOT_RUN` | 内部现役仓 | 完成白屏化原子命令红队验收、四引擎 T=0 快照束与错误归一化 |
| **视角 2.2C｜知识治理与分池** | [#6](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/6) | [06 知识治理](../docs/architecture/06-knowledge-and-contextbase.md) · [10 多引擎共享](../docs/architecture/10-multi-engine-kb-sharing.md) | `DESIGN_SPEC` / 生产 `NOT_RUN` | ContextBase (`RSIXDB/hindsight`) | 物理切分咨询/诊断池、启用四态提纯编译器与四维共享网关 |
| **视角 2.2D｜渐进 Skill 治理** | [#7](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/7) | [07 Skill 治理](../docs/architecture/07-skill-governance-and-sandbox.md) | `EXTERNAL_E2E_VERIFIED`（内网 `NOT_RUN`） | [`taurus-eval`](https://github.com/zcimon57-svj/taurus-eval) / ContextBase | 落地 `skill-lint` 门禁与首批主力症状域三级渐进样板包 |
| **视角 3｜六大共同底座设施** | [#8](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/8) | [08 共同底座](../docs/architecture/08-shared-foundation-and-infra.md) | `DESIGN_SPEC` / 生产 `NOT_RUN` | 内部现役仓 / `taurus-eval` | 部署黑匣子对象存储、共享缓存影子伴飞与 10s 指针回滚 |
| **ContextBase 双写切换专项** | [#10](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/10) | [ContextBase 双写切换计划](../docs/plans/contextbase-dual-write.md) | `DRAFT_FOR_REVIEW` | `RSIXDB/hindsight` / 内部现役仓 | 审阅缺口与补人清单，按两周计划推进 TaurusDB+MySQL 双写试点 |

---

## 二、当前核心待拍板事项

1. **Pod 1–Pod 7 固定专题槽位与双写补人确认**：确认各专题主责人及 ContextBase 双写切换专项 5 类补人到位时间（见 [#10](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/10)）。
2. **内网 MVL 首个打样症状域锁定**：选定 1 个主力引擎 × 1 个最高频症状域，启动 5–7 天最小闭环验证（见 [09-mvp-loop-bootstrap.md](../docs/architecture/09-mvp-loop-bootstrap.md)）。
3. **现网第 0 秒黑匣子尽早埋点**：优先上线 Fail-Open 异步快照采集，避免每日高价值真实故障现场持续流失。
