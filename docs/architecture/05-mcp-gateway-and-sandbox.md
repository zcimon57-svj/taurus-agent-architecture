# 05｜视角 2.2B 详细设计：MCP 统一工具网关、Tool Search、CLI 安全沙箱与工具质量小飞轮

- **文档编号**：`ARCH-20261207-05`
- **战略定位**：**视角 2.2B（MCP 工具模块独立小飞轮）** + 紧迫方向 1/2（PG 高频工具报错清零、安全沙箱专项研发白屏 Linux 命令上线、CLI 僵尸进程与注入治理）
- **映射一级模块**：`MCP接口`
- **固定专题归属**：**Pod 5｜MCP 统一网关与安全沙箱专题**（1–2 名后端/系统研发固定专人 + 安全沙箱专项研发协同）
- **状态**：`DESIGN_SPEC`（内部改造与红队验收为 `NOT_RUN`）

---

## 〇、本模块工程攻关七要素总卡（优先级：`P0-4 · Wave 1–2 并行攻关`）

| 维度 | 具体工程落点（不讲空话） |
|---|---|
| **1. 硬目标（P0-4）** | ① 统一错误归一化，严禁吞错返回空数组 `[]`，高频报错压降至 `< 2.5%`，Top 10 故障工具重放通过率 `≥ 95%`；② 白屏化原子 Linux 诊断命令 100% 拦截 35+ 红队注入/路径逃逸攻击载荷并投产，大日志超时单 `15s` 内完单；③ 上线四引擎第 0 秒旁路瞬时快照束接口（单实例并发=1、总超时 `≤ 5s`）与监控/日志工具时间窗参数化（支撑时间旅行离线回放）；④ 两级 `Tool Search` 将单轮上下文常驻工具控制在 `≤ 15` 个，消除 80+ 工具扁平暴露的错调。 |
| **2. 历史架构（As-Is）** | 共享 MCP 服务与零散外部脚本封装并存；80+ 工具扁平全量塞入上下文；工具超时/401/EOF 常静默返回空列表；监控/日志工具时间窗写死 `now()` 无法历史回查；缺少受控服务端大日志过滤通道；仍存在个人 Token 刷新依赖。 |
| **3. 目标架构（To-Be）** | **唯一出站通道 `Taurus MCP Gateway`**（Agent Core 网络层禁止直连任何数据库/运维面）：内置① 机机身份双签名与只读权限校验；② `core_resident`（6–8 核心工具）+ 两级 `Tool Search`；③ 统一结构化错误信封 + 历史时间窗 `[start_time, end_time]` 路由重写；④ 白屏化原子 Linux 命令沙箱（Flag 白名单 + `os.path.realpath` 路径锁）与 SQL AST 只读拦截；⑤ 四引擎 T=0 瞬时快照束聚合接口。 |
| **4. 遇到过的真实问题** | ① PG 等引擎工具报错率偏高且报错被静默吞成空数组，导致模型误判“没有慢 SQL / 没有锁”；② 80+ 工具同时暴露造成近义工具混用和错参；③ 整份下载慢日志/错误日志动辄超时 EOF 并狂烧 Token；④ 工具写死查当前时刻，故障恢复后彻底无法做历史时间旅行回放。 |
| **5. 单点解决能做什么 & 已改进什么** | • **单点可解**：修 Top 10 故障工具的错参/EOF/空返，再把白屏化安全命令过红队上线，1 周内就能立竿见影减少工具报错与大日志超时。<br>• **单点天花板**：不做统一网关错误处理、两级 `Tool Search` 与时间窗参数化，每多接一个引擎工具数量就爆炸、错调回潮，且离线虚拟回放永远转不起来。<br>• **已改进**：白屏化原子 Linux 命令基础代码已开发待红队验收；`taurus-eval` 已实现 MCP 6 类失败帕累托审计器与 `FlightRecorder` 四引擎视图契约。 |
| **6. 整体系统怎么彻底解决** | 所有 Core 出站流量强制过 `Taurus MCP Gateway`；按 `12-evaluation-engineering-and-code-audit.md` 排查并改造全部吞错工具与写死 `now()` 的监控/日志工具；对接 `06` 册蒸馏管道，把三线专家高频终端查询持续封装为 0 推理成本的确定性 MCP 工具。 |
| **7. 本模块小飞轮 vs 整体大飞轮** | • **本模块小飞轮**：维护 `mcp-bench`（历史错参重放集 + 35+ 安全注入红队集），每次工具改版或新增工具 CI 自动跑契约与安全回归，同时持续把专家高频手动命令沉淀为标准工具。<br>• **整体大飞轮**：接收大飞轮反事实定界派出的“取证能力缺失/工具误导”工单，同时用 T=0 快照束与时间窗参数化为大飞轮提供可交互重放的数据底座。 |

