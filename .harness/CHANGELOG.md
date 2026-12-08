# 里程碑变更记录（CHANGELOG）

> 本文件只记录**关键架构与规划里程碑**（单行摘要 + 链接），避免入口文档无限堆积历史段落。

- **2026-12-08（知识底座专项）**：完成 `WeKnora v0.9.1` 与 `ContextBase Knowledge Bank` 源码级能力对齐审查，沉淀内网离线 6 步升级、万篇存量 3 天 `reuse_vectors` 零重算向量分池改造、`taurus-eval` 三层评测实操手册（[weknora-091-upgrade-and-governance-playbook.md](../docs/playbooks/weknora-091-upgrade-and-governance-playbook.md) / [#13](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/13)）及专题完整问答实录（[weknora-091-governance-qa-session.md](../docs/playbooks/weknora-091-governance-qa-session.md)）。
- **2026-12-08**：建立干净共享主仓 `taurus-agent-architecture` 并完成面向内部落地的工程化升级：原样嵌入 PPT 当前架构与五模块架构图、补齐各模块**优先级排序（P0-1~P0-6 / P1 / P2）与七要素攻关总卡**、新增 **`P0-1` 前端交互/答题模板/三层运营页专册**（[11](../docs/architecture/11-frontend-ux-answer-template-and-ops-portal.md) / [#12](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/12)）与 **`P0-3` 评测实战及现网代码 6 跳排查手册**（[12](../docs/architecture/12-evaluation-engineering-and-code-audit.md)），完成 `#1`–`#12` 全链互指与 Harness CI 门禁。
- **2026-12-07**：定稿顶层全景架构 v2 深水区强化版（第 0 秒旁路黑匣子 + 四层离线/影子评测 + M0–M3 自适应分流 + 三源四态提纯 + Anthropic 三级渐进披露 Skill + 四步生产实证铁律）；配套 5 大零依赖预制模块在 [`taurus-eval`](https://github.com/zcimon57-svj/taurus-eval) 完成 6 阶段全链路仿真验证（`EXTERNAL_E2E_VERIFIED`）；起草 ContextBase 双写切换两周执行计划（[#10](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/10)）。
- **2026-12-02**：诊断评测架构升级为「统一过程审计主链 + 多源参考四级门禁 + Q1–Q4 冲突裁决」；同步沉淀四维正交多引擎知识库隔离与受控共享方案（[10-multi-engine-kb-sharing.md](../docs/architecture/10-multi-engine-kb-sharing.md)）。
- **2026-11-29**：启动两周质量攻坚与评测体系建设，正式拆出零依赖独立评测仓 [`taurus-eval`](https://github.com/zcimon57-svj/taurus-eval) 并形成 6 大模块 21 小项深度任务书。
- **2026-11-19**：完成 R4 Manager/Core 解耦外部参考基线与内部实施/切换/验收指南（交付于 [`TaurusExpertSystem/docs/r4/`](https://github.com/mamingdi07-dot/TaurusExpertSystem/blob/dev/manager-core-20261116/docs/README.md)）。
- **2026-09-20**：确立五大一级业务模块边界与 10 条业务 Agent 常青第一性工程原则。
