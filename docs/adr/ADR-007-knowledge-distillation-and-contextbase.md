# ADR-007：知识治理采用四维分池、三源四态提纯，并以 Fail-Open 双写演进至 ContextBase

- **状态**：`Accepted`
- **日期**：2026-12-07（联动 ContextBase 双写切换专项 [#10](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/10)）

## 背景
把原始工单、聊天大群、FAQ 与多引擎文档不加清洗地直接混入向量库，会导致“衍生引擎知识饥饿”与“跨引擎/对客敷衍毒药知识污染”并存；同时旧知识平台难以原生支撑多库受控共享、按需 Wiki 编译与受治理 Skill 空间。

## 决策
1. **逻辑分池 + 四维正交共享网络**：物理隔离咨询知识池、诊断知识池与情景记忆池；跨引擎采用 `L0 云/OS`、`L1a 存储/管控底座`、`L1b 协议家族`、`L2 专属权威域` 四维 DAG，由统一检索网关实施意图剪枝（单次 ≤ 2 路）与 Chunk 级毒药硬过滤。
2. **三源脏语料四态提纯编译器**：对历史工单、群聊会诊（先解缠 + 末尾逆向锚定找转折点，早期错猜转负样本）、专家终端记录（强脱敏 + 折叠刷屏）统一清洗，拒绝烂尾与敷衍辞令，编译为 4 类结构化终态资产。
3. **平滑双写演进至 ContextBase（彻底剔除 Memory）**：专家系统仅接入 ContextBase 的 **Knowledge Bank**（精选高价值诊断文档按需编 Wiki）与 **Governed Skill Space**，彻底排除 Memory 模块；采用 **WeKnora 主写 + ContextBase 异步双写（Fail-Open）** 与检索网关 `weknora | dual_read | contextbase` **10 秒一键回切**机制，率先以 TaurusDB + MySQL 试点切流。

## 后果
- 零阻塞现网业务、可量化对比检索与诊断净收益、支持秒级无损回滚。
