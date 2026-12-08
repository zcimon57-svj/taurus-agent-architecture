# 02｜视角 1 详细设计：对外功能体验、多触点接入、Oncall 排班植入与价值运营看板

- **文档编号**：`ARCH-20261207-02`
- **战略定位**：**视角 1（对外产品能力与用户体验总设计）** + 紧迫方向 2 前端/反馈断链修复
- **映射一级模块**：`业务接入`、`Agent Manager`
- **固定专题归属**：**Pod 2｜对外产品体验与多端接入组**（1 名 Web 前端 + 0.5–1 名接入后端 + 1 名队内 PM 固定搭档）
- **状态**：`DESIGN_SPEC`（内部实现与上线验收为 `NOT_RUN`）

---

## 〇、本模块工程攻关七要素总卡（优先级：`P0-1 · Wave 1 最高优先` · 前端交互/答题模板/三层运营页详设见 [11-frontend-ux-answer-template-and-ops-portal.md](11-frontend-ux-answer-template-and-ops-portal.md) / [#12](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/12)）

| 维度 | 具体工程落点（不讲空话） |
|---|---|
| **1. 硬目标** | 前端保持**单一输入框**无感承接 `M0–M3` 四态体验；原输出到前端渲染章节丢失/表格断裂/无故截断 `= 0`；企业 IM 实现真实用户跨端续问；系统内规范上升占比 `≥ 80%`，数据库域升级工单与 `portal.runs` 关联率拉升至 `≥ 60%`；Oncall 原位结单直产 `Tier 0 GOLD` 真值。 |
| **2. 历史架构（As-Is）** | Web Portal、企业 IM（经助手账号代发）、旧 Issue 入口割裂；后端对模型输出存在硬截断/正则破坏表格或二次改写；单字段混用摘要与完整正文；上升入口隐蔽未接 Oncall 排班，专家都在私聊中处理并结束，真值完全流失。 |
| **3. 目标架构（To-Be）** | **统一 Task API 全渠道接入**（Web / 企业 IM 真身份 / 对外 MCP-CLI / 告警预诊断）+ **前端四态自适应渲染卡片**（`M0` 秒级知识卡 / `M1` 核查卡 / `M2` 四段式人话结论+`[E#]` 证据抽屉 / `M3` 快答+一键原会话升级）+ **三字段无损存储（`agent_raw_output` / `summary_short` / `tool_trace`）** + **15min Oncall 排班自动寻址与原位结单表单** + 三层运营看板。 |
| **4. 遇到过的真实问题** | ① 前端看到“机器腔/截断表格/raw JSON 混正文”，单题对比吃大亏；② IM 发起任务在网页只能看不能追问；③ 缺实例提问时直接报错或空转；④ 绝大多数升级单与诊断记录脱钩，导致没有足够 `GOLD` 真值反哺评测与进化。 |
| **5. 单点解决能做什么 & 已改进什么** | • **单点可解**：清理起点旧 Prompt 模板、取消后端硬截断与二次改写、前端改四段式卡片，3 天即可立竿见影解决“非人话”与截断问题。<br>• **单点天花板**：只改 UI 不接 Oncall 排班和原位结单，一线依然绕回私聊，系统永远拿不到高质量结单真值。<br>• **已改进**：R4 参考实现已完整保留原 WebUI 合同、管理员九页功能与原地登录跳 Trace；`taurus-eval` 已提供 UI 一致性自动检测与专家 60 秒离线 HTML 打标台。 |
| **6. 整体系统怎么彻底解决** | 后端拆三字段无损透传并接 `M0–M3` 响应协议；打通企业身份真映射与 IM-Web 同会话续问；前端把“一键带证升单（必填原因 + 自动按排班拉起 Oncall）”做成主路径；研发原位结单填“最终根因 + 关键转折点”直接入库 `GOLD` 真值池；用声明式 `engine_manifest` 实现新引擎零改前端上架。 |
| **7. 本模块小飞轮 vs 整体大飞轮** | • **本模块小飞轮**：持续监控 UI 一致率、首屏可读性、用户满意度、M3→M2 升级转化率与系统内规范上升率，驱动交互体验与采纳率迭代。<br>• **整体大飞轮**：本模块是整体大飞轮的**燃料泵**——源源不断把一线真实排障流量和 Oncall 原位结单的 `GOLD` 真值输送给大飞轮（`#3`），没有它，评测和自进化就断水。 |

---

## 一、产品定位、目标用户画像与现网痛点

