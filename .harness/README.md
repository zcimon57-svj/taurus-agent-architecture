# Harness 控制面说明（`.harness/`）

`.harness/` 是本仓库的**轻量状态与协同控制面**，目标是让任何新加入的研发同事或 AI Agent 在 60 秒内准确获取“当前状态、演进路线、多仓分工、交接上下文”，并靠自动化脚本守住文档质量与安全边界。

---

## 文件清单与维护纪律

| 文件 | 作用 | 维护模式 | 硬上限 |
|---|---|---|---|
| [STATE.md](STATE.md) | 各专题/仓库当前实时快照（状态、关联 Issue、下一步） | **覆盖更新**（严禁顶部追加日志） | ≤ 140 行 |
| [ROADMAP.md](ROADMAP.md) | 阶段演进路线图与双紧迫并行节奏 | 随里程碑修订覆盖 | — |
| [REPO-TOPOLOGY.md](REPO-TOPOLOGY.md) | 四仓职责边界、代码分支与 Issue 联动约定 | 拓扑变更时同步更新 | — |
| [CHANGELOG.md](CHANGELOG.md) | 按时间倒序的一行式里程碑变更索引 | 仅重大里程碑追加单行摘要 | — |
| [HANDOFF.md](HANDOFF.md) | 单屏新会话交接卡（待决策项与当前优先动作） | 每次重要推进后覆盖刷新 | — |

---

## 自动化门禁

在仓库根目录执行：

```bash
python3 scripts/validate_harness.py
```

同一检查已配置为 GitHub Actions CI（[.github/workflows/harness-check.yml](../.github/workflows/harness-check.yml)），所有 Push 与 PR 自动执行。
