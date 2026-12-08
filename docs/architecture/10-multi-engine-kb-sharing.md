# 10｜多引擎知识库“隔离 + 受控共享”四维正交架构设计

- **文档编号**：`ARCH-20261207-10`（关联 **[Issue #6](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/6)** · **[Issue #10](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/10)** · [06 知识治理与 ContextBase](06-knowledge-and-contextbase.md)）
- **状态**：`DESIGN_SPEC`（内网全量切换与生产验收为 `NOT_RUN`）

---

## 一、核心矛盾：为什么既不能“纯硬隔离”，也绝不能“平权大混库”？

面对多类数据库引擎（关系型 + NoSQL，涵盖共享底层存储或协议家族的衍生引擎），知识库组织面临一对经典矛盾：

1. **纯“1 引擎 1 物理库”硬隔离的代价**：衍生引擎（如 TaurusDB、GaussDB/openGauss、GeminiDB Redis）无法复用父协议族占 55%–65% 的通用排障语料（SQL 优化器、`EXPLAIN`、索引失效、MDL/行锁、连接数、通用错误码），出现严重“知识饥饿”。
2. **直接多库“平权混搜”的灾难**：一旦不做架构边界防护，直接混搜衍生引擎与标准父引擎知识库，涉及存算分离、只读延迟、备份恢复、本地盘 IO 或专有管控的架构红线题会被父引擎“毒药知识”严重污染（例如在存算分离引擎上误推标准 MySQL `SHOW SLAVE STATUS / relay_log / xtrabackup / 本地 SSD` 排查路径），且父引擎大库会从体量上淹没衍生引擎小库。

---

## 二、全局架构模型：四维正交知识挂载网络（DAG）+ 统一检索网关收口

多引擎知识关系不是简单的父子树，而是**四维正交的知识挂载网络（DAG）**，所有 Agent / Knowledge MCP / Skill 仅对接**外部统一知识网关（Overlay Retrieval Gateway）**，契约永久稳定：

```mermaid
flowchart TB
    L0["L0: 云基础设施 & OS & 通用运维域 (P2)\nVPC / 网络 / 安全组 / Linux OS / 监控 / 管控通用能力 (全量引擎共享)"]

    L1A["L1a: 共享管控 / 存储底座域 (P1)\n存算分离存储底座 (TaurusDB + GeminiDB)\n统一 RDS 管控底座 (RDS MySQL / PG)"]
    L1B["L1b: 协议 / 内核家族共享域 (P1)\nMySQL 协议族 (MySQL <-> TaurusDB)\nPG 协议族 (PG <-> GaussDB/openGauss)\nRedis 协议族 (DCS <-> GeminiDB Redis)\n独立族 (Mongo/Cassandra/Influx 跨族绝不互通)"]

    L2["L2: 各引擎专属权威域 (各引擎独立库, P0 永不合并)\n专属内核 · 参数/报错 · 源码/Spec · 差异避坑卡"]

    GW["外部统一知识网关 (Overlay Retrieval Gateway)\nPOST /v1/kb/retrieve\n意图剪枝 (单次<=2路) · 毒药硬过滤 · 配额保底 · P0加权 · Trace"]

    AG["各引擎 Agent Core / Knowledge MCP / Skill (契约永久不变)"]

    L0 --> L1A
    L0 --> L1B
    L1A --> L2
    L1B --> L2
    AG --> GW
    GW -->|"必查 P0 专属域"| L2
    GW -.->|"查存储/HA/备份: 只走 L1a 并硬阻断 L1b"| L1A
    GW -.->|"查 SQL/锁/命令: 只走 L1b + 毒药过滤"| L1B
    GW -.->|"查网络/OS: 只走 L0"| L0
```

---

## 三、全局四条架构铁律

1. **L2 专属权威库永不合并**：每个引擎永久保留最高权威的专属库（P0），专有内核机理、版本差异与避坑卡永不被共享库覆盖。
2. **协议族间严格硬隔离**：MySQL / PG / Redis / Mongo / Cassandra / Influx 等协议族间严禁跨族互通。
3. **意图剪枝防并发打挂（单次检索 ≤ 2 路）**：尽管一个引擎逻辑挂载 3–4 个域，但外部网关通过意图识别门控保证**每次查询最多只打 2 个库（P0 专属库 + 最多 1 个命中共享域）**：
   - 查 SQL / 锁 / 协议命令 → `L2 + L1b`
   - 查存储 / 复制 / 备份 / HA / 管控 → `L2 + L1a`（**硬阻断 `L1b`**，彻底防止标准单机引擎旧机理污染）
   - 查网络 / OS / 宿主机 → `L2 + L0`
4. **知识只提假设，MCP 实证一票否决**：凡来自共享层（P1/P2）的排查命令、参数或根因假设，必须经本引擎只读 MCP 工具现场核实，现场不支持的一律废弃。

---

## 四、三阶段平滑演进路线（零破坏 + 10 秒一键回切）

| 阶段 | 核心策略 | 底座侧（WeKnora → ContextBase） | 网关与 Agent 侧 | 回滚与门禁 |
|---|---|---|---|---|
| **阶段 1：零拆库试点** | 优先打通主力衍生引擎（TaurusDB + MySQL） | 现网知识库 0 源码改动、0 拆库 | 外部统一知识网关落地四重外层防线：① 提问侧意图门控；② 召回侧 Chunk 级毒药硬过滤；③ 配额保底 + P0 加权 + 来源徽章；④ 双位置差异锚点（常驻红线 + 原子差异避坑卡置顶） | `enable_shared_inheritance: false`，**10 秒无损回退** |
| **阶段 2：全引擎治本扩面** | 覆盖全部关系型与 NoSQL 引擎 | 按 `L0 / L1a / L1b / L2` 建清晰单真源库（SSOT 不留双份），落地入库分流与 RACI 权责 | 网关代码零重写，仅更新声明式路由配置依次放开各协议族；毒药过滤器退居兜底安全网 | 新引擎接入标准化，架构红线 0 污染 |
| **阶段 3：平滑切换 ContextBase** | 逐引擎迁入 Knowledge Bank + 按需 Wiki | 按 `L0 / L1a / L1b / L2` 建独立 Bank（**铁律：编译/归纳严禁跨 Bank 混合**，防把父引擎底层机理炼入衍生引擎）；支持 `excluded_engines` 硬预过滤与 `overrides_id` 覆写 | **Agent / MCP / Skill 零代码改造**：网关按引擎配置 `weknora \| dual_read \| contextbase`，双读过评测门禁后切流 | 保留 `weknora` **10 秒一键回切**（详执行见 [ContextBase 双写计划](../plans/contextbase-dual-write.md)） |