### 1.1 目标用户与使用场景矩阵
对外产品层不是单一聊天框，而是面向四类使用者的**多数据库智能排障协同工作台**：

| 用户角色 | 核心使用触点 | 核心诉求 | 系统需要交付的体验与能力 |
|---|---|---|---|
| **一线值班 SRE / 运维驻场** | Web 工作台、WeLink 群机器人 | 凌晨告警快速定性、30 秒看懂结论与安全止损动作、搞不定一键找对当前值班研发 | 首屏结论置顶、只读核验命令一键复制、**满 15 分钟一键按排班精准拉起引擎 Oncall** |
| **二三线数据库内核研发** | Web 诊断详情页、对外专家 MCP / CLI | 被上升时不希望从头问实例要日志；日常在终端/CodeAgent 里直接调诊断能力 | 接收带完整已查证据链与 Commit 锚定的上升单、**侧边栏 30 秒原位结单自动同步工单** |
| **各引擎技术负责人 / 专家** | 历史会话台、质量运营看板 | 查看本引擎高频错题、抽检低分会话、看准确率与自闭环趋势 | 多维组合筛选导出、案例固定分享链接、分引擎准确率与闭环健康看板 |
| **周边运维/告警平台（机机）** | Webhook / 对外专家任务 API | 现网触发 P1/P2 实例告警时，不等人工提问自动预跑取证，人点开告警即看初判报告 | 幂等异步任务提交 API、状态回调通知、防洪峰限流排队 |

### 1.2 现网四大产品体验痛点
1. **WeLink 身份失真与跨端断链**：WeLink 发起的任务挂在公用助手账号名下，用户切回 Web 页面无法在同一会话继续追问。
2. **信息未分层、“非人话”体感重**：虽然实测证实前端未篡改 Hermes 原文，但单流式混排把大段排查过程与结论揉在一起，缺乏首屏结构化结论卡、可溯源证据抽屉和实用辅助小工具。
3. **上升入口弱、私聊绕行导致高比例升级单与诊断记录脱钩**：现网虽有上升弹窗，但未接 Oncall 排班自动找人、入口不显眼且无管理闭环，导致绝大多数升级工单难以自动关联回对应诊断执行记录（历史关联率极低），大量真实负反馈流失在 WeLink 私聊中。
4. **新引擎上架与价值度量缺抓手**：扩充新引擎仍需改前后端硬编码；缺少直观区分“业务自闭环价值、SLA 健康度、反馈闭环率”的权威统计看板。

---

## 二、全渠道统一接入与外部系统连接器设计

### 2.1 统一 `Task & Session API` 协议（多入口同源）
Web、WeLink、CLI、对外专家 MCP 与告警平台 **100% 调用同一组 Manager REST API**，严禁各渠道私自读写数据库或直连 Hermes：

```http
POST /api/v2/diagnose/tasks
Idempotency-Key: <channel>:<source_msg_id>
X-Trusted-Channel: web | welink_bot | external_mcp | cli | alert_webhook
X-Actor-User-Id: u_zhangsan          -- 真实员工工号/账号，严禁填公用 bot 账号!
```

```json
{
  "conversation_id": "conv_optional_for_followup",
  "engine_hint": "mysql",
  "instance_id": "39f8a1b2c3d44e5f8a9b0c1d2e3f4a5b01",
  "fault_time_window": {"start_epoch_ms": 1765070000000, "end_epoch_ms": 1765073600000},
  "query": "主备延迟突增到11598秒且自动备份失败，请排查是否需要重建备机",
  "attachments": [{"object_key": "obs://taurus-media/2026/12/07/sha256_ab12.png", "mime": "image/png"}],
  "external_refs": {"alert_id": "ALM-99201", "ticket_no": "CS-20261207-881"}
}
```

### 2.2 四大外部接入触点具体实现方案
1. **WeLink 深度直连与跨端无缝续问**：
   - 机器人收到 `@` 消息时，通过 WeLink OpenAPI 解析真实发送人工号映射为 `actor_user_id`（保留群 `chat_id` 用于回推卡片）；
   - 诊断完成后回推**精简结构化互动卡片**（含结论摘要、置信度徽标、单号、`[在 Web 打开继续追问 / 一键上升当前值班]` SSO 深链）；本人点开 Web 链接直接命中同一 `conversation_id` 拥有完整读写续问权，群内其他获准同事只读可见。
