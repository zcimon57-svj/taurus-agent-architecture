# 演进路线图与优先级攻关节奏（ROADMAP）

本路线图严格按 **「先拿领导和一线最直观体感（P0-1 前端/模板/运营） + 立刻过可用性生死线并埋黑匣子（P0-2） + 立住评测标尺与代码排查（P0-3） → 并行打穿 MCP/知识/ContextBase/Skill（P0-4~P0-6） → 底座固化与多引擎复制（P1）」** 推进。

---

## Wave 1｜立竿见影 + 过生死线 + 立标尺（W1：Day 1–7，P0-1 ~ P0-3 最高优先）

- **`P0-1` 前端交互、结构化“人话”答题模板与三层运营看板**（[#12](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/12) · [11 详设](../docs/architecture/11-frontend-ux-answer-template-and-ops-portal.md)）：
  - 清理起点 Prompt 冲突模板，取消后端硬截断与破坏表格正则，拆出 `agent_raw_output / summary_short / tool_trace` 三字段无损透传；
  - 上线 4 段式“人话”结论卡片 + 透明进度条 + `[E#]` 证据抽屉 + `M3→M2` 原会话热升级；
  - 率先落地 **L1 领导价值总览页** 与 **L2 质量飞轮运营页**，同步接入一键带证升单与 Oncall 原位结单。
- **`P0-2` 现网高可靠止血 + 首尾双代码锁 + 第 0 秒黑匣子**（[#1](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/1) · [#4](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/4)）：
  - WeKnora `12s` 硬超时熔断降级（0 重试）+ `175s` 预算收尾 + 清零 `reconciling` 僵尸单；
  - 首跳 CMDB 物理引擎强纠偏 + `M0` 静态咨询 `8s` 快道；末跳 `τ_cap ≤ 0.45` 缺证硬封顶与高危指令硬剥离；
  - **尽早埋下 50 行 Fail-Open 第 0 秒旁路黑匣子**（实例 60s 防抖、0 阻塞），止住每日真故障现场流失。
- **`P0-3` 评测体系落地与现网 6 跳代码排查**（[#3](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/3) · [12 实战手册](../docs/architecture/12-evaluation-engineering-and-code-audit.md)）：
  - 完成 6 跳现网代码体检并落地 `/api/eval/diagnose`、`TraceBundleEmitter` 与 MCP 时间窗参数化；
  - 用 `taurus-eval` 跑通统一过程审计主链、跨系统匿名盲测与首批 `Tier 0 GOLD` 基准集（6:4 隔离 `dev/holdout`）。

---

## Wave 1–2｜核心诊断质量打穿与 ContextBase 两周双写（W1–W2，P0-4 ~ P0-6 并行）

- **`P0-4` MCP 网关加固与白屏安全命令**（[#5](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/5)）：白屏原子 Linux 命令过 35+ 红队拦截上线；消灭吞错空返与高频报错 Top 10；四引擎 T=0 快照束与时间窗参数化就绪。
- **`P0-5` 知识分池清洗与 ContextBase 双写切换**（[#6](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/6) · [#10](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/10)）：物理切分咨询/诊断池，启用四维正交受控共享网关；按两周计划推进 TaurusDB+MySQL 的 **WeKnora 主写 + ContextBase 异步双写（Fail-Open + 10s 回切，剔除 Memory）**。
- **`P0-6` Anthropic 三级渐进 Skill 治理与 Prompt 瘦身**（[#7](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/7)）：选 `1 个主力引擎 × 1 个高频症状域` 砍掉超长静态文本，跑通 `SKILL.md ≤ 200 行 + references/` + `VirtualMCPReplayGateway` 三集防过拟合消融后向全引擎复制。

---

## Wave 2–3｜公共底座固化、影子伴飞与多引擎规模复制（W3+，P1 推进 / P2 后置）

- **`P1` 六大共同底座与自动化发布**（[#8](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/8)）：固化黑匣子对象存储（180 天留存）、共享缓存只读影子伴飞（15% 活故障双盲净胜）、分层星座模型容灾、L3 全链排障页与 GitOps 10 秒一键回滚。
- **`P2` 后置参考（非当前重点）**：Agent Manager / Core R4 深度架构重写与全量多 VM 迁流已保留在外部参考仓 `TaurusExpertSystem/docs/r4/`，仅按需摘取稳定性子机制，不抢占 P0 主线攻关人力。
