# ADR-002：保留内部统一入口，解耦 Manager、Core 与原生执行（R4）

- **状态**：`Accepted`
- **日期**：2026-11-16（2026-12-07 纳入高可靠底座主线）

## 背景
早期单机多引擎原型存在入口、调度、执行状态与旧 Web 后端紧耦合的问题，导致单引擎过载级联影响全局、长尾任务卡死难以真正取消、缺乏跨节点自动续传与全链路追踪能力。

## 决策
1. **保留内部统一 WebUI 体验与现有业务合同**，新对话创建新 Session、同对话追问沿用原 Session。
2. **解耦四层职责**：Portal 受理与身份权限 → Agent Manager 唯一调度权威（经独立端口契约适配 Paperclip 等调度底座，避免业务代码强绑定上游内部实现）→ Agent Core 记录执行事实与并发状态 → **Hermes 原生隔离执行**（禁止经旧 Web 后端间接启动）。
3. **高可靠硬门槛**：采用外宽内严超时预算、`lease + fencing_token` 状态机对账与真取消穿透、按引擎独立容器资源硬配额与 OTLP/Phoenix 旁路追踪。

## 后果
- 实现崩溃自动续传（目标 `RTO ≤ 60s`）与无感滚动发版（`RTO = 0s`）；外部参考实现与内部落地手册维护于 [`TaurusExpertSystem/docs/r4/`](https://github.com/mamingdi07-dot/TaurusExpertSystem/blob/dev/manager-core-20261116/docs/README.md)。
