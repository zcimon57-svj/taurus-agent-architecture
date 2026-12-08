# 多仓协同拓扑与协作边界（REPO-TOPOLOGY）

为解决架构蓝图、产品运行代码、独立评测考题、平台底座与历史研究混放导致的体积膨胀、认知干扰与共享困难，Taurus 工程体系采用 **「四活跃仓协同 + 一只读历史档案仓」** 解耦拓扑。

---

## 一、仓库全景分工表

| 仓库 | 地址 | 定位 | 承载内容与硬边界 |
|---|---|---|---|
| **仓 1：架构与规划主仓（本仓）** | [`zcimon57-svj/taurus-agent-architecture`](https://github.com/zcimon57-svj/taurus-agent-architecture) | **团队共享架构真源（SSOT）** | 核心竞争力蓝图、五阶段演进路线、顶层全景与 10 份模块详设、ADR 决策、评测方法论、活跃执行计划与核心专题 Issues（`#1`–`#10`）。**纯文本轻量，严禁二进制草稿、本地实验与原始导出数据。** |
| **仓 2：产品原型与参考实现仓** | [`mamingdi07-dot/TaurusExpertSystem`](https://github.com/mamingdi07-dot/TaurusExpertSystem) / 内部现役代码仓 | **产品运行代码仓** | 外部 R4 解耦参考实现（`dev/manager-core-20261116` 分支含 `docs/r4/internal/` 内部落地指南）；内部现役生产代码按任务包开特性分支，过评测门禁后合入主干。**注意：外部 demo 代码与内部现役存在差量，不以旧外部代码反推内部现状。** |
| **仓 3：独立评测与 MVL 工具仓** | [`zcimon57-svj/taurus-eval`](https://github.com/zcimon57-svj/taurus-eval) | **零依赖评测引擎与考题仓** | Python 3.9+ 标准库零依赖评测套件、5 大 MVL 预制模块（`flight_recorder` / `router_guardrail` / `distill_compiler` / `skill_governance` / `virtual_replay`）、渐进 Skill 样板包、离线盲测 HTML 台与脱敏考题集。**与产品仓权限隔离，严禁 holdout 题回流知识库或 Skill。** |
| **仓 4：知识与 Skill 平台底座仓** | `RSIXDB/hindsight`（ContextBase） | **知识库与受治理 Skill 平台** | Knowledge Bank 多库检索、Docling 多格式解析、内置 Wiki 编译、检索批量评测与 Governed Skill Space（`contextbase-skills-client.whl`、`TaurusSkillHostAdapter`）。 |
| **归档仓（只读留存）** | `zcimon57-svj/business-agent-engineering` | **历史研究与原始证据冷备库** | 冻结封存早期探索、原始会话、本地验证记录与历史演示草稿，确保零信息丢失；**不参与日常团队共享与新专题迭代**。 |

---

## 二、产品仓推荐特性分支约定

内网生产改造按模块解耦并行推进，推荐分支命名：

- `feat/reliability-timeout-reconciler`：紧迫方向 1（超时熔断、状态机对账、第 0 秒黑匣子旁路）
- `feat/ui-adaptive-routing`：统一输入框 M0–M3 分流、人话结构化卡片、Oncall 原位结单
- `feat/mcp-gateway-sandbox`：MCP 错误归一化、白屏化原子命令防注入加固、四引擎 T=0 快照束
- `feat/contextbase-dual-write`：Knowledge Bank 双写同步、检索网关 `dual_read` 与 `TaurusSkillHostAdapter`
- `feat/r4-cluster-rollout`：R4 解耦底座集群高可靠部署与全链路 OTLP/Phoenix 观测

---

## 三、Issue 与跨仓联动约定

1. **架构/规划类议题统一归口本仓 Issues**：
   - 全局总纲跟踪：**[Epic #9](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/9)**
   - 八大模块专题：**[#1](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/1)** ~ **[#8](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/8)**
   - ContextBase 双写切换两周专项：**[#10](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/10)**
2. **代码与评测提交反向引用本仓 Issue**：在 `taurus-eval`、`TaurusExpertSystem` 或 `RSIXDB/hindsight` 的 PR 描述中引用 `zcimon57-svj/taurus-agent-architecture#<编号>`，形成“架构决策 → 专项 Issue → 代码/评测 PR → 门禁验收”的完整追溯链。