2. **对外专家任务 MCP Server 与 `taurus-cli`**：
   - 提供轻量封装包 `taurus-expert-mcp`（仅暴露 `submit_diagnosis`、`get_diagnosis_result`、`append_followup` 3 个高层任务工具），供研发在本地 IDE/CodeAgent 内直接联动专家系统，**严格物理隔离内部 80+ 数据库运维 MCP 工具与凭据**。
3. **CMDB / 普罗元数据自动富化连接器**：
   - 用户只要输入 `instance_id`（或从粘贴文本正则提取），接入层在 1.5s 内自动调 CMDB 补全：`真实引擎类型 / 公有云或HCS局点 / 实例规格 / 主备拓扑 / 内核小版本与构建 Commit`，在会话顶部渲染为「实例环境胶囊」，省去人工反复追问基础信息。
4. **实时监控告警自动预诊断连接器（面向大告警洪峰演进）**：
   - 接收告警中心 Webhook，按 `instance_id + alert_rule_id + 15min 窗口` 幂等去重触发后台静默预诊断，SRE 点开告警通知时直接呈现已完成的首轮证据与定界结论。

---

## 三、多引擎声明式准入套件（`Engine Onboarding Kit`）

新增引擎无需修改前端组件树或网关路由代码，只需在配置中心/仓库提交一份 `engines/<engine_id>/engine_manifest.yaml`，前端与接入层动态渲染：

```yaml
engine_id: geminidb_influx
display_name: "GeminiDB Influx"
category: "NoSQL / 时序"
status: "canary"                    # draft | canary | ga
supported_clouds: ["public_cloud", "hcs"]
cmdb_product_codes: ["nosql.influx", "gemini.influx"]
oncall_schedule_group_id: "oncall_grp_gemini_influx"
ui_template_prompts:
  - title: "写入延迟突增 / 拒绝写入排查"
    template: "实例 {instance_id} 在 {time_range} 出现写入超时，请排查 Compaction、内存水位与热点分片。"
  - title: "大查询导致 OOM 分析"
    template: "实例 {instance_id} 节点重启，请结合慢查询与序列基数（Series Cardinality）定位根因。"
admission_gates_verified:
  mcp_readonly_Tools_count: 9
  kb_baseline_hit_at_5: 0.86
  gold_smoke_cases_pass_rate: 0.85
```

---

## 四、体验合一的四态自适应呈现协议、页面重构与提效微能力

### 4.0 「前端单一输入框合一 × 后台四态自适应呈现」交互设计（解决咨询与诊断分流体验割裂）
**核心产品原则**：用户永远只面对**同一个极简对话框**（绝不增加“请先选择咨询模式还是诊断模式”的繁琐开关）；后端路由层（见 [详设 04](04-router-and-guardrail.md)）在 300ms 内自动识别 `M0 ~ M3` 四种模式，前端根据响应信封中的 `execution_mode` 自适应切换最优卡片形态：

| 后台识别模式 | 典型用户提问 | 前端自适应渲染形态与体感 | 无缝升级交互机制 |
|---|---|---|---|
| **`M0_PURE_CONSULT`**<br>（纯静态咨询） | “TaurusDB 某版本支持在线改这个参数吗？HCS 备份规格限制是多少？” | **轻量知识直答卡（3–8 秒出完）**：不展示空的“取证时间轴抽屉”，顶部醒目渲染 `[适用范围：引擎 / 公有云或HCS / 版本区间]` 徽标 + 结构化解答 + 官方 Spec/文档原文出处折叠链接。 | 若用户下一轮追问“那帮我查下实例 `39f8...` 为啥改报错了”，同会话自动切换渲染 `M2` 诊断卡。 |
| **`M1_GROUNDED_CHECK`**<br>（实例核查型咨询） | “帮我看下实例 `39f8...` 现在开了并行复制没？支持加全文索引吗？” | **实例核查简卡（10–18 秒）**：顶部挂载「CMDB 实例环境胶囊」+ 实测参数当前值对照表 + 明确可行性结论。 | 核查中若发现实例正处异常告警态，自动弹出升级深度排查提示或由 Agent 原地升级 `M2`。 |
| **`M2_ACTIVE_DIAGNOSIS`**<br>（完整现场故障诊断） | “实例 `39f8...` CPU 98% 且业务大量写入超时，请查根因” | **完整四段式诊断结论卡（1–3 分钟流式阶段进度）**：置顶根因+置信度+P0/P1 建议+`[E#]` 证据溯源表+折叠取证抽屉+醒目 Oncall 上升按钮。 | 终态标准闭环。 |
| **`M3_HYBRID_PREFLIGHT`**<br>（缺实例症状快答） | “MySQL 报 `ERROR 1114: The table is full` 是什么原因？”（未给实例 ID） | **5 秒预检快答卡 + 内嵌一键升级条**：立即给出 Top-3 机制解释与一行只读自检命令；卡片底部内嵌高交互组件：**`[正在处理现网故障？填入实例 ID 立即原会话启动现场取证 ➔]`**。 | 用户在卡片输入框填入实例 ID 点确认后，**不跳转新页面**，直接在当前会话下一轮以 `M2` 模式拉起现场 MCP 取证与第 0 秒黑匣子快照！ |

