# 12｜评测体系实战攻关手册：怎么做评测、现网代码逐跳排查与能力实现规格

- **文档编号**：`ARCH-20261208-12`（关联 **[Issue #3](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/3)** · **[Issue #8](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/8)** · **[Issue #11](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/11)** · **[Epic #9](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/9)**）
- **配套零依赖代码仓**：[`zcimon57-svj/taurus-eval`](https://github.com/zcimon57-svj/taurus-eval)（Python 3.9+ 标准库直跑，内网断网可用，外部 6 阶段全链路仿真 `EXTERNAL_E2E_VERIFIED`）
- **文档目的**：彻底把“评测怎么做”落到**逐条命令、逐跳现网代码排查清单、以及必须补齐的 6 项代码能力实现规格**，让团队拿起来就能直接进代码库排查和开发。

---

## 一、工程攻关七要素总览

| 维度 | 具体工程定义 |
|---|---|
| **1. 硬目标** | ① 任何 Prompt/Skill/知识/MCP/模型改动上线前必须跑过离线基准与防过拟合门禁，**同症状异根因对抗集退化 = 0%、缺证瞎编与高危指令红线 = 0**；② 彻底打通“已恢复历史故障可交互重放评测”，30+ 历史故障挂载新策略（含调用未录制新工具）`0 KeyError` 完成评测；③ 100+ 题四引擎 `Tier 0 GOLD` 基准集按 6:4 物理隔离 `dev / holdout` 且 0 泄题；④ 在线共享缓存只读影子伴飞实现 0 额外打库、双盲配对净胜率可量化。 |
| **2. 历史架构（As-Is）** | 无独立评测基准与过程审计；评测靠人工抽几单凭感觉看文本；把“有外部事件单”与“无事件单”混判，甚至用“网络抖动/已重启恢复”等对客敷衍工单当真值；现网故障恢复后瞬时态消失，改完 Skill 无法在真实故障上复测。 |
| **3. 目标架构（To-Be）** | **四层递进评测体系（E1 前缀断言 → E2 虚拟回放网关[原轨迹+时间旅行+固化真值模拟] → E3 第 0 秒黑匣子快照重放 → E4 共享缓存活故障影子伴飞）** + **统一过程审计主链（Layer 1+2 全量必跑 + 四级参考门禁 + Q1–Q4 冲突裁决）** + **独立零依赖评测仓 `taurus-eval`**。 |
| **4. 遇到过的真实问题** | ① **单点改完就退化**：针对某个错单补了一条 Skill，新跑另一类同症状故障反而错；② **过程胡编蒙对结论**：工具报错或漏查关键反证，模型靠猜蒙对根因，只看最终结论会误判通过；③ **脏真值误杀好诊断**：外部对客工单写“已重启恢复”，用它判错会误杀准确的技术定位；④ **已恢复现场无法交互复测**：新策略想调当年日志里没调过的新工具，死板录制回放直接报 `KeyError`，连真实例又读到恢复后的健康值 `0`。 |
| **5. 单点解决能做什么 & 我们已改进了什么** | • **单点可解**：用 `taurus-eval` 的静态脚本跑一批历史导出单的 MCP 失败扫描、UI 截断检查与单题匿名盲测，3 天内就能拿出客观对比报告。<br>• **单点天花板**：如果现网代码不落盘完整轨迹包、不埋第 0 秒黑匣子、MCP 工具不支持时间窗参数、不提供评测注入端点，评测就只能停留在“人工导数据跑一次性脚本”，永远无法自动化闭环。<br>• **我们已落地**：独立私有仓 `taurus-eval` 已交付并自检通过全部核心引擎（`validate / run / compare / blind-pack / unblind / kb-compare / cim-clean / unified-audit / sme-pack / flight_recorder / router_guardrail / distill_compiler / skill_governance / virtual_replay`）。 |
| **6. 整体系统怎么彻底解决** | 业务代码侧补齐 **6 项评测基础设施能力**（见本文第四节），评测仓侧按 **4 套评测矩阵 + 四步实证铁律** 常态化运行每日 `02:00 AM` T+1 自动分诊与发布门禁。 |
| **7. 模块小飞轮 vs 整体大飞轮** | • **各模块小飞轮**：用本体系拆出的**定向切片基准集**（`router-bench` / `mcp-bench` / `kb-bench` / `skill-ablation`）在秒级～分钟级快速验证单模块局部改动。<br>• **整体大飞轮**：用**端到端四层评测 + 冻结 Holdout + 共享缓存活故障影子伴飞**守住整机发版总门禁，同时用 **Oracle 阶梯反事实定界**把线上错单精准派发给唯一责任模块。 |

---

## 二、评测体系到底怎么做（端到端实战操作流）

```mermaid
flowchart LR
    subgraph PREP["1. 基准建设与防泄题"]
        G1["多源参考四级门禁\n仅专家标注/Oncall原位结单/Issue研发结论=GOLD\nIM=SILVER_IM / 技术CIM=SILVER_CIM / 敷衍=BRONZE"]
        G2["6:4 物理隔离\ndev 调优集 vs holdout 冻结盲测集\n哈希扫描防泄题到知识/Skill"]
    end

    subgraph RUN["2. 四套场景化评测矩阵"]
        M1["矩阵A: 跨系统匿名盲测\nblind-pack -> 离线HTML -> unblind"]
        M2["矩阵B: 内部版本回归 (v0->v1)\n5维打分 + A/B互换位Pairwise + Regression Diff"]
        M3["矩阵C: 知识库横向 PK\nWeKnora vs 清洗分池 vs ContextBase"]
        M4["矩阵D: UI一致性 & 防过拟合消融\n原输出vs渲染Diff + With-Skill vs No-Skill"]
    end

    subgraph REPLAY["3. 破解现场已恢复 (四层递进)"]
        E1["E1 前缀单步断言 (1-3s)"]
        E2["E2 时间旅行 + 固化真值模拟器"]
        E3["E3 第 0 秒黑匣子快照重放"]
        E4["E4 活故障共享缓存影子伴飞"]
    end

    subgraph GATE["4. 四步实证发版总门禁"]
        P1["立项: 患病率x致死率存在性卡"] --> P2["联测: 靶向涨分 + 异根因反例0退化 + Holdout 0红线"] --> P3["放行: 影子配对净胜 > 0 & 签发 Release Manifest"]
    end

    G1 --> G2 --> RUN
    RUN --> REPLAY --> GATE
```

### 2.1 四类日常实战命令（基于 `taurus-eval`，内网拷贝即跑）

1. **统一过程审计 + 四象限冲突裁决（全量单必跑，不按有无外部工单硬分流）**：
   ```bash
   python3 -m taurus_eval cim-clean --in raw_cim.json --out clean_cim.jsonl
   python3 -m taurus_eval unified-audit --bundles trace_bundles.jsonl --refs clean_cim.jsonl --out-dir out/audit/
   # Q4 高价值分歧单自动打包为专家 60 秒离线 HTML 仲裁工作台，回收即晋升 GOLD：
   python3 -m taurus_eval sme-pack --audit out/audit/q4_conflicts.jsonl --out-html out/sme_review.html
   ```
2. **版本回归与防过拟合三集联测（`v0 → v1` + `With-Skill vs No-Skill`）**：
   ```bash
   python3 -m taurus_eval skill-lint --pack engine-packs/mysql/skills/diagnosing-mysql-replication-lag/
   python3 -m taurus_eval counterfactual-localize --bundles out/failed_bundles.jsonl --out out/exist_proof.json
   python3 -m taurus_eval compare --dataset bench_diag.jsonl --baseline out/v0.jsonl --candidate out/v1.jsonl --out-dir out/cmp/ --pairwise
   ```
3. **跨系统匿名盲测（防主观偏见与位置偏置）**：
   ```bash
   python3 -m taurus_eval blind-pack --dataset bench_diag.jsonl --run-a out/sys_a.jsonl --run-b out/sys_b.jsonl --out-html out/blind.html --out-key out/key.json
   python3 -m taurus_eval unblind --key out/key.json --reviews out/rev1.json out/rev2.json --out-md out/unblind_report.md
   ```
4. **知识库三方横向 PK（WeKnora vs 分池清洗 vs ContextBase `documents/wiki/both`）**：
   ```bash
   python3 -m taurus_eval kb-compare --dataset bench_kb.jsonl --results out/kb_weknora.jsonl out/kb_contextbase.jsonl --out-md out/kb_pk.md
   ```

---

## 三、现网代码逐跳排查清单（Codebase Audit Checklist）

在动手大规模写新代码前，各模块负责人必须先按以下 **6 跳排查清单** 进现网代码仓逐项查清真实基线，形成《现网代码体检单》：

| 排查跳点 | 要查的代码位置 / 模块 | 必须查清的具体问题（Yes/No + 源码行号） | 排查发现的典型病灶 |
|---|---|---|---|
| **排查 1｜入口与路由代码** | Portal API / 企业 IM 桥 / 告警 Webhook / 前端表单 | ① `engine_id` 是直接信前端下拉框，还是查 CMDB 实例物理类型强纠偏？<br>② 静态咨询与故障诊断是否硬走同一条重型诊断链？<br>③ IM 转发的 `user_id` 是真用户还是助手账号，能否带原 `session_id` 跨端续问？ | 跨引擎串台、咨询慢如蜗牛、IM 历史无法续问 |
| **排查 2｜Prompt 起点与 Skill 加载代码** | Prompt Builder / Hermes 启动参数 / Skill 目录扫描器 | ① 完整打印发给 Agent 的第 1 条 `system + user message` 总字数与构成：哪些旧模板相互冲突、堆了多少开源常识？<br>② Skill 是全量硬塞进首轮 Prompt，还是按需渐进加载？<br>③ 每次运行是否把实际命中的 `skill_name + sha256/version` 写入运行记录？ | 单次注入数万字稀释注意力、野生 Skill 无版本难复现 |
| **排查 3｜输出链路与前端渲染代码** | Hermes 原文输出 → 后端落库 → SSE/查询接口 → 前端 Markdown 渲染器 | ① 后端是否存在硬字符截断（如 4KB/8KB）或破坏表格/代码块的正则清洗？<br>② 是否存在会吃掉证据或改坏原意的二次 LLM 改写层？<br>③ 模型返回 `finish_reason == "length"` 时代码是否静默当成正常结束？<br>④ 历史列表摘要与完整正文是否混用同一字段？ | 报告被截断、表格断裂、原输出正确但前端渲染成“非人话” |
| **排查 4｜MCP 网关与工具封装代码** | MCP Server / 外部运维接口适配层 / CLI 封装 | ① 工具超时、401、EOF、参数错时，代码是返回显式结构化错误码，还是吞掉异常返回 `[]` 空数组？<br>② 监控/日志类工具是否把查询时间写死为 `now() - 15m`（不支持外部传入 `[start_time, end_time]` 时间窗）？<br>③ 命令/SQL 执行前是否有参数白名单、`os.path.realpath` 越界校验与 SQL AST 只读拦截？ | 报错吞噬致模型误判“无异常”、无法做历史时间旅行回放、存在注入与越权隐患 |
| **排查 5｜知识检索与状态机代码** | WeKnora 客户端 / `portal.runs` 状态流转 / Worker 调度 | ① WeKnora HTTP 客户端超时是多少秒？超时后是否重试拖死整单，还是 12s 熔断降级继续跑 MCP？<br>② `runs` 表有无 `lease_owner / lease_expires_at / fencing_token`？<br>③ 用户点取消时，是否只改了 DB 状态而没有真正终止底层 Hermes 进程组？ | 长尾超时拖死整单、`reconciling` 僵尸单堆积、假取消并发冲突 |
| **排查 6｜观测轨迹与反馈关联代码** | Trace / 日志落盘中间件 / 升级工单弹窗 | ① 每单是否能单键查出完整链路（输入→路由→KB 召回块→每次 MCP 入参/状态/耗时→原始输出→前端渲染文本）？<br>② 用户升级工单/转人工时，是否强制携带 `run_id` 与必填升级原因？ | 错单无法自动归因定界、升级单与诊断记录脱钩 |

---

## 四、代码侧必须实现的 6 大评测与基础设施能力规格

排查完现网代码后，研发团队按以下 **6 项具体代码能力** 逐一实现并合入主干，即可把评测与自进化彻底工程化：

### 能力 1：评测专用薄接口 / 控制头协议（`/api/eval/diagnose`）
- **改动位置**：Portal / 调度入口网关（仅对内网评测服务鉴权开放，默认隔离生产通知与外部回写）。
- **必须支持的控制参数（Header / Payload）**：
  - `X-Eval-Virtual-Clock`：指定虚拟时钟 `T_fault`（透传给 MCP 网关用于时间旅行回查）
  - `X-Eval-MCP-Gateway`：可覆写为本地/离线 `VirtualMCPReplayGateway` 地址（不触碰真实生产库）
  - `X-Eval-KB-Backend`：`weknora | dual_read | contextbase`（用于知识库横向 PK）
  - `X-Eval-Skill-Pack`：指定候选 `engine_pack_version` 或 `none`（用于 `With-Skill vs No-Skill` 消融）
  - `X-Eval-Dry-Run-Notify: true`：禁止向真实群/工单系统发通知。

### 能力 2：全息轨迹包落盘器（`TraceBundleEmitter` → `Canonical Trace Bundle v2.1`）
- **改动位置**：Agent Core / Portal 运行终态收口钩子（异步落对象存储 + PG 索引 `trace_bundle_uri`）。
- **必须落盘的核心字段**：`run_id`、`release_id`、`shadow_of_primary_run_id`、`routing_and_mode`（`initial_mode / final_mode / mode_escalated / resolved_engine_id / instance_ids / resolved_repo_commit`）、`flight_recorder`（`triggered / snapshot_uri / captured_views / dedup_cache_hit`）、`kb_retrieval`（`pool / backend / latency_ms / chunks_with_scores / degraded_flag`）、`mcp_calls[]`（`tool / args / status_code / error_type / duration_ms / truncated`）、`progressive_skill_telemetry`、`guardrail_verdict`（`tau_cap / stripped_dangerous_ops`）、`agent_raw_output`、`rendered_output_hash`。

### 能力 3：第 0 秒旁路黑匣子采集器（`FlightRecorder`）
- **参考代码**：直接移植 [`taurus-eval/taurus_eval/flight_recorder.py`](https://github.com/zcimon57-svj/taurus-eval)。
- **工程硬约束**：
  - `M2` 诊断进单 `T=0` 异步投递至独立有界协程池（`< 0.5ms` 返回，队列满或存储异常 `Fail-Open` 静默丢弃，**0ms 阻塞主链**）；
  - 实例级 **60 秒 Redis 幂等防抖**（同实例并发多人进单只采 1 次，其余复用同一 `snapshot_uri`）；
  - 单实例并发 `= 1`、总超时 `≤ 5s`、仅采 6–8 个极轻量只读内存视图、Gzip 压缩落对象存储（默认留存 180 天，入选黄金考题永久锁定）。

### 能力 4：MCP 历史时间窗参数化 + 统一错误归一化
- **改动位置**：`Taurus MCP Gateway` 及各引擎监控/日志只读工具适配层。
- **代码改造要求**：
  - 全部历史监控指标、慢日志、错误日志、变更记录、CMDB 拓扑查询工具显式支持可选参数 `start_time / end_time`（缺省取当前窗口；当携带 `virtual_clock = T_fault` 时，网关自动重写为 `[T_fault - 30m, T_fault + 10m]`）；
  - 所有异常统一返回标准信封 `{ok: false, error_code: "UPSTREAM_TIMEOUT | AUTH_EXPIRED | INVALID_ARGUMENT | TARGET_NOT_FOUND", retriable: bool, raw_snippet: "..."}`，**严禁吞错返回空数组 `[]`**。

### 能力 5：共享缓存只读影子伴飞器（`ShadowRunner + RequestScopedMCPCache`）
- **参考代码**：`taurus-eval/taurus_eval/flight_recorder.py` 中的 `RequestScopedMCPCache`。
- **代码改造要求**：
  - 主链每次只读 MCP 成功响应自动写入按 `request_id` 隔离的短期缓存（TTL 10 分钟）；
  - 按灰度比例（如 15%）异步克隆请求给候选新版本（仅允许调用只读工具，拦截所有写/通知操作），重叠工具 100% 命中主链缓存零打库；
  - 保护闸门：主队列积压 `> 10` 或宿主 CPU `> 75%` 时自动熔断跳过影子任务。

### 能力 6：CI/CD 自动化发布门禁（`Release Gate`）
- **接入位置**：`engine-packs`（Skill/知识配置仓）与产品仓 CI 流水线。
- **门禁流水线顺序**：
  1. `taurus-eval skill-lint`（静态门禁：拦截根因倒置命名、诱导偏置词、`> 200 行`、`references/` 嵌套与泄题哈希）
  2. `taurus-eval prefix-assert`（Layer E1：秒级单步动作断言）
  3. `VirtualMCPReplayGateway` 离线三集联测（靶向修复集 + 同症状异根因对抗集 `0 退化` + 冻结 Holdout `0 红线`，强制对比 `No-Skill` 基线）
  4. 签发不可变 `Engine Release Manifest`（写入 `ablation_anti_overfit_pass: true`），未过门禁禁止进入生产影子与放量。

---

## 五、分阶段落地验收门槛（EVAL-AC）

| 验收项 | 具体动作与验收标准 |
|---|---|
| **EVAL-AC-01（代码体检完成）** | 完成上述 6 跳现网代码排查，产出带源码路径与行号的《现网代码体检单》，P0 截断/吞错/缺超时项 100% 建任务单 |
| **EVAL-AC-02（全息轨迹与黑匣子上线）** | `M2` 诊断单 100% 落盘 `Canonical Trace Bundle v2.1`，第 0 秒旁路黑匣子覆盖率 `≥ 98%` 且 0 阻塞主链 |
| **EVAL-AC-03（已恢复故障交互回放）** | 抽取 20–30 条已恢复历史故障，挂载新 Skill（调用未录制新工具）在 `VirtualMCPReplayGateway` 100% 无报错跑通 |
| **EVAL-AC-04（防过拟合与影子门禁）** | 故意提交过拟合 Skill PR 被 CI 100% 拦截；真实候选包跑满 50 单共享缓存影子伴飞产出双盲配对净胜率报告且对主实例 0 额外冲击 |