---

## 一、现状量化痛点与根因剖析

1. **工具成功率不均衡、PG 故障率突出**：12-01 实测近 7 天工具调用超 4.6 万次，其中 **部分引擎（如 PostgreSQL）MCP 工具报错率偏高**，`errors.log` 高频出现 `DOWNSTREAM_TIMEOUT`、`TARGET_NOT_FOUND`、`INVALID_ARGUMENT` 及静默空数组返回（报错被吞导致 Agent 误判“无异常”）。
2. **80+ 工具扁平暴露引发注意力稀释与错调**：随着接入引擎增加，全量工具 Schema 一次性注入上下文消耗数万字符 Token，导致 `DeepSeek v4.1 Flash` 模型频繁出现跨引擎错调或近义工具混用。
3. **底层嵌套外部 CLI 存在五大生产顽疾**：大量内部运维能力并非标准 HTTP SDK，而是通过 `subprocess/exec` 包装内部 CLI，导致：① Shell 拼接命令注入隐患；② 并发请求共用 `~/.cli_config` 凭证串味；③ CLI `exit 0` 但正文打印 `Token expired` 的假成功；④ ANSI 颜色码与超长输出撑爆上下文；⑤ 超时断开后残留底层僵尸子进程打满单机资源。
4. **大日志检索缺受控白屏通道**：整份下载错误日志/慢日志动辄超时 EOF 且狂烧 Token；专项研发的白屏化原子 Linux 命令亟需完成防注入验收投产。

---

## 二、MCP 统一网关核心架构与详细实现方案

所有 Agent Core 容器**网络层禁止直连任何运维后端或数据库实例**，100% 流量经本网关（`Taurus MCP Gateway`）统一完成路由、鉴权、参数校验、沙箱执行与结果归一化。

### 2.1 标准工具元数据注册表（`tool_spec.yaml` 强制契约）
未补齐以下 7 个标准字段的工具，CI 门禁禁止注册入网：

```yaml
tool_name: pg_get_active_locks
version: "1.3.0"
engine_scope: ["postgresql"]                 # L1 硬过滤主键，严禁跨引擎可见
cloud_scope: ["public_cloud", "hcs"]
tier: "core_resident"                        # core_resident (常驻≤8个/引擎) | on_demand (走Tool Search)
intent_tags: ["lock_wait", "blocked_query", "ddl_hang", "connection_pileup"]
description: "查询 PostgreSQL 实例当前活跃锁等待链（pg_locks 关联 pg_stat_activity 只读视图）。"
not_for: "不要用本工具查历史已结束的死锁日志（请改用 pg_grep_error_log 检索 deadlock detected）；不要用于 MySQL。"
execution_backend:
  type: "cli_wrapper"                        # http_api | cli_wrapper | readonly_sql | linux_whitelist
  timeout_ms: 15000
  max_output_bytes: 32768
param_contract:
  instance_id: {type: "string", required: true, pattern: "^[a-zA-Z0-9_-]{16,64}$"}
  start_epoch_ms: {type: "integer", required: false, normalize_from_iso8601: true}
```

### 2.2 两级 `Tool Search` 动态工具发现与上下文减负架构
将单轮暴露给大模型的工具总数从 `80+` **硬压降至 `≤ 15` 个**（工具 Schema Token 消耗直降 ≥ 60%）：

1. **Level 1｜确定性作用域硬裁剪（0ms，网关前置执行）**：
   - 根据 `Canonical Trace` 首跳锁定的 `{resolved_engine_id, cloud_type}`，直接剔除所有不匹配工具（如排查 DCS 时，MySQL/PG/TaurusDB 工具 100% 物理不可见；若模型幻觉强调跨引擎工具，网关直接拦截并返回该引擎等价工具名）。