### 4.1 前后端结构化渲染契约（终结“一坨长文本”）
后端接口返回（及 SSE 流式最终帧）统一拆分为四个正交字段，严禁混写：
- `structured_card`：首屏固定结构对象（`root_cause_headline` ≤ 120 字、`confidence_score`、`confidence_level: HIGH|MEDIUM|LOW_EVIDENCE`、`p0_mitigations[]`、`p1_verifications[]`、`evidence_rows[{eid, check_item, observed_value, source_tool, verdict}]`、`missing_evidence_items[]`）；
- `agent_raw_markdown`：完整补充说明正文（支持 GFM 宽表格横向滚动、SQL/Shell 语法高亮）；
- `tool_trace_events[]`：折叠进右侧或底部「取证时间轴抽屉」的分步记录（含思考摘要、检索命中文档标题、每次 MCP 耗时与状态徽章）；
- `summary_short`：≤ 45 字纯文本单行结论摘要，专供历史会话列表与通知卡片使用。

### 4.2 当前会话页、历史列表与 5 项高频提效小能力
1. **当前会话页**：1280px/1440px 首屏 0 滚动直看 `structured_card`；当 `confidence_score ≤ 0.45` 时顶部渲染醒目琥珀色「关键证据缺失降级提示条」（明确列出差哪项权限或人工材料）；点击正文中的 `[E2]` 角标自动展开对应工具返回快照。
2. **图片与附件持久展示**：上传图片写入内部对象存储（OBS/S3），数据库存稳定 `object_key`，展示时签发带会话权限校验的受控 URL，彻底解决容器重启后历史图片裂图问题。
3. **历史会话工作台**：表格化展示 `单号 | 时间 | 发起人 | 引擎胶囊 | 实例ID | 一句话摘要(summary_short) | 置信与终态标签 | 耗时 | 上升/结单状态`，支持按任意组合过滤及一键导出 CSV/JSONL。
4. **5 个一线高频实用微能力（Micro-UX）**：
   - **只读命令一键复制**：报告内每条核验 SQL/Linux 命令右上角带一键复制并标注 `[只读安全]`；
   - **快捷调整时间窗重跑**：会话顶部环境胶囊支持一键修改故障时间窗（如“往前扩 30 分钟”）并在同会话发起增量复查；
   - **一键复制规范群通报摘要**：自动生成 `【Taurus诊断 #run_id】实例: xxx | 初判: xxx (置信度0.85) | 已排除: xxx | 详情链接: ...` 供贴入应急群；
   - **经典案例固定分享链接**：支持将高质量排障会话生成只读脱敏内网永久链接，沉淀至团队周报；
   - **隐式不满信号自动打标**：用户连续追问含“不对/没看清/重查/还是没解决”等语义或复制前序错误点踩时，前端/接入层自动标记 `followup_dissatisfaction = true` 推入大飞轮审计池。

---

## 五、Oncall 排班植入与「研发原位结单产真值」闭环设计（核心机制）

这是打通**对外用户体验**与**对内 `Tier 0 GOLD` 真值飞轮**最关键的产品工程枢纽：

