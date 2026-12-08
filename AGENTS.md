# Agent 协作与 Harness 工程规约（AGENTS.md）

本仓库是 Taurus 智能运维专家系统的**共享架构与规划真源**。所有人类协作者与 AI Agent 在本仓工作时，必须严格遵守以下轻量化、防膨胀与安全边界规约。

---

## 一、接手与阅读顺序

新会话开始任何任务前，按以下顺序读取（通常 < 1 分钟）：

1. [README.md](README.md) — 仓库总导航、竞争力主线与仓库/Issue 映射
2. [.harness/STATE.md](.harness/STATE.md) — 当前各专题推进快照与下一步
3. [.harness/ROADMAP.md](.harness/ROADMAP.md) — 阶段演进路线与双紧迫节奏
4. [.harness/HANDOFF.md](.harness/HANDOFF.md) — 若需续接上一会话的特定任务
5. 进入具体目标文档（`docs/architecture/`、`docs/plans/`、`docs/playbooks/` 或 `docs/adr/`）

---

## 二、固定架构边界

- **五大一级模块永久固定**：`业务接入`、`Agent Manager`、`Agent Core`、`知识平台`、`MCP 接口`（详见 [ADR-001](docs/adr/ADR-001-five-module-architecture.md)）。人员分工、模型供给、评测与运维基础设施不得另立为一级业务模块。
- **多仓职责不越界**：本仓只承载**纯文本架构设计、ADR、方法论与活跃规划**；产品运行代码归 `TaurusExpertSystem` / 内部现役仓，评测执行引擎与考题归 `taurus-eval`，知识与 Skill 平台底座归 `ContextBase (RSIXDB/hindsight)`（详见 [.harness/REPO-TOPOLOGY.md](.harness/REPO-TOPOLOGY.md)）。

---

## 三、四大防膨胀与安全铁律（自动化门禁强制校验）

### 1. 入口覆盖更新制（严禁顶部无限追加日志）
- `README.md`（≤ 210 行，含 As-Is/To-Be 架构图）、`AGENTS.md`（≤ 120 行）、`.harness/STATE.md`（≤ 140 行）**永远只描述此刻生效的状态**。
- 发生更新时**直接覆盖修订对应条目**，严禁在文件顶部按日期无限堆叠“更新记录”。
- 阶段性变更记一行到 [.harness/CHANGELOG.md](.harness/CHANGELOG.md)；重大架构决策变更在 `docs/adr/` 新建 ADR 并标记旧 ADR 为 `Superseded by`。

### 2. 纯文本轻仓红线（严禁重二进制与过程草稿）
- 禁止提交 `> 2MB` 的任意文件。
- 禁止提交 `.pptx`、`.pdf`、`.mp4`、`.webm`、`.sqlite`、`.db`、`.zip`、`.tar.gz` 等二进制产物、批量演示草稿目录或逐页预览图。示意图优先使用 Mermaid 或精炼 ASCII/SVG。

### 3. 零个人隐私、零本地实验现场、零内部原始导出
- 严禁写入本机绝对路径（个人主目录路径）、本机调试端口（`127.0.0.1` 端口）、凭据/密钥、个人原始聊天会话归档或本地多容器 POC 过程记录。
- 严禁写入未抽象的内部原始运行导出表、真实工单片段、原始内部校准 dump 或同事个人真实姓名；人员统一以**专题角色/Pod 槽位**表述。

### 4. 状态标签严格分离
- 必须清晰区分四类状态，严禁混写：
  - `DESIGN_SPEC`：架构设计与验收规格已定稿
  - `EXTERNAL_E2E_VERIFIED`：外部仿真或独立评测仓（如 `taurus-eval`）自动化验证通过
  - `NOT_RUN`：内网生产环境尚未接线或尚未完成现场签收
  - `PROD_VERIFIED`：已完成内网生产环境实测并留存签收证据

---

## 四、修改与提交前必跑门禁

每次修改文档或规划后，提交前必须执行：

```bash
python3 scripts/validate_harness.py
```

门禁自动校验：**必需骨架完整性、入口行数上限、Markdown 相对断链、禁止文件类型与体积上限、隐私/本机路径/内部原始导出红线扫描、CSV 结构完整性**。仅在全部 `PASS` 后方可提交推送；同时保持仓库 `PRIVATE` 可见性不变。
