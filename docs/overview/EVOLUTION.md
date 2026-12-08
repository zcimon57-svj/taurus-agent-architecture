# Taurus 架构演进路线（五阶段全景）

本文件记录 Taurus 智能运维专家系统从“业务 Agent 第一性原理探索”演进到“大小飞轮全景工程体系”的清晰脉络，帮助新成员 5 分钟理解每个架构决定背后的因果，而非只看到静态结果。

---

## 一、五阶段演进总览

```mermaid
flowchart LR
    S1["阶段 1: 第一性原则\n能力边界与入口主权"] --> S2["阶段 2: 五大一级模块\n多引擎隔离与受控共享"]
    S2 --> S3["阶段 3: R4 服务化解耦\nManager / Core / Hermes"]
    S3 --> S4["阶段 4: 独立评测仓\n统一过程审计与四级门禁"]
    S4 --> S5["阶段 5: 大小飞轮全景\n第0秒黑匣子 + 渐进Skill + ContextBase"]
```

| 阶段 | 核心命题 | 关键架构突破 | 沉淀的常青资产 / 决策 |
|---|---|---|---|
| **阶段 1：确立第一性原则与能力边界** | 当模型与通用 Harness 持续进化时，业务团队该掌握什么？ | 明确“真实业务效果优先、模型做开放判断、程序做确定性约束、权威服务控写权限”；明确保留内部高频业务入口与领域资产主权 | [ENGINEERING-PRINCIPLES.md](../principles/ENGINEERING-PRINCIPLES.md) |
| **阶段 2：锁定五大一级模块与多引擎隔离** | 多数据库引擎并行建设如何避免架构失控与跨引擎串台？ | 固定五大一级模块（业务接入 / Agent Manager / Agent Core / 知识平台 / MCP 接口）；确立各引擎独立隔离运行与受控知识共享模型 | [ADR-001](../adr/ADR-001-five-module-architecture.md) · [10-multi-engine-kb-sharing.md](../architecture/10-multi-engine-kb-sharing.md) |
| **阶段 3：R4 服务化与 Manager/Core 解耦** | 如何走出单机紧耦合原型，走向集群高可用、强隔离与全链路可观测？ | 保留原 WebUI 体验，将 Portal 接入、Agent Manager 调度（Paperclip 适配边界）、Core 执行事实与 Hermes 原生执行解耦；引入 OTLP/Phoenix 全链追踪与跨实例原子续传设计 | [ADR-002](../adr/ADR-002-manager-core-decoupling.md) · [`TaurusExpertSystem/docs/r4/`](https://github.com/mamingdi07-dot/TaurusExpertSystem/blob/dev/manager-core-20261116/docs/README.md) |
| **阶段 4：独立评测体系与统一过程审计主链** | 如何科学衡量诊断质量、客观对比优劣、消灭“凭感觉调优”？ | 拆出零依赖独立评测仓 [`taurus-eval`](https://github.com/zcimon57-svj/taurus-eval)；建立“统一过程审计主链 + 多源四级参考门禁 + Q1–Q4 冲突裁决”与四套评测矩阵 | [ADR-003](../adr/ADR-003-multi-repo-topology.md) · [diagnosis-eval-playbook.md](../playbooks/diagnosis-eval-playbook.md) · [evaluation-scheme.md](../playbooks/evaluation-scheme.md) |
| **阶段 5：大小飞轮全景体系与深水区突破（当前主线）** | 如何破除“单点打补丁、Skill 过拟合、脏语料直灌、故障恢复后难评测”四大深水区困局？ | 确立「对外体验合一 ×（整体大飞轮 + 5 类模块小飞轮）× 6 大公共底座」；突破第 0 秒旁路黑匣子、四层离线/影子评测、M0–M3 自适应分流、三源四态提纯编译、Anthropic 三级渐进 Skill 治理与 ContextBase 双写切换 | [00–09 全景详设](../architecture/README.md) · [ADR-004](../adr/ADR-004-flight-recorder-and-four-layer-eval.md) ~ [ADR-007](../adr/ADR-007-knowledge-distillation-and-contextbase.md) · [ContextBase 双写计划](../plans/contextbase-dual-write.md) |

---

## 二、为什么采用“演进式双轨并行”，而不是推倒重写？

在演进过程中，我们始终坚持两条工程铁律：

1. **体验连续、底层换心**：对外保持用户熟悉的统一入口和已有业务合同，通过网关、适配器与 Feature Flag（如 `weknora | dual_read | contextbase`、`legacy | shadow | active`）实现 **Fail-Open 双写与 10 秒一键回切**，绝不让重构阻断一线日常使用。
2. **止血与建架同契约**：急迫的现网稳定性止血（Phase U）与长期飞轮建设（Phase F）共用同一套事件 Schema（`Canonical Trace Bundle v2`）、评测门禁与验收标准，保证短期修补 100% 沉淀为长期架构资产，不做一次性补丁。

---

## 三、历史归档溯源说明

早期原始探索会话、本地多容器验证原型、历史选型对照及过程版汇报稿完整保留在只读历史档案仓（仅供核心维护者按需溯源），本仓作为干净的团队共享主仓，只承载上述五阶段沉淀后的**当前有效架构真源、ADR 决策与活跃执行计划**。
