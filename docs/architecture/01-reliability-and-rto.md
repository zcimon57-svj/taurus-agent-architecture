# 01｜紧迫方向 1 专项设计：服务与各组件高可靠、成功率拉升与 RTO 压降方案

- **文档编号**：`ARCH-20261207-01`
- **战略定位**：**紧迫方向 1（P0 最高紧迫）统筹设计** + 长期高可靠运行时底座（连接现网止血与贵阳 R4 集群演进）
- **映射一级模块**：`Agent Manager`、`Agent Core`、`MCP接口`、`知识平台`
- **固定专题归属**：**Pod 1｜高可靠运行时与底座设施组**（1–2 名后端/云运维固定专人）
- **状态**：`DESIGN_SPEC`（外部 R4 候选已有本地验证证据；内部现网止血与贵阳集群验收为 `NOT_RUN`）

---

## 〇、本模块工程攻关七要素总卡（优先级：`P0-2 · Wave 1 现网止血优先`）

| 维度 | 具体工程落点（不讲空话） |
|---|---|
| **1. 硬目标** | 服务可用率 `≥ 99.9%`，非用户主动取消异常中断率 `< 1.0%`，滞留 `> 300s` 僵尸单 `= 0`；WeKnora `12s` 硬熔断降级（0 重试）不拖死 MCP；进程崩溃自动续传 `RTO ≤ 60s`，滚动发版 `RTO = 0s`，云 PG 切换 `RTO ≤ 2 min`，旁路黑匣子/影子对主链 `0ms` 阻塞。 |
| **2. 历史架构（As-Is）** | Portal + 单 Worker + 独立 PG + 多引擎容器 + WeKnora 共挤单机；下游缺硬超时预算；无 `lease / fencing_token` 巡检对账；取消仅改 DB 状态不穿透杀底层进程；依赖个人短期 Token。 |
| **3. 目标架构（To-Be）** | **当前核心攻关（P0-2）**：在现网低侵入套入**外宽内严超时预算（总 210s / 检索 12s / MCP 15–25s / 175s 预算收尾）+ 三态熔断器 + `RunReconciler` 僵尸单巡检 + 真取消穿透 + 旁路四闸隔离**；中长期按需借鉴外部参考仓 [`TaurusExpertSystem/docs/r4/`](https://github.com/mamingdi07-dot/TaurusExpertSystem/blob/dev/manager-core-20261116/docs/README.md) 的集群续传机制（`P2` 后置参考，不抢占当前主线）。 |
| **4. 遇到过的真实问题** | 知识库百秒级长尾超时拖死整单；高比例 `cancel_requested / reconciling / interrupted` 僵尸单；个人 Token 过期触发批量 401；`finish_reason == "length"` 静默截断；单机单引擎打满内存连带拖垮全平台。 |
| **5. 单点解决能做什么 & 已改进什么** | • **单点可解**：先在现网代码里加 12s 检索超时、175s 预算收尾和 `reconciling` 定时清理，1–2 天即可止血大面积卡单。<br>• **单点天花板**：不完成 R4 双持久边界与容器资源硬隔离，单机挂了还是全停、双节点并发仍会重复启动。<br>• **已改进**：外部参考仓已完成 R4 双 Manager 接管、持久 Outbox、Core PG 执行权账本与 20 项缺陷修复；`taurus-eval` 已实现 Fail-Open 防抖 `FlightRecorder` 与影子熔断器。 |
| **6. 整体系统怎么彻底解决** | `portal.runs` 扩 `lease_owner / lease_expires_at / fencing_token / cancel_state` 字段 + 10s 心跳续租 + 15s `RunReconciler`；业务与 Paperclip 调度解耦并按引擎容器硬配额部署；上线 `CredentialKeeper` 双缓冲机机账号续期；按 `DCS → PG → MySQL → TaurusDB` 分批切流。 |
| **7. 本模块小飞轮 vs 整体大飞轮** | • **本模块小飞轮**：每次调度/运行时/上游组件升级自动跑混沌故障矩阵（慢检索注入、CLI 挂死、`kill -9` 续传、滚动发版、单容器 OOM、PG 主备切），守住稳定性底线。<br>• **整体大飞轮**：本模块过生死线后提供稳定流量、无反噬第 0 秒黑匣子采集、共享缓存影子伴飞与 10s 原子回滚，是质量大飞轮能转起来的物理前提。 |

---

## 一、现状痛点基线与根因解剖

根据 2026-12-01 内部生产运行实测数据，当前系统在**服务稳定性、端到端执行成功率与故障恢复时间（RTO）**上存在五大致命风险：

1. **高比例长单卡死与用户被迫取消**：高并发与长尾慢下游场景下，运行记录易出现较高比例的 `cancel_requested`、`reconciling`（对账悬停）、`cancelled` 与 `interrupted` 异常中断，严重损害一线值班信任。
2. **下游慢依赖无熔断，单点拖死全局**：`errors.log` 实锤 **WeKnora 检索出现 300s 超时**，部分 MCP 工具出现 `DOWNSTREAM_TIMEOUT`；当前缺乏组件级硬超时与优雅降级，一个非致命知识查询超时即可把整单拖入 5 分钟假死。
3. **单机紧耦合过载与发版中断高 RTO**：现网 8 组引擎 Hermes 容器、WeKnora 与 PostgreSQL 共跑在单台 **16C32G 虚拟机**上且负载逼近上限；发版只能抢凌晨窗口，一旦 Worker/WebUI 进程重启或机器抖动，在途 5–10 分钟长任务缺乏原子续传，RTO 依赖人工介入（数十分钟级）。
4. **个人账号 Token 过期引发批量鉴权雪崩**：部分运维 MCP 仍依赖个人账号定期刷新 Token，一旦过期未及时发现即触发整类工具连续 `401/403` 失败。
5. **输出截断与取消语义不一致**：模型层存在 `truncated by the output length limit` 静默截断；Portal 侧点击取消与底层 Hermes Core 实际停止未完全闭环（外部 R4 实测已识别“Manager 取消 ≠ Core 原生停止”问题）。

---

## 二、目标 SLA、成功率与分级 RTO / RPO 指标体系

| 指标类别 | 具体指标定义 | 现网估算基线 | Phase U（W1–W2 紧迫止血目标） | Phase F（贵阳集群全切目标） |
|---|---|---|---|---|
| **端到端系统成功率** | `1 - (系统未捕获失败 + reconciling滞留>10m + 无故interrupted) / 总受理Run数` | ~88%–91% | **≥ 98.5%** | **≥ 99.5%** |
| **慢依赖隔离能力** | WeKnora / 单个非核心 MCP 超时或 5xx 时，主诊断链路存活并完成率 | 常拖死整单 | **100% 降级存活（12s 内切走）** | **100% 熔断快返（< 50ms 跳过已熔断源）** |
| **P95 诊断总耗时** | 四大主力引擎端到端首答完成耗时（P50 / P95） | P50 ~3m / 长尾 >5m | **P50 ≤ 150s，P95 ≤ 240s** | **P50 ≤ 120s，P95 ≤ 180s** |
| **Worker / Core 进程崩溃 RTO** | 单进程 OOM/`kill -9` 到新实例自动认领并在原检查点续传的时间 | 人工恢复 / 悬停 | 现网守护自动拉起 + 终态兜底 **≤ 90s** | 云 PG 原子 `claim` 自动续传 **RTO ≤ 60s，RPO = 0** |
| **滚动发版升级 RTO** | 应用/Skill/配置升级期间服务不可用时长与在途任务丢失数 | 凌晨停机窗口 | 低峰排空停接新单 **0 丢单** | 双活滚动排空 **RTO = 0s，在途中断 = 0** |
| **宿主 VM / 云 DB 故障切换 RTO** | 单台计算节点宕机或云 PG 主备切换后业务恢复正常受理的时间 | 单点无跨机冗余 | 贵阳单引擎灰度演练达标 | 多节点跨宿主接管 **RTO ≤ 2 min，已落库任务 RPO = 0** |

---

## 三、详细技术实现方案

### 3.1 全链路分级超时预算与熔断降级状态机（Phase U 现网立即实装）

严禁下游组件超时大于或等于外层 HTTP/队列超时。按“外宽内严、逐层留余量”原则写死代码级硬预算：

```text
[用户/渠道端总预算: 240s (流式心跳每 5s 保活)]
  └── [Manager / Orchestrator 单 Run 硬预算: 210s]
        ├── [Stage 1: 路由 + CMDB 版本锚定] ── 硬超时 3s (超时降级用请求显式参数)
        ├── [Stage 2: 知识平台检索 (WeKnora/ContextBase)] ── 单次硬超时 12s, 最多重试 0 次!
        │     └── 触发超时/5xx ──▶ 写入 Warn 事件 `KB_DEGRADED_TIMEOUT`, 立即释放继续执行 MCP 取证!
        ├── [Stage 3: Agent 调查循环 (最多 8 轮 Tool Step, 累计硬预算 150s)]
        │     ├── 单次 LLM 推理首字超时 (TTFT): 15s, 整轮生成超时: 45s (超限自动切备用 MaaS 通道重试 1 次)
        │     └── 单次 MCP 工具调用: 常规 API 15s / 重型日志或聚合查询 25s (底层进程组强杀)
        └── [Stage 4: 证据护栏校验 + 最终报告合成 (预留保底预算 35s)]
              └── 当累计耗时达 175s 时，Harness 强制注入 `BUDGET_WRAP_UP` 信号：禁止再发起新工具，基于已得证据 + 未完项清单立即收尾输出!
```

**组件级三态熔断器（Circuit Breaker）实现规格**：
- 在 MCP Gateway 与知识客户端内置滑动窗口熔断器（基于 60 秒窗口、最少 10 次请求）：
  - `CLOSED`（正常）：当某下游端点（如 WeKnora 或某组 OPS API）超时/5xx 比例 **≥ 50%**（或连续 5 次超时），跳变为 `OPEN`；
  - `OPEN`（熔断快返，持续 30s）：期间所有对该下游的调用 **0ms 直接返回标准结构化状态 `UPSTREAM_CIRCUIT_OPEN`**，彻底释放工作线程与连接池；
  - `HALF_OPEN`（半开探活）：30s 后放行 1 个真实探测请求，成功则回 `CLOSED`，失败则重置 30s `OPEN`。
- **修复 `truncated by the output length limit`**：
  - 将最终报告生成轮次的 `max_tokens` 显式配置提升至 `8192`（与 Prompt 瘦身配合确保上下文余量充足）；
  - 代码层检测 `finish_reason == "length"` 时，严禁把半截残文直接标 `COMPLETED`，自动触发一次轻量续写收尾或显式追加完整性告警框并标 `DEGRADED`。

### 3.2 根治 `reconciling / interrupted` 僵尸单：确定性状态机与后台 Reconciler

定义全局唯一合法的 `portal.runs` 有限状态机（FSM），**任何状态下不允许无限期驻留中间态**：

```sql
-- 核心运行租约与围栏字段扩展（兼容现网 PG 与贵阳云 PG）
ALTER TABLE runs
  ADD COLUMN IF NOT EXISTS lease_owner       VARCHAR(64),
  ADD COLUMN IF NOT EXISTS lease_expires_at TIMESTAMPTZ,
  ADD COLUMN IF NOT EXISTS fencing_token    BIGINT NOT NULL DEFAULT 1,
  ADD COLUMN IF NOT EXISTS cancel_state     VARCHAR(24) DEFAULT 'NONE', -- NONE | REQUESTED | CORE_ACKED
  ADD COLUMN IF NOT EXISTS terminal_code    VARCHAR(32);                -- OK | DEGRADED_PARTIAL | USER_CANCELLED | STEP_BUDGET_WRAPUP | INFRA_FAILED
```

1. **心跳续租协议**：活跃执行中的 Worker/Core 每 **10 秒** 执行一次原子续租（`lease_expires_at = NOW() + INTERVAL '35 seconds'`），同时检查 `cancel_state == 'REQUESTED'`。
2. **真取消穿透（解决 Manager 取消 ≠ Core 停止）**：
   - 用户点取消 → Portal 置 `cancel_state = 'REQUESTED'` 并调 Core `POST /v1/runs/{run_id}/cancel`；
   - Core 收到取消或心跳发现 `REQUESTED` → 向当前活跃子进程组发送 `SIGTERM`（3 秒未退发 `SIGKILL`），终止后续 LLM 请求，持久化已采证据摘要并将状态置为 `CANCELLED (USER_CANCELLED)`。
3. **后台巡检对账器（`RunReconciler`，每 15 秒扫描一次）**：
   - 扫描条件：`status IN ('RUNNING', 'DISPATCHING', 'RECONCILING') AND lease_expires_at < NOW()`；
   - 处置逻辑：
     - 若重试次数 `< 1` 且非用户取消：使用 `UPDATE runs SET status='RECOVERING', fencing_token = fencing_token + 1, lease_owner = :self, lease_expires_at = NOW() + '35s' WHERE run_id = :id AND fencing_token = :old_token` 原子抢占，携带已持久化的 `evidence_chain` 从断点续跑；
     - 若已超最大恢复次数或总存活时间 `> 260s`：强制收敛为明确终态 `DEGRADED`（若已有部分有效证据可生成降级报告）或 `FAILED (INFRA_RECONCILE_TIMEOUT)`，更新前端状态并发送值班告警——**彻底实现 `reconciling` 滞留超过 3 分钟的僵尸单 = 0**。
4. **旧节点迟到写拦截（Fencing）**：所有结果回写与事件追加 SQL 强制带 `WHERE run_id = :id AND fencing_token = :token`；失联后复活的旧进程所持旧 `fencing_token` 写库影响行数为 0，立即自毁退出。

### 3.3 机机账号凭据中心与无感轮换守护（根治鉴权断链）

1. **全量盘点清零个人 Token**：将现网所有依赖个人登录态刷新的 MCP 上游接口列清单，优先切换内部机机账号（M2M AppKey/Secret 或服务证书）。
2. **双缓冲自动续期守护（`CredentialKeeper`）**：
   - 内存中维护 `active_token` 与 `standby_token`，在 TTL 到期前 **20% 时间窗（且不少于 15 分钟）** 后台异步刷新；
   - 刷新连续失败 2 次立即触发高优 WeLink 运维告警（此时旧 Token 仍有效，留出 ≥ 10 分钟人工处置窗口，实现现网 **0 鉴权中断**）。

### 3.4 旁路数据采集（第 0 秒黑匣子）与在线影子伴飞（Shadow Mode）的防反噬隔离护栏

为支撑深水区离线评测与收益验证，系统引入「进单第 0 秒旁路瞬时快照（`Flight Recorder`）」与「10%–20% 流量活故障只读影子伴飞」，高可靠底座必须通过 **四道硬隔离闸门** 确保旁路 **0 拖慢主链、0 压垮被诊断实例**：

1. **异步独立工作池与 `Fail-Open` 零阻塞（0ms 主链等待）**：
   - 主链路受理 `M2_ACTIVE_DIAGNOSIS` 请求后，仅向本地有界内存通道投递一条异步事件（耗时 `< 0.5ms`）即刻进入正常诊断；若旁路队列已满（`queue_depth > 64`）或采集异常，**直接静默丢弃并记 Prometheus 计数器，绝对禁止 `await` 阻塞主诊断协程**。
2. **实例级 60 秒幂等防抖（`Instance-Window Deduplication`）**：
   - 应急大群或告警风暴期间，同一故障实例常在 1 分钟内被多人/多告警连发 5–10 单；旁路采集器强制按 `redis.set("fr_lock:{instance_id}", uri, nx=True, ex=60)` 去重——**60 秒窗口内同一实例仅执行 1 次快照采集**，后续并发单直接关联复用同一份 `snapshot_uri`。
3. **严格只读轻量预算（单实例并发 = 1，总硬超时 5s）**：
   - 第 0 秒快照束仅允许包含元数据与内存状态视图（如 `processlist / pg_stat_activity / slave status`，严禁在旁路跑全表扫描或拉取百兆大日志文件），单次旁路采集总硬超时 `5,000ms`、单包压缩体积上限 `256KB`。
4. **在线影子伴飞（`Shadow Mode`）共享缓存与过载自动熔断**：
   - 影子候选版本与线上主版本共享同一请求周期的 **`Read-Through MCP 结果缓存`**（主链已查过的同一工具同参数，影子链 0 网络开销直接读内存缓存，绝不向生产实例发重复查询）；
   - 影子链多调的差异化只读工具走低优令牌桶（全局限 `≤ 5 QPS`）；一旦现网主队列排队任务数 `> 10` 或宿主 CPU `> 75%`，**自动熔断暂停全部影子伴飞任务**，100% 算力保生产主链。

### 3.5 贵阳集群高可靠部署拓扑与平滑切流（Phase F 并行推进）

直接复用外部已通过 20 项正确性修复与本地多节点验证的 **R4 解耦交付包**（见 [STATE.md](../../.harness/STATE.md)），在贵阳已获批资源落地生产集群：

- **节点与资源隔离拓扑**：
  - **数据持久层**：贵阳内部**云数据库 PostgreSQL（主备高可用 + 自动备份 PITR）** + 内部云对象存储（会话材料与图片）；
  - **控制与接入层（无状态多副本，≥ 2 实例跨 VM）**：`Portal API` × 2 + `Paperclip / Manager Worker` × 2（共享云 PG 队列原子 `claim`，任一实例挂掉另一实例 15–35s 租约到期自动接管）；
  - **执行与工具层（按引擎容器硬配额隔离）**：每个数据库引擎独立 `Core + Hermes` 容器（配置 Docker `cpus`、`memory`、`pids-limit` 内核上限，例如单引擎容器 `memory=4g, pids-limit=256`，彻底杜绝单一引擎慢查询或 CLI 泄漏打爆整机）；`MCP Gateway` 独立双副本部署。
- **三步零事故切流方案**：
  1. **Step 1（W1–W2）**：现网 16C32G 先上 3.1/3.2 超时熔断与 Reconciler 止血补丁；同时贵阳拉起完整新集群，用 **DCS（或 PG）单引擎**开启影子流量/灰度实跑 ≥ 48h 并完成混沌故障演练；
  2. **Step 2（W3）**：执行存量会话与历史材料离线增量同步预演（核验旧会话在贵阳新链可正常查看与续问）；
  3. **Step 3（W3–W4）**：按 `DCS → PG → MySQL → TaurusDB` 顺序低峰切流，每切一个引擎观察 48h，入口 Nginx/网关保留一键秒级切回旧节点开关。

---

## 四、工程工作量拆解与人员锁定

| 阶段 | 子任务项 | 预估工时 | 固定负责人槽位 |
|---|---|---:|---|
| **Phase U（紧迫止血 · W1）** | U1.1 WeKnora 12s / MCP 15–25s / Run 210s 硬超时、预算收尾与三态熔断器 | 2.0 人天 | Pod 1 主责 + Pod 5/6 协同 |
| **Phase U（紧迫止血 · W1）** | U1.2 `runs` 租约状态机、`RunReconciler` 僵尸单清零与真取消穿透修复 | 2.5 人天 | Pod 1 主责 |
| **Phase U（紧迫止血 · W1–W2）** | U1.3 个人 Token 盘点切机机账号 + `CredentialKeeper` 提前续期告警 | 2.0 人天 | Pod 1 + Pod 5 |
| **Phase F（贵阳底座 · W1–W2）** | F1.1 贵阳云 PG + R4 多副本集群部署、容器 cgroup 隔离与单引擎灰度跑通 | 5.0 人天 | Pod 1 专人连续推进 |
| **Phase F（演练与全切 · W3–W4）** | F1.2 8 场景混沌故障演练签收 + 存量历史迁移预演 + 四引擎分批平滑切流 | 6.0 人天 | Pod 1 主责 + PM 协调窗口 |

---

## 五、可执行硬验收标准矩阵（REL-AC）

所有验收必须在测试/灰度或生产环境留下原始日志、时间戳与监控截图回执，严禁口头确认：

| 验收编号 | 验收场景与具体操作方法 | 硬达标判定标准（Pass / Fail） |
|---|---|---|
| **REL-AC-01** | **WeKnora 300s 慢响应故障注入**：用 `tc netem` 或 Mock 让 WeKnora 延迟 300s 无响应，并发提交 10 条真实诊断请求 | 10 条请求均在 **12s ± 1s** 切断知识等待、记录 `KB_DEGRADED_TIMEOUT`，100% 继续完成 MCP 取证并输出有效报告；连续 5 次后触发熔断器快返（< 50ms） |
| **REL-AC-02** | **MCP 下游挂死与子进程清理压测**：模拟某 CLI 型 MCP 卡死不退出，触发 10 次调用超时 | 每次均在设定超时（15s/25s）内返回结构化 `UPSTREAM_TIMEOUT`，超时后 **3 秒内容器内残留孙进程/僵尸进程数 = 0** |
| **REL-AC-03** | **无终态僵尸单清零验证**：上线 `RunReconciler` 后连续观察现网 7 天 `portal.runs` 表 | 状态停留在 `RUNNING / RECONCILING` 超过 300 秒的滞留记录数 **= 0**；非用户主动取消的异常中断率 **< 1.0%** |
| **REL-AC-04** | **用户真取消端到端穿透测试**：发起重型诊断进入第 2 轮工具调用时点击页面“取消”按钮 | **≤ 5 秒**内前端状态变为 `CANCELLED`，且后台核实对应 Hermes Core 停止后续模型与 MCP 新调用（后续新增 `tool_started` 事件数 **= 0**） |
| **REL-AC-05** | **Worker / Core 进程崩溃自动续传 RTO 实测**：在贵阳集群任务执行至第 3 轮取证时，对活跃 Worker 或 Core 执行 `kill -9` | 备用节点在租约到期后自动抢占 `claim`，**RTO ≤ 60 秒**恢复执行并最终成功产出报告；旧 `fencing_token` 模拟迟到回写 **100% 被数据库拒绝** |
| **REL-AC-06** | **滚动发版零中断实测**：在持续每 15 秒注入 1 条诊断请求的负载下，执行 Portal API 与 Manager Worker 滚动重启换包 | 全部在途与新发请求 **100% 成功完成，0 HTTP 5xx 报错、0 丢单（RTO = 0s）** |
| **REL-AC-07** | **单引擎容器资源爆炸隔离测试**：在 `PG` 引擎容器内故意打满内存/PID 上限 | 仅该容器受限于 cgroup 配额触发局部保护，同机/同集群 `TaurusDB / MySQL / DCS` 诊断延迟波动 **< 10%，0 级联故障** |
| **REL-AC-08** | **云数据库 PG 主备切换恢复测试**：在贵阳灰度环境触发一次云 PG 强制主备闪断切换 | 连接池自动重连，短暂抖动后服务自动恢复正常受理与续传，**业务级 RTO ≤ 2 分钟，已受理任务 RPO = 0** |
| **REL-AC-09** | **凭据过期提前预警演练**：人为注入一张剩余有效期 10 分钟且刷新接口返回 500 的测试凭据 | **60 秒内**准确触发高优运维告警，且在剩余有效期内现网请求仍使用缓存有效 Token **0 报错** |
| **REL-AC-10** | **输出长度截断防护验证**：构造超长证据表诱导触发模型输出长度上限 | `finish_reason == "length"` 被 100% 捕获并收尾/标记降级，前端**绝不出现断在半句话或未闭合 Markdown 代码块的残损页面** |
| **REL-AC-11** | **第 0 秒旁路黑匣子防抖与零反噬压测**：对同一故障实例在 10 秒内并发涌入 20 条诊断单，并人为将对象存储置为超时不可达 | 20 条并发单对目标实例仅触发 **1 次**快照采集（19 次命中 60s 防抖复用）；对象存储故障期间主诊断链路 **100% 正常完单，P95 延迟增幅 < 30ms** |
| **REL-AC-12** | **影子伴飞过载自动熔断实测**：开启 20% 影子伴飞流量，随后人为注入突发主链排队积压（`queue > 10`） | 保护开关在 **≤ 5 秒**内自动暂停新影子任务创建，且影子运行期间对主链已调用的相同 MCP 工具实现 **100% 缓存命中（0 重复打库）** |

---

## 六、本专题四步生产实证落地要求

1. **存在性基线取证**：上线前导出过去 14 天 `portal.runs` 完整终态帕累托分布（量化 `cancel_requested / reconciling / interrupted / WeKnora>15s` 的精确占比与导致用户放弃的因果损失率）。
2. **控制变量与混沌验证**：在预发/贵阳灰度逐项执行 `REL-AC-01 ~ REL-AC-12` 故障注入剧本，保存故障注入时刻与自动恢复时刻的毫秒级日志回执。
3. **生产净收益账本**：对比止血补丁上线前 7 天 vs 上线后 7 天同口径生产流量，交付《端到端完单成功率净升幅、主动取消率净降幅、P95 耗时变化与实测 RTO 签收单》。