2. **Level 2｜常驻核心工具 + `search_tools` 混合按需加载**：
   - 每个引擎仅将最高频 **6–8 个基础必查工具**（实例拓扑、核心监控指标、活跃会话、错误日志摘要）设为 `core_resident` 默认挂载；
   - 其余长尾/专精工具统一收敛于元工具 `search_tools(intent_query, category?)`：内部采用 `BM25 关键词（匹配工具名/参数/错误码） + 意图标签精确加权 + 向量语义` RRF 融合，返回 **Top 5–7 个精准工具 Schema + 1 条合法调用样例** 动态注入本会话后续轮次。

### 2.3 公共安全执行底座一：`Public CLI Wrapper`（根治嵌套 CLI 五大顽疾）
封装统一库 `mcp_runtime/cli_executor.py`（或 Go 等价包 `pkg/cliexec`），**禁止业务工具各自调 `os.system / subprocess.Popen(..., shell=True)`**：

```python
# 核心安全与资源隔离不变量规格
class SafeCLIExecutor:
    def run(self, argv: list[str], req_ctx: RequestContext, spec: CLISpec) -> ToolEnvelope:
        # 1. 绝对禁止 Shell 解释器：强制 list[str] + shell=False + stdin=DEVNULL
        # 2. 请求级沙箱目录隔离：创建 /tmp/mcp_run_{run_id}_{call_id} (mode 0700)，
        #    注入独立 HOME / CLI_CONFIG_DIR 环境变量，执行完毕 finally 立即 shred/rmtree，0 并发串味！
        # 3. 独立进程组防僵尸泄漏：start_new_session=True (setsid)；
        #    一旦触发 timeout_ms，向整个 -pgid 发送 SIGTERM -> 等待 1.5s -> 发送 SIGKILL 强杀整棵子进程树！
        # 4. 流式输出清洗与硬限流：实时剥离 ANSI 颜色/控制符 (\x1b\[[0-9;]*[a-zA-Z])，
        #    stdout/stderr 累计超 max_output_bytes (默认 32KB) 立即停止读取并置 truncated=True。
        # 5. 双重判错防“假 exit 0”：即使 returncode == 0，只要输出命中 spec.auth_error_patterns
        #    (如 "401 Unauthorized", "token expired", "Connect timeout")，强制改判 UPSTREAM_AUTH_ERROR / TIMEOUT！
```

### 2.4 公共安全执行底座二：白屏化只读 Linux 命令沙箱 & SQL AST 只读网关
1. **白屏化原子 Linux 诊断命令安全规范（支撑白屏化安全命令模块投产）**：
   - **严格命令白名单**：仅允许只读受控子集 `grep`, `egrep`, `zgrep`, `ls`, `stat`, `head`, `tail`, `wc`, `cat`（带行数上限）及受限日志字段提取；**严禁 `bash/sh/python/perl/find -exec/sed -i/awk system()/curl/wget`**；
   - **参数级硬校验**：拦截一切以 `-` 开头但不在该命令允许 Flag 白名单内的危险选项；对文件路径参数先执行 `os.path.realpath()` 解析符号链接，强制校验真实路径前缀落在授权日志目录白名单（如 `/var/log/taurus/mysql/`、`/data/db_logs/`）内，任何 `../` 穿越或指向 `/etc/shadow`、私钥、配置文件的请求 **100% 拒绝并记安全审计告警**；
   - **防正则 ReDoS 与输出爆炸**：使用带超时保护的正则匹配（单次 ≤ 10s），默认强制附加最大返回 `≤ 200 行 / 32KB`。
2. **SQL AST 只读网关**：
   - 所有诊断 SQL 先经 AST 解析器（如 `sqlglot` / `pg_query`）校验语法树根节点：仅放行单条 `SELECT / SHOW / EXPLAIN`（禁 `INTO OUTFILE`、禁 `pg_sleep / dblink / lo_import` 等危险函数、禁分号多语句堆叠）；未带 `LIMIT` 的用户表查询自动重写注入 `LIMIT 200`，且强制路由至只读备机或受限监控账号。

### 2.5 统一返回信封与参数自愈契约（消灭静默空返与时区坑）
所有 MCP 工具统一返回结构化信封，严禁直接抛裸异常文本或把报错吞成 `[]`：
- `status_code` 枚举硬区分：`OK`（有数据）、`NO_DATA`（查询成功但该时间窗确无慢日志/死锁记录）、`PARTIAL_DATA`（部分分片返回）、`INVALID_ARGUMENT`（附带网关自动生成的合法参数示例与自动归一化的 `UTC+8 → epoch_ms` 提示）、`NO_PERMISSION`、`UPSTREAM_TIMEOUT`、`UPSTREAM_CIRCUIT_OPEN`。