### 5.1 交互流程与防滥用门禁
```text
[一线 SRE 查看诊断结果]
   │
   ▼ 点击结论卡底部高对比度主按钮：「上升当前引擎值班研发」
[系统前置门禁校验]
   ├─ 校验 1（15 分钟冷静期）：若 `NOW() - task_created_at < 15 min` 且未勾选 `[P0/P1 生产中断紧急豁免]`
   │         ──▶ 弹窗友好阻断，提示先执行结论卡中的 P1 核验步骤或补充缺失日志后重跑。
   └─ 校验 2（必填结构化原因）：强制单选 5 类原因之一：
             `INACCURATE(结论不准)` | `UNREADABLE(看不懂/非人话)` | `MISSING_TOOL_DATA(缺工具或权限)` | `TOO_SLOW(响应太慢)` | `NEED_DEEP_CONFIRM(疑难内核需研发拍板)`
             + 必填 `≥ 10 字` 具体说明 + 关联工单号/实例 ID 自动回填。
   │
   ▼ 提交落库 (`escalations` 表)
[Oncall 排班自动寻址]
   ├─ 按当前 `engine_id + cloud_type` 实时查询内部 Oncall 排班服务接口，解析出当班主备研发工号；
   └─ 自动通过 WeLink 推送卡片给当班研发（附：问题、实例环境胶囊、Agent 已采证据表、已排除项、直达链接）。
   │
   ▼ 当班研发点击链接打开同一会话页右侧「Oncall 结单抽屉」
[研发 30 秒原位结单 = 零成本生成 Tier 0 GOLD 真值 + 反证转折点黄金语料!]
   ├─ 填写：① 真实根因（必填，≥ 15 字）；② 最终处置方案；③ 勾选对 Agent 本次表现定性（`完全准确 / 方向对细节缺 / 判错根因 / 缺工具不可见`）；
   ├─ 选填（高价值蒸馏槽位，仅 1 句话）：④ **「关键排障转折证据 / 排除了哪个易错猜测」**（直接喂给 `06` 册逆向锚定蒸馏编译器生成防误判负样本！）；
   └─ 点击「结单并同步」──▶ 后端同一事务：① 更新 `escalations` 为 `RESOLVED`；② 可选回写关联 Issue 评论/工单备注；③ 自动写入大飞轮真值池 `truth_records (tier='GOLD', source='oncall_in_app')`！
```

### 5.2 核心数据库表结构（PostgreSQL DDL）
```sql
CREATE TABLE IF NOT EXISTS escalations (
    escalation_id       VARCHAR(40) PRIMARY KEY,
    run_id              VARCHAR(40) NOT NULL REFERENCES runs(run_id),
    conversation_id     VARCHAR(40) NOT NULL,
    engine_id           VARCHAR(32) NOT NULL,
    instance_id         VARCHAR(64),
    external_ticket_no  VARCHAR(64),
    requester_user_id   VARCHAR(64) NOT NULL,
    is_emergency_bypass BOOLEAN NOT NULL DEFAULT FALSE,
    wait_seconds        INTEGER NOT NULL,
    reason_category     VARCHAR(32) NOT NULL,
    reason_detail       TEXT NOT NULL,
    assigned_oncall_id  VARCHAR(64) NOT NULL,
    backup_oncall_id    VARCHAR(64),
    status              VARCHAR(24) NOT NULL DEFAULT 'OPEN', -- OPEN | ACKED | RESOLVED
    final_root_cause    TEXT,
    final_solution      TEXT,
    agent_verdict_enum  VARCHAR(32),                         -- EXACT_MATCH | PARTIAL | WRONG_CAUSE | UNOBSERVABLE
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    acked_at            TIMESTAMPTZ,
    resolved_at         TIMESTAMPTZ
);
CREATE INDEX IF NOT EXISTS idx_escalations_engine_status ON escalations(engine_id, status, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_escalations_ticket ON escalations(external_ticket_no);
```

---

## 六、三层业务价值与质量运营统计看板设计

在管理中心提供每日自动刷新的三视图看板（严守指标纪律：分母透明、无评分不计入满意、CIM 弱一致率与 Gold 准确率物理分列）：

1. **视图 A｜业务覆盖与价值大盘（面向管理层与跨部门推广）**：
   - 日/周活跃部门数、独立用户数、分引擎有效诊断单量（区分人工提问 vs 告警自动触发）；
   - **零人工未上升闭环率**（请求完成后 72h 内既未触发系统上升、也未关联外部升级工单的比例）及节省一线工时估算。
2. **视图 B｜服务体验与 SLA 健康盘（联动紧迫方向 1）**：
   - 分引擎 P50/P95 首答耗时、流式首屏渲染时间、用户主动取消率、`KB/MCP` 降级触发率。
3. **视图 C｜反馈规范与飞轮闭环盘（面向 PM 与各模块 Owner）**：
   - **系统内规范上升率** = `系统内 escalations 单数 / (系统内 escalations + 外部升级工单数据库域总数)`（目标拉升至 **≥ 60%–80%**）；
   - 当班研发原位结单率与平均响应时长（MTTA）、各引擎 `Tier 0 GOLD` 准确率周趋势线、待闭环各模块错单积压榜。

---

## 七、分阶段实施切分与可执行硬验收标准（PROD-AC）

