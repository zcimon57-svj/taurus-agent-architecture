# 08｜视角 3 详细设计：六大共同底座基础设施（含第 0 秒黑匣子存储、虚拟回放评测底座与共享缓存影子伴飞）

- **文档编号**：`ARCH-20261207-08`（v2 深水区强化版 · 关联 **[Issue #8](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/8)**）
- **战略定位**：**视角 3（全系统唯一共用基础设施与水电网）**
- **映射一级模块**：支撑全部五大一级架构模块（严禁各业务模块私自重复造轮子）
- **固定专题归属**：**Pod 1｜高可靠运行时与底座设施组** + **Pod 3｜公共评测与回放底座维护**
- **状态**：`DESIGN_SPEC`（Phoenix 本地原型与 `taurus-eval` 基础版已验证；黑匣子对象存储、虚拟环境网关与生产影子底座为 `NOT_RUN`）

---

## 一、公共底座治理红线：唯一供给、旁路零阻塞（Fail-Open）、安全零妥协（Fail-Closed）

视角 1（对外产品）与视角 2（整体大飞轮 + 五大模块小飞轮）全部统一构建在以下 **6 大公共基础设施**之上：
1. **唯一实现红线**：严禁知识组、MCP 组、Skill 组各写一套评分器、私自维护模型账号或散落保存临时快照文件；
2. **隔离降级红线**：观测追踪、第 0 秒旁路黑匣子快照与在线影子伴飞均属**遥测与演进旁路**——当旁路队列满或存储抖动时 **100% `Fail-Open` 静默降级，确保主诊断链路 0ms 阻塞、0 失败传染**；而机机鉴权、容器出站防火墙与只读拦截 **100% `Fail-Closed` 默认拒绝**。

---

## 二、六大公共基础设施详细技术规格（v2 升级版）

### 设施 1：双层可观测 + 「进单第 0 秒旁路黑匣子（Flight Recorder）」归档底座
1. **请求级全链认知追踪（Phoenix OTLP + `Canonical Trace Bundle v2.1`）**：
   - 全局按 `trace_id / run_id` 串联四态分流（`M0..M3`）、各级渐进 Skill 加载明细（Level 1/2/3 Token 账单）、分池知识检索结果与每次 MCP 调用详情；通过有界异步环形缓冲上报，Phoenix 停机对主链影响 `= 0`。
2. **★ 第 0 秒瞬时快照对象存储底座（`Flight Recorder Snapshot Store`）**：
   - **存储路径契约**：`obs://taurus-flight-recorder/{engine_id}/{yyyy}/{mm}/{dd}/{instance_id}_{epoch_minute}.json.gz`；
   - **数据结构**：封装 `capture_epoch_ms`、`instance_metadata` 以及该引擎 5–6 个易逝内存视图的原始只读结构化响应字典（如 `{ "mysql_get_processlist": {...}, "mysql_get_innodb_trx_locks": {...} }`）；
   - **成本与生命周期**：单包 Gzip 压缩后仅 `30–80KB`（按数百单/日估算，每天仅占十余 MB、全年仅数 GB），默认保留 **180 天**（被选入黄金考题集的快照自动永久锁定归档至评测仓对象桶），彻底以极低存储成本解决历史故障瞬时现场湮灭难题！
3. **设施黄金指标与实时告警（Grafana + openGemini）**：
   - 覆盖 6 项核心告警：引擎异常中断率 `>5%`、核心 MCP/知识库熔断率 `>15%`、主队列积压 `>20`、机机凭据有效期 `<15m` 且刷新失败、单容器内存/PID `>85%`、以及**第 0 秒黑匣子采集成功率跌破 `90%`**。

### 设施 2：公共离线评测、虚拟环境回放与语料提纯引擎（`taurus-eval` v2）
在私有评测仓 `zcimon57-svj/taurus-eval`（Python 3.9+ 标准库零依赖，内网断网即跑）统一提供支撑全部大小飞轮的 **8 大标准引擎能力**：

| 公共子系统命令 | 服务的飞轮模块 | 底层核心工程机制 |
|---|---|---|
| `taurus_eval validate` | 全模块基准集 | JSONL/YAML Schema 校验、敏感凭据扫描、`dev/holdout` 哈希防泄题扫描 |
| `taurus_eval unified-audit` | 2.1 整体大飞轮 | `cim-clean` 四级参考门禁 + Layer 1/2 过程忠实度审计 + Q1–Q4 冲突裁决 |
| `taurus_eval counterfactual-localize` | 全模块定界（Step 1） | 自动执行 **Oracle 现场证据注入 → Oracle 私有知识注入 → Skill 剥离消融** 阶梯实验锁定第一真凶 |
| **`taurus_eval prefix-assert`** | Layer E1 秒级策略验证 | 截断历史真实前 $k-1$ 步上下文，0 环境依赖在 1–3 秒内断言第 $k$ 步是否发出关键反证 Tool Call |
| **`taurus_eval virtual-mcp-replay`** | Layer E2/E3 多轮交互沙箱 | **三档混合虚拟环境网关**：① 原轨迹缓存 → ② **时间旅行（`virtual_clock = T_fault` 查 90d 历史监控/日志）** → ③ **Flight Recorder 黑匣子快照 / 固化真值世界模拟器** |
| **`taurus_eval skill-ablation`** | 2.2D Skill 小飞轮 | 自动并发跑 `No-Skill 裸模型` vs `With-Skill` 在同症状异根因对抗集上的 A/B 差异与 Trigger 正负召回率 |
| **`taurus_eval distill-compile`** | 2.2C 知识提纯飞轮 | WeLink 大群会话解缠 + 逆向锚定门禁 + 强脱敏 + 结构化编译输出 4 类终态资产包 |
| `taurus_eval sme-pack / blind-pack` | 专家仲裁 & 影子双盲评估 | 生成零外部依赖单文件 HTML 工作台，回收 JSON 自动计算双标 **Cohen's Kappa** 与配对净胜率 |

### 设施 3：分层星座模型路由与配额容灾网关（`Model Constellation Gateway` · MaaS / AxonHub）
按认知负载精准匹配算力，内置多账号池轮询与毫秒级容灾切换：
- `fast_router`（如内部 `Qwen-Turbo`）：服务 `04` 册 300ms 四态任务分流与一句话摘要生成；
- `core_investigator`（如 `主力推理模型` 多账号池，显式 `max_tokens=8192`）：服务多轮高频 MCP 工具调用；单账号遇 `429/502/504` 在 `≤ 200ms` 无感切健康备用账号；
- `deep_synthesizer_and_judge`（内网已测通强模型 `Qwen4-Max` / `GLM-5.4`，`temperature=0`）：服务疑难综合、离线 Layer 2 忠实度审计、四态语料提纯编译与 Swap-Order 双跑裁判；
- `vision_parser`：服务报错与监控截图结构化解析。

### 设施 4：双层身份签名、只读纵深防线与容器出站网络硬隔离
- 服务互调强制携带 **机机身份令牌（M2M）+ 发起人/实例授权范围签名（`Actor-Scope-Token`）**；
- 各引擎 `Hermes / Core` 容器部署于受控子网 `agent-sandbox-net`，防火墙**仅放行访问 `MCP Gateway`、`KB Overlay Gateway`、`Model Gateway`**，物理阻断容器内直连任何生产数据库或运维管控后端。

### 设施 5：贵阳内部云服务高可用集群基础设施
- 状态层 100% 托管至贵阳**内部云数据库 PostgreSQL（主备 HA + PITR）**、内部云 Redis 与内部云对象存储；
- 控制与网关层双副本无状态跨 VM 部署；引擎执行层按引擎独立容器硬配额（`cpus / memory / pids-limit`）并通过节点注册表弹性扩缩容以承接未来实时大告警洪峰。

### 设施 6：GitOps 原子打包、「共享缓存只读影子伴飞」与 10 秒指针回滚底座
1. **不可变打包**：`build_engine_release.py` 校验各子模块小飞轮实证签收状态后生成唯一 `release_id`。
2. **★ 在线活故障共享缓存只读影子伴飞（`Read-Through Shared-Cache Live Shadowing`）**：
   - 当配置 `shadow_release_id`（如 `15%` 采样率）时，现网活故障请求一边由主版本正常响应一线用户，一边在后台低优队列启动影子候选版本；
   - **缓存共享零翻倍打库**：同一故障请求周期内建立 `RequestScopedMCPCache(task_id)`，主版本已执行的任意只读 MCP 查询结果直接缓存在 Redis（TTL=5min），影子版本调用同参数工具时 **100% 读缓存返回**；影子版本多探索的 1–2 个工具受全局低优限流器保护；
   - 影子输出写入 `shadow_runs` 表，直接喂给 `taurus-eval blind-pack` 进行新旧版本面对同一鲜活故障的**双盲配对净收益评测（Paired Net Win-Rate）**。
3. **10 秒无重启原子指针回滚**：线上生效版本仅由云 PG 配置表 `engine_active_release` 单行指针控制，异常时拨回旧 `release_id`，**`≤ 10 秒`全量切回旧版 Skill 包与旧版知识池快照，全程 0 容器重启**。

---

## 三、分阶段工时与可执行硬验收标准（INFRA-AC v2）

- **工作量**：Phase U（`Trace Bundle v2.1` 字段补齐 + **第 0 秒旁路 Flight Recorder 存储管道上线** + MaaS 多账号容灾池 + 核心告警）**5.5 人天**；Phase F（`taurus-eval` 虚拟回放网关/消融/提纯子命令扩展 + 贵阳云底座与容器网络硬隔离 + **共享缓存 Shadow Mode 与 10s 指针回滚台**）**11.0 人天**。

| 验收编号 | 验收场景与具体测试方法 | 硬达标判定标准（Pass Criteria） |
|---|---|---|
| **INFRA-AC-01** | **第 0 秒黑匣子快照落盘覆盖率与旁路无损测试**：连续观察灰度/生产 `M2` 诊断单 100 单，并中途模拟对象存储不可用 10 分钟 | 正常期间 `M2` 诊断单 `flight_recorder.snapshot_uri` 有效生成率 **`≥ 98%`**（单包压缩 `≤ 128KB`）；存储故障或 Phoenix 停机期间主诊断接口 **0 报错、额外延迟 `< 25ms`** |
| **INFRA-AC-02** | **`taurus-eval` 虚拟回放与四态提纯零依赖离线自检**：在断绝外网与生产写网络环境运行 `make verify` 及 8 大子命令 | 零 `pip install` 第三方包下 **100% 跑通前缀动作断言、三档混合虚拟环境回放、Skill A/B 消融与语料四态编译单测** |
| **INFRA-AC-03** | **共享缓存只读影子伴飞（Shadow Mode）零冲击实测**：开启 20% 影子流量跑 30 单真实/模拟负载，审计下游 MCP 实际收到的请求数 | 影子链与主链重叠的相同工具同参数调用 **缓存命中率 `= 100%`（下游收到重复请求数 `= 0`）**，一线用户看不到任何影子中间输出 |
| **INFRA-AC-04** | **星座模型网关多账号秒级容灾实测**：将主 MaaS 账号模拟返回 `HTTP 429`，并发提交 10 单 | **`≤ 200ms`** 内自动切备用健康账号 **100% 成功无感知**，且按阶段精确记录 Token 消耗 |
| **INFRA-AC-05** | **Agent 容器出站网络防绕过硬隔离测试**：从 `Hermes/Core` 容器内直接 `curl/psql/mysql` 访问运维后端或目标实例 IP | 网络防火墙 **100% 阻断直连**，仅携带合法双签名的网关调用可通行 |
| **INFRA-AC-06** | **原子发布 `10 秒无重启指针回滚` 演练**：灰度环境从 `rc2` 一键拨回 `rc1` 后立即发单 | **`≤ 10 秒`**新请求 100% 恢复加载 `rc1` 对应的旧版渐进 Skill 包与旧版分池知识快照，0 容器重启 |