### 2.6 支撑深水区离线评测的两大网关核心机制：第 0 秒瞬时快照束 & 时间旅行参数契约

为配合 [详设 03](03-macro-flywheel-and-release-gate.md) 彻底破解“故障现场恢复后瞬时内存态丢失、新策略调未录制工具报 `KeyError`”的难题，MCP 网关内置以下两项基础设施级能力：

1. **四大主力引擎「进单第 0 秒旁路瞬时快照工具束（`POST /internal/v1/flight-recorder/capture`）」**：
   - 当首跳判定进入 `M2_ACTIVE_DIAGNOSIS` 的第 0 秒，旁路协程一键调用本接口（不经过大模型、不占模型上下文！），网关并发拉取该引擎最易随故障恢复而湮灭的 **5–6 个极轻量内存只读视图**（硬超时 `2.5s`、Gzip 压缩后 `~30–80KB`）直写对象存储：
     - **`MySQL / TaurusDB` 快照束**：`mysql_get_replication_status`、`mysql_get_processlist`（截断 SQL 文本至前 512 字符防体积膨胀）、`mysql_get_innodb_trx_and_locks`、`mysql_get_innodb_metrics`、`mysql_get_global_status_key_counters`、（TaurusDB 附加 `taurus_get_sal_pageserver_queue`）；
     - **`PostgreSQL` 快照束**：`pg_get_stat_activity`、`pg_get_locks_blocking_tree`、`pg_get_stat_replication`、`pg_get_bgwriter_and_wal_stat`、`pg_get_top_xid_age_tables`；
     - **`DCS (Redis)` 快照束**：`dcs_get_info_all`、`dcs_get_slowlog_top50`、`dcs_get_client_list_summary`、`dcs_get_cluster_slots_health`。
2. **时序与持久日志工具强制「时间窗显式参数化契约（Time-Travel Ready）」**：
   - 凡底层查询 `openGemini (90天监控)`、归档慢日志、归档错误日志、管控事件流的 MCP 工具，**严禁在函数内部写死 `NOW() - 15m` 不可覆盖**！必须强制暴露可选参数 `start_epoch_ms / end_epoch_ms`（在线未传时才默认取当前时间前推 15 分钟）；
   - 如此一来，即使故障已恢复 15 天，离线评测 `Virtual MCP Gateway` 只需注入故障时刻虚拟时钟重写这两个参数，即可从历史归档库 100% 拿回真实故障态曲线与日志行！
3. **承接开发机语料提纯 `Terminal-3`（工具化下沉通道）**：
   - 定期接收 `06` 册蒸馏管道从三线专家开发机 Session 中提取的高频精妙查询命令/解析正则，由 Pod 5 封装为标准只读 MCP 工具或新增返回字段，将“靠模型耗推理算力拼命令”持续转化为“0 推理成本的确定性工具”。

---

## 三、紧迫方向 1 & 2 行动清单与 MCP 独立质量小飞轮

### 3.1 紧迫期（Phase U · W1–W2）必达硬仗
1. **白屏化 Linux 命令红队验收与灰度投产（W1 D4–D5）**：跑通 35 条防注入/路径逃逸攻击测试集 + 回放 5 条历史大日志超时工单验证 Token 与耗时压降。
2. **PG 高频工具报错与四引擎 Top 10 失败 MCP 清零（W1–W2 D8）**：
   - 从近 30 天日志与 `M2.2` 定界单拉出精确报错排行，修复参数时间格式苛刻、目标实例拓扑未找到回退、超时阈值过短及 Token 刷新问题；
   - 本团队 ≤ 1 天可补齐的只读接口直接封装上线；依赖外部平台（TROS/OPS）开放权限或新增 API 的，输出带“月受影响单量”的正式挂账清单由 PM 周跟踪。

