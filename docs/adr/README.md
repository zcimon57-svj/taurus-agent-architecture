# 架构决策记录索引（ADR）

本目录用轻量、结构化的 **Architecture Decision Records（ADR）** 替代无限堆叠的历史决策流水账。每一条核心决策写清**背景、最终决定、放弃的备选、工程后果与状态**；若未来被新架构取代，只需新增 ADR 并将旧文档标记为 `Superseded by ADR-xxx`，绝不重写历史。

---

## 决策全景表

| 编号 | 决策标题 | 状态 | 对应核心设计 |
|---|---|---|---|
| **[ADR-001](ADR-001-five-module-architecture.md)** | 固定五大一级业务架构模块，禁止将人员/运维/评测另立为一级模块 | `Accepted` | [00 总纲](../architecture/00-master-architecture.md) |
| **[ADR-002](ADR-002-manager-core-decoupling.md)** | 保留内部统一 WebUI 入口，解耦业务接入、Agent Manager、Agent Core 与 Hermes 原生执行 | `Accepted` | [01 高可靠与 RTO](../architecture/01-reliability-and-rto.md) · [`TaurusExpertSystem/docs/r4/`](https://github.com/mamingdi07-dot/TaurusExpertSystem/blob/dev/manager-core-20261116/docs/README.md) |
| **[ADR-003](ADR-003-multi-repo-topology.md)** | 采用“四活跃仓协同 + 一只读历史归档仓”冷热分离拓扑 | `Accepted` | [.harness/REPO-TOPOLOGY.md](../../.harness/REPO-TOPOLOGY.md) |
| **[ADR-004](ADR-004-flight-recorder-and-four-layer-eval.md)** | 引入进单第 0 秒旁路黑匣子与四层离线/影子评测体系，破解故障恢复后难评测死结 | `Accepted` | [03 整体大飞轮](../architecture/03-macro-flywheel-and-release-gate.md) · [08 共同底座](../architecture/08-shared-foundation-and-infra.md) |
| **[ADR-005](ADR-005-adaptive-m0-m3-routing-and-guardrail.md)** | 坚持单一输入框体验合一，后台实施 M0–M3 自适应分流与代码层末跳证据封顶护栏 | `Accepted` | [02 产品体验](../architecture/02-product-experience-and-oncall.md) · [04 路由与护栏](../architecture/04-router-and-guardrail.md) |
| **[ADR-006](ADR-006-progressive-skill-governance.md)** | 全面采用 Anthropic 三级渐进披露 Skill 规范与双集防过拟合消融门禁 | `Accepted` | [07 Skill 治理](../architecture/07-skill-governance-and-sandbox.md) |
| **[ADR-007](ADR-007-knowledge-distillation-and-contextbase.md)** | 知识治理采用四维隔离共享、三源四态提纯，并以 Fail-Open 双写平滑演进至 ContextBase（剔除 Memory） | `Accepted` | [06 知识治理](../architecture/06-knowledge-and-contextbase.md) · [10 多引擎共享](../architecture/10-multi-engine-kb-sharing.md) · [ContextBase 双写计划](../plans/contextbase-dual-write.md) |
