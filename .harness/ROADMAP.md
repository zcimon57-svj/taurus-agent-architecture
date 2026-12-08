# 演进路线图与执行节奏（ROADMAP）

本路线图采用 **「MVL 首圈点火 → 双紧迫并行止血与 ContextBase 切换 → 五大模块小飞轮固化与多引擎复制」** 三阶段递进，确保每一步都有可验证的业务净收益。

---

## 阶段 1｜MVL 最小可运行正循环点火（5–7 天）

- **目标**：用最低改造成本跨过可用性生死线、埋下不可再生的故障快照，并在 `1 个主力引擎 × 1 个高频症状域` 跑通第一圈完整闭环。
- **核心动作**（详设见 [09-mvp-loop-bootstrap.md](../docs/architecture/09-mvp-loop-bootstrap.md)）：
  1. **Day 1–2 全引擎薄护栏止血**：知识库 `12s` 硬超时降级（0 重试）+ MCP/Run 预算收尾 + 首跳 CMDB 物理路由强纠偏 + 末跳 `τ_cap ≤ 0.45` 缺证封顶与高危写操作硬剥离。
  2. **Day 2 埋下第 0 秒旁路黑匣子（Flight Recorder）**：Fail-Open 异步冻存 6–8 个瞬时内存视图（实例 60s 防抖、0 阻塞主链）。
  3. **Day 3–4 单点打穿制造环**：导出靶向错单与会诊记录 → `counterfactual-localize` 定界 → `distill-compile` 四态提纯 → 重写为 Anthropic 三级渐进披露 Skill（`≤ 200 行`）并过 `skill-lint`。
  4. **Day 5–7 离线虚拟回放 + 在线影子净胜上线**：在已恢复故障上通过 `VirtualMCPReplayGateway` 跑三集防过拟合消融（靶向集 + 同症状异根因对抗集 + Holdout），再经共享缓存只读影子伴飞净胜后拨动指针上线。

---

## 阶段 2｜双紧迫方向止血 + ContextBase 双写切换（W1–W2）

- **紧迫方向 1（高可靠与 RTO · [#1](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/1)）**：
  - 全链路超时与三态熔断器、确定性状态机 + `RunReconciler` 清零僵尸单、真取消穿透、机机账号双缓冲续期、R4 解耦底座集群灰度（崩溃自动续传 `RTO ≤ 60s`，滚动发版 `RTO = 0s`）。
- **紧迫方向 2（十大核心缺陷清零 · [#3](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/3)）**：
  - 端到端输出链路与“人话”结构化卡片重构、跨引擎路由错配清零、MCP 高频报错与白屏化原子命令红队上线、巨型单文件 Skill 瘦身 ≥ 65%、咨询/诊断知识分池清洗、Oncall 原位结单拉升工单关联率至 `≥ 60%`。
- **ContextBase 双写切换专项（[#10](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/10)）**：
  - 仅接入 **Knowledge Bank**（精选诊断文档按需开 Wiki）与 **Governed Skill Space**（彻底剔除 Memory 模块）；
  - 首批以 **TaurusDB + MySQL** 执行 WeKnora 主写 + ContextBase 异步双写（Fail-Open）与 `weknora | dual_read | contextbase` 10 秒一键回切切换。

---

## 阶段 3｜五大模块小飞轮固化与全引擎规模复制（W3+ 持续演进）

- **固定专题编制（Pod 1–Pod 7）**：从救火式单点修补升级为五大模块独立小飞轮持续运转（路由护栏 / MCP 网关与沙箱 / 知识四态提纯与多引擎共享 / 三级渐进 Skill 治理 / 共同底座与观测）。
- **四步生产实证铁律常态化**：所有策略优化 PR 强制具备《问题存在性实证卡》+ 单变量三集消融 + 共享缓存影子净收益账本。
- **全引擎低成本扩面与告警联动**：按 `engine_manifest` 模板化批量复制至 PG / DCS 及全量数据库引擎；接入监控告警自动预诊断（面对大告警洪峰平滑限流排队）。