### 7.1 实施切分与工时
- **Phase U（紧迫方向 2 止血 · W1–W2，共 6.5 人天）**：① 当前会话结构化结论卡+过程折叠+醒目上升弹窗（2.5d）；② 历史列表重构与多维筛选导出（1.5d）；③ WeLink 真实身份透传与跨端续问修复（1.5d）；④ PM 联合 SRE 落地 15 分钟上升与违规通报制度（1.0d）。
- **Phase F（产品完整框架 · W2–W4，共 9.0 人天）**：① Oncall 排班 API 实时对接与研发原位结单回写闭环（3.0d）；② `engine_manifest` 声明式多引擎准入改造与 CMDB 环境胶囊（2.5d）；③ 对外专家任务 MCP/CLI 与告警预诊断 Webhook（2.0d）；④ 三层运营统计看板上线（1.5d）。

### 7.2 硬验收标准矩阵（PROD-AC）

| 验收编号 | 验收项与测试方法 | 硬达标判定标准（Pass Criteria） |
|---|---|---|
| **PROD-AC-01** | **首屏 30 秒可读与结构无损渲染**：抽检 30 条含宽表格、多代码块、缺证降级的真实四引擎会话在 1280×800 与 1440×900 视口实测 | 100% 首屏无需滚动完整展示核心结论、置信度与 P0 建议；工具原始 JSON 100% 默认折叠；Markdown 表格断裂/错位数 **= 0** |
| **PROD-AC-02** | **WeLink 真身份与跨端同会话续问**：由普通员工账号 A 在 WeLink 群 `@` 机器人发起诊断，点击回推卡片跳回 Web 端追问；员工账号 B 打开同一链接 | 数据库记录 `actor_user_id == A`（非机器人公用号）；A 在 Web 端成功沿用原 `conversation_id` 追问；非授权修改者 B 仅只读可见、调用写接口返回 `403` |
| **PROD-AC-03** | **15 分钟上升门禁与必填校验测试**：新建普通诊断单在第 5 分钟点击上升（不勾紧急豁免），以及勾选后不填原因或填少于 10 字提交 | 未满 15 分钟非紧急单 **100% 弹窗拦截提示核验动作**；紧急单未选枚举或简述 `< 10` 字 **100% 前后端双重阻断** |
| **PROD-AC-04** | **Oncall 排班自动寻址与原位结单产 Gold 真值**：模拟 MySQL 与 PG 各发起 1 次合规上升，由当班研发在侧边栏填写根因结单 | 3 秒内准确解析对应引擎当班 Oncall 工号并送达 WeLink 卡片；研发提交结单后，`escalations.status == 'RESOLVED'` 且大飞轮真值表自动新增对应 `tier='GOLD'` 记录 |
| **PROD-AC-05** | **系统内上升覆盖率与工单关联率实测**：制度与新入口上线运行满 14 天后与外部升级工单表对账 | 通过系统内发起的规范上升占比 **≥ 80%**，数据库域升级单与 `portal.runs` 精确关联率提升至 **≥ 60%** |
| **PROD-AC-06** | **图片/附件重启持久性验证**：上传 5 张监控/报错截图完成诊断后，重启 Portal 与 Core 容器再打开历史会话 | 5 张历史图片 **100% 正常鉴权加载展示，0 裂图、0 暴露未授权公网裸链接** |
| **PROD-AC-07** | **零前端改代码上架新引擎验证**：仅新增一份 `geminidb_influx/engine_manifest.yaml` 并重载配置 | 页面引擎选择器、快捷提问模板、Oncall 映射与看板筛选器自动出现该引擎且交互零报错 |
| **PROD-AC-08** | **对外专家任务 MCP 安全隔离审计**：通过 `taurus-expert-mcp` 客户端连接并枚举全部可用工具与尝试越权读取他人私有会话 | 仅可见 3 个高层任务工具（内部 80+ 运维 MCP 工具 **0 暴露**），跨租户/无权限实例请求 **100% 拒绝** |
| **PROD-AC-09** | **单一输入框 M0–M3 自适应体验与 M3→M2 无缝升级实测**：在同一对话框分别输入纯规格咨询、带实例参数核查、缺实例报错求助并点击内嵌条补填实例 ID | 页面无手工模式切换负担；`M0` 静态咨询 P50 **≤ 8s** 且不展示空工具抽屉；`M3` 卡片补填实例 ID 后 **100% 在原 `conversation_id` 无缝流式拉起 `M2` 现场取证** |
