# 新会话交接卡（HANDOFF）

> **更新日期**：2026-12-08 ｜ **用途**：供团队成员或新 AI Agent 会话在 1 分钟内无缝接手当前重点工作。

---

## 一、本仓已经就绪的核心资产

1. **竞争力宣讲与架构总览**：可直接基于 [README.md](../README.md) → [COMPETITIVENESS.md](../docs/overview/COMPETITIVENESS.md) → [EVOLUTION.md](../docs/overview/EVOLUTION.md) → [00-master-architecture.md](../docs/architecture/00-master-architecture.md) 开展团队或跨部门宣讲。
2. **全套可落地工程详设与执行计划**：
   - 顶层与八大模块详设 + 首圈 MVL 启动指南 + 多引擎知识共享设计：[docs/architecture/README.md](../docs/architecture/README.md)
   - ContextBase 两周双写切换硬执行计划与 21 项任务矩阵：[docs/plans/README.md](../docs/plans/README.md)
   - 统一过程审计与四套评测方法论手册：[docs/playbooks/README.md](../docs/playbooks/README.md)
   - 7 份架构决策记录：[docs/adr/README.md](../docs/adr/README.md)
3. **协同治理与自动化门禁**：
   - GitHub Issues `#1`–`#10` 已全量建齐并互链；
   - 运行 `python3 scripts/validate_harness.py` 可自动校验骨架、断链、防膨胀行数、文件大小与隐私/脱敏红线。

---

## 二、建议的下一步优先动作

1. **团队对齐与宣讲**：使用本仓 `README.md` + `docs/overview/COMPETITIVENESS.md` 对齐“为什么必须建大小飞轮与第 0 秒黑匣子”，拍板 Pod 1–Pod 7 固定主责人。
2. **拍板 ContextBase 双写补人并启动两周窗口**：对照 [#10](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/10) 与 [contextbase-dual-write.md](../docs/plans/contextbase-dual-write.md) 落实 5 类补人并锁定首个切换窗口。
3. **启动内网 5–7 天 MVL 首圈点火**：将 [`taurus-eval`](https://github.com/zcimon57-svj/taurus-eval) 预制模块与启动指令拷入内网，按 [09-mvp-loop-bootstrap.md](../docs/architecture/09-mvp-loop-bootstrap.md) 率先上线超时熔断、首尾双锁与第 0 秒旁路黑匣子。

---

## 三、协作提醒

- 严禁把个人本地路径、本地实验过程记录、未脱敏原始内部导出或大体积 PPT 草稿提交进本仓；
- 修改任何文档后，提交前务必执行 `python3 scripts/validate_harness.py` 并更新 [.harness/STATE.md](STATE.md) 对应行（覆盖更新，不追加日志）。