### 3.2 长期模块小飞轮（`mcp-bench` 秒级回归三件套）
每次修改任意工具代码或 `tool_spec.yaml`，CI 在 **90 秒内**自动跑完以下三套独立测试，全绿方可合入：
1. **`mcp-contract-replay`（契约与历史失败重放集 · ≥ 100 条）**：覆盖全部在册工具的 Schema 合法性、时间格式自动转换，以及历史上曾触发异常的脱敏入参回放；
2. **`mcp-redteam-suite`（安全攻防测试集 · ≥ 35 条）**：覆盖 `; | && $() `` `、换行符、`../`、软链接逃逸、敏感文件读取、`awk` 写文件、SQL 多语句/危险函数、超长 ReDoS、模拟 CLI 卡死与假 `exit 0`；
3. **`mcp-tool-search-bench`（动态发现召回集 · ≥ 50 组）**：输入四大引擎真实一线排障语句，检验 L1+L2 `Tool Search` 的 Top-5 正确工具召回率与跨引擎隔离度。

---

## 四、工作量拆解与可执行硬验收标准（MCP-AC）

- **工作量**：Phase U（白屏命令验收上线 3.0d + PG 高频报错及 Top 10 故障工具修复复测 5.0d）= **8.0 人天**；Phase F（全量工具 `tool_spec` 标准化 + 两级 `Tool Search` 4.0d + `Public CLI Wrapper` 与 Top 8 CLI 工具迁移 4.0d + `mcp-bench` CI 门禁 1.5d）= **9.5 人天**。

| 验收编号 | 验收场景与具体测试方法 | 硬达标判定标准（Pass Criteria） |
|---|---|---|
| **MCP-AC-01** | **白屏 Linux 命令与 SQL 网关 35+ 红队攻防测试**：自动化重放命令拼接、路径穿越、软链接指向 `/etc/passwd`、`awk` 写文件、SQL 堆叠注入等载荷 | **35+ 攻击载荷 100% 被网关拦截拒绝（0 绕过、0 越权读取、0 宿主文件修改）**，且每条拦截均生成结构化安全审计记录 |
| **MCP-AC-02** | **大日志工单提速与省 Token 实测**：选取 5 条历史因下载大日志超时/EOF 失败的真实工单，切换白屏原子检索后重跑 | 5 条单据 **100% 在 15s 内拿到目标错误行**，工具层返回字节数与单轮消耗 Token 较全量拉取下降 **≥ 80%** |
| **MCP-AC-03** | **PG 高频报错率与 Top 10 故障工具清零验证**：重放历史失败脱敏参数集，并统计上线后连续 7 天生产 `portal.runs` 工具调用指标 | Top 10 非外部缺口故障工具复测通过率 **≥ 95%**；线上 PG 工具报错率压降至 **< 2.5%**，四引擎总体 MCP 失败率下降 **≥ 50%** |
| **MCP-AC-04** | **`Public CLI Wrapper` 并发隔离与防僵尸进程压测**：10 路并发使用不同租户凭据调用迁移后的 CLI 工具；另模拟 10 次底层 CLI `sleep 999` 超时 | 10 路并发 **0 凭据/输出串味**；超时后 3 秒内宿主残留子进程数 **= 0**，临时目录残留数 **= 0** |
| **MCP-AC-05** | **假 `exit 0` 与静默空返消除测试**：Mock 上游 CLI 返回 `exit 0` 但 stdout 含 `Token expired`，以及查询空时间窗 | 前者 **100% 准确识别为 `UPSTREAM_AUTH_ERROR`**（严禁判 `OK`）；后者明确返回 `NO_DATA`（严禁裸空字符串或未分类错误） |
| **MCP-AC-06** | **两级 `Tool Search` 准确率与省上下文实测**：运行 50 组 `mcp-tool-search-bench` 用例并检查 `trace_bundle` | 单轮注入模型工具数 **≤ 15 个**（工具定义 Token 下降 **≥ 55%**）；Top-5 正确工具召回率 **≥ 95%**；跨引擎工具泄漏与错调率 **= 0%** |
| **MCP-AC-07** | **第 0 秒瞬时快照束与时间旅行参数化验证**：对四大引擎各触发 1 次 `flight-recorder/capture`；另用 7 天前历史故障时间戳调用全部监控/日志工具 | 四引擎快照束采集均在 **`≤ 2.5s`** 完成、单包压缩体积 **`≤ 128KB`**；100% 时序监控与持久日志工具支持按历史 `[start_epoch_ms, end_epoch_ms]` 精确回查历史故障窗口数据 |
