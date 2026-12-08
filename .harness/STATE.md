# 当前项目状态快照（按优先级排序 · 覆盖更新制）

> **最后刷新**：2026-12-08 ｜ **当前主线**：`P0-1` 前端/答题模板/三层运营页 + `P0-2` 现网止血与黑匣子埋点 + `P0-3` 评测 6 跳代码排查 + ContextBase 双写切换  
> **维护原则**：本页只反映此刻生效状态，更新时直接覆盖对应行，历史里程碑见 [CHANGELOG.md](CHANGELOG.md)。

---

## 一、全局模块优先级与推进快照

| 优先级 | 专题 / 工作线 | 关联 Issue | 核心文档 | 当前状态 | 关联仓库 | 下一步关键动作 |
|---|---|---|---|---|---|---|
| **总账** | **现状问题全景与根因总账** | [#11](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/11) · [#9](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/9) | [问题全景](../docs/overview/PROBLEM-ANALYSIS.md) · [00 总纲](../docs/architecture/00-master-architecture.md) | `DESIGN_SPEC` | 本仓 | 面向团队与领导宣讲，锁定 Pod 1–7 主责与 Wave 1 排期 |
| **P0-1** | **前端交互、人话答题模板与三层运营看板** | [#12](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/12) · [#2](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/2) | [11 前端/模板/运营](../docs/architecture/11-frontend-ux-answer-template-and-ops-portal.md) · [02](../docs/architecture/02-product-experience-and-oncall.md) | `DESIGN_SPEC` / 生产 `NOT_RUN` | 内部现役仓 | 清理起点 Prompt 与后端截断，上线 4 段式模板与 L1/L2/L3 运营页 |
| **P0-2** | **现网止血高可靠 + 首尾硬锁 + T=0 黑匣子** | [#1](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/1) · [#4](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/4) | [01 高可靠](../docs/architecture/01-reliability-and-rto.md) · [04 路由护栏](../docs/architecture/04-router-and-guardrail.md) | 预制模块 `EXTERNAL_E2E_VERIFIED` / 生产 `NOT_RUN` | [`taurus-eval`](https://github.com/zcimon57-svj/taurus-eval) / 内部现役仓 | 上线 12s 检索熔断、CMDB 强纠偏、`τ_cap ≤ 0.45` 与 50 行黑匣子 |
| **P0-3** | **评测实战落地与现网 6 跳代码排查** | [#3](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/3) | [12 评测与代码排查](../docs/architecture/12-evaluation-engineering-and-code-audit.md) · [03 大飞轮](../docs/architecture/03-macro-flywheel-and-release-gate.md) | 引擎 `EXTERNAL_E2E_VERIFIED` / 内网 `NOT_RUN` | [`taurus-eval`](https://github.com/zcimon57-svj/taurus-eval) / 内部现役仓 | 按 6 跳清单输出《现网代码体检单》并实现 6 项评测能力 |
| **P0-4** | **MCP 网关加固、错误归一化与白屏安全命令** | [#5](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/5) | [05 MCP 网关](../docs/architecture/05-mcp-gateway-and-sandbox.md) | `DESIGN_SPEC` / 生产 `NOT_RUN` | 内部现役仓 | 白屏命令过 35+ 红队验收上线、消灭吞错空返、补时间窗参数 |
| **P0-5** | **知识双池隔离、四态提纯与 ContextBase 双写** | [#6](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/6) · [#10](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/10) · [#13](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/13) | [06 知识](../docs/architecture/06-knowledge-and-contextbase.md) · [10 多引擎共享](../docs/architecture/10-multi-engine-kb-sharing.md) · [v0.9.1 实操](../docs/playbooks/weknora-091-upgrade-and-governance-playbook.md) · [双写计划](../docs/plans/contextbase-dual-write.md) | `DESIGN_SPEC` / 生产 `NOT_RUN` | `Tencent/WeKnora` (`v0.9.1`) / `RSIXDB/hindsight` / 内部现役仓 | 内网升级 `WeKnora v0.9.1` 并按 `reuse_vectors` 3天拆池瘦身，同步推进 TaurusDB+MySQL 两周双写试点 |
| **P0-6** | **三级渐进披露 Skill 治理与 Prompt 瘦身** | [#7](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/7) | [07 Skill 治理](../docs/architecture/07-skill-governance-and-sandbox.md) | 样板与门禁 `EXTERNAL_E2E_VERIFIED` / 生产 `NOT_RUN` | [`taurus-eval`](https://github.com/zcimon57-svj/taurus-eval) / ContextBase | 选 1 个主力引擎高频症状域打穿三级渐进包 + 防过拟合消融 |
| **P1** | **六大共同底座、影子伴飞与 10s 原子回滚** | [#8](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/8) | [08 共同底座](../docs/architecture/08-shared-foundation-and-infra.md) | `DESIGN_SPEC` / 生产 `NOT_RUN` | 内部现役仓 / `taurus-eval` | Wave 2–3 固化共享缓存影子伴飞、模型容灾与 GitOps 回滚 |
| **P2** | **Agent Manager / Core R4 深度重写** | — | [`TaurusExpertSystem/docs/r4/`](https://github.com/mamingdi07-dot/TaurusExpertSystem/blob/dev/manager-core-20261116/docs/README.md) | 外部参考已就绪（非当前攻关重点） | `TaurusExpertSystem` | 仅按需借鉴超时/状态机/对账机制，不抢占 P0 主线人力 |

---

## 二、当前核心待拍板事项

1. **Wave 1 最高优先并行开工确认**：同步启动 **`P0-1`（前端交互/4 段式答题模板/三层运营页 `#12`）**、**`P0-2`（12s 熔断 + 首尾硬锁 + 第 0 秒黑匣子 `#1/#4`）** 与 **`P0-3`（现网 6 跳代码排查与评测对接 `#3`）**。
2. **ContextBase 两周双写补人确认**：对照 [#10](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/10) 落实 5 类补人并锁定 TaurusDB+MySQL 试点窗口。
3. **内网 MVL 首个打样症状域锁定**：选定 `1 个主力引擎 × 1 个最高频症状域`，5–7 天跑通第一圈完整正循环（[09-mvp-loop-bootstrap.md](../docs/architecture/09-mvp-loop-bootstrap.md)）。
