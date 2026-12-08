# Taurus 专家系统：现状核心痛点、四大深水区困局与根因全景分析

- **关联专题 Issue**：**[Issue #11](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/11)**（问题全景总账） · 上承 **[Epic #9](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/9)**（顶层架构总纲） · 下接 **[#1](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/1)** ~ **[#8](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/8)**、**[ #10](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/10)**
- **文档定位**：本分析聚焦**工程结构性问题、因果链与定界模型**（不包含任何内部原始运行导出、个人路径或真实工单样本），为“为什么必须从单点修补升级为大小飞轮体系”提供完整立项依据。

---

## 〇、整体工程攻关七要素总览（从单点修补走向系统复利）

| 维度 | 全局工程结论（面向内部攻关落地） |
|---|---|
| **1. 硬目标** | 服务可用率 `≥ 99.9%`、非取消异常中断 `< 1.0%`、进程崩溃续传 `RTO ≤ 60s`、滚动发版 `RTO = 0s`；统一入口下 `M0` 静态咨询 `3–8s`、`M2` 复杂诊断零人工自闭环冲刺 `80%+` 且缺证封顶 `≤ 0.45`、0 编造、0 高危误导；`M2` 第 0 秒黑匣子覆盖 `≥ 98%`；所有策略变更在同症状异根因对抗集 `0 退化`。 |
| **2. 历史架构（As-Is）** | Portal + 单 Worker + 独立 PG，通过旧 WebUI HTTP 后端间接驱动每引擎一个 Docker（Hermes + 散落巨型野生 Skill）；WeKnora 按引擎硬隔离且咨询/诊断混池；共享 MCP + 零散封装（依赖个人 Token）；旧 Issue 独立编排链；多组件共挤单台 VM（见第 1.1 节原版 PPT 图）。 |
| **3. 目标架构（To-Be）** | **两层聚焦演进**：① 业务边界锁死 **PPT 五模块服务化架构**（见第 2.1 节）；② 质量与体验层构建 **「前端合一交互+人话模板+三层运营页 ×（四层评测大飞轮 + 5 大模块小飞轮）× 6 大公共底座」**（见 [00-master-architecture.md](../architecture/00-master-architecture.md)）。*注：Agent Manager R4 重构参考已沉淀于外部 `TaurusExpertSystem/docs/r4/`，列为 `P2` 按需参考，不抢占当前核心攻关人力。* |
| **4. 遇到过的真实问题** | 归为 **7 类当前架构基础问题**（1.2 节）+ **5 类深水区核心工程瓶颈**（2.2 节）+ **4 大深水区结构性困局**（第 3 节）+ **4 类高可靠生死线断点**（第 4 节）+ **10 大模块核心问题总账 `ISS-U2-01..10`**（第 5 节）。 |
| **5. 单点解决能做什么 & 我们已改进了什么** | • **单点能立竿见影的事**：加 WeKnora `12s` 超时、补输出链路去截断、修 PG Top 10 报错 MCP、补白屏化安全命令、瘦身单个巨型 Prompt，可在 1–2 周内快速止血。<br>• **单点修补的天花板**：修好 A 故障导致 B 故障过拟合退化；故障恢复后现场湮灭无法离线复测；万篇脏语料持续污染检索；无原子执行权导致重启/并发仍出僵尸单与重复执行。<br>• **我们已完成的前置攻关**：外部完成 R4 Manager/Core 解耦参考实现与 20 项缺陷修复（`TaurusExpertSystem`）、独立建成零依赖评测与 5 大 MVL 预制模块仓（`taurus-eval` 6 阶段全链路仿真通过）、沉淀 ContextBase 双写底座（`RSIXDB/hindsight`）。 |
| **6. 从整体系统怎么彻底解决** | ① **P0-1 率先打透门面与交互**：重构统一前端交互、4 段式“人话”答题模板、三字段无损输出与 L1/L2/L3 三层运营看板（[11](../architecture/11-frontend-ux-answer-template-and-ops-portal.md) / `#12`）；② **P0-2 现网止血与黑匣子埋点**：落地 12s 检索熔断、僵尸单清理、首尾硬代码锁与第 0 秒黑匣子（[01](../architecture/01-reliability-and-rto.md)、[04](../architecture/04-router-and-guardrail.md)）；③ **P0-3 立住评测门禁**：完成 6 跳现网代码排查与 6 项评测能力落地（[12](../architecture/12-evaluation-engineering-and-code-audit.md) / `#3`）；④ **P0-4~P0-6 并行拉升诊断准确率**：MCP 网关与白屏安全命令（[05](../architecture/05-mcp-gateway-and-sandbox.md)）、知识分池与 ContextBase 两周双写（[06](../architecture/06-knowledge-and-contextbase.md)、[10](../architecture/10-multi-engine-kb-sharing.md)）、三级渐进 Skill 治理（[07](../architecture/07-skill-governance-and-sandbox.md)）。 |
| **7. 模块小飞轮 vs 整体大飞轮各自解决什么** | • **五大模块独立小飞轮**：解决“单模块高频局部退化与慢反馈”——路由/MCP/知识/Skill/运行时各带定向切片基准（秒级～分钟级），在模块内部消化掉 80% 低级错参、路由错、毒药知识与坏 Skill。<br>• **整体系统大飞轮**：解决“跨模块扯皮定界、修 A 坏 B 过拟合、已恢复故障离线交互评测与线上活故障净收益证明”——靠 Oracle 反事实定界精确派单、四层评测（E1–E4）守总门禁、Oncall 原位结单反哺 `GOLD` 真值。 |

---

## 一、当前架构原图（PPT 原版）与暴露的 7 类基础问题

### 1.1 当前架构原图（Portal 承接新入口，执行仍依赖 WebUI 后端）

![当前架构：Portal承接新入口，执行仍依赖WebUI后端](../assets/arch-current-as-is.png)

### 1.2 当前架构暴露的 7 类基础问题（对照 PPT《当前问题与解决路径》）

| 问题类别 | 当前具体现象 / 待补项 | 期望解决方向 | 对应专题 Issue |
|---|---|---|---|
| **1. 代码与接口耦合** | 新 Portal 仍借旧 WebUI 后端启会话；管理 API 与执行调度混在一起 | 拆管理 API / Worker 调度 / Agent Core，保留旧接口兼容，旧后端退役后仍可查历史与续问 | [#1](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/1) · [#8](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/8) |
| **2. 身份与后续交互** | 企业 IM 任务记在助手账号，网页能查但不能追问；缺项、补充与真取消状态不清晰 | 绑定真实用户实现同人跨入口续问；明确补充是否采用、取消是否真正穿透停止 | [#2](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/2) · [#1](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/1) |
| **3. 图片、资料与 Skill 管理** | 图片显示与持久引用不稳定；野生 Skill 散落在容器且无统一版本 | 统一文件 ID/权限/保留策略；Skill 按版本治理发布、加载并在报告中可追溯 | [#2](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/2) · [#7](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/7) |
| **4. 知识与来源不足** | 资料重复、解析错误、知识孤岛与版本适用条件缺失；活经验难沉淀 | 清洗去噪、补全版本与适用域前缀、打通受控活语料提纯与对照测试 | [#6](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/6) · [#10](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/10) |
| **5. 工具差异与安全边界** | 外部封装与自研工具并存，个人 Token 仍需刷新；缺白屏安全限制与防注入 | 优先切机机账号并保留用户审计；统一 MCP 安全网关、白名单与 SQL AST 只读硬拦截 | [#5](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/5) |
| **6. 评分与效果闭环跟踪** | 反馈缺少评分、统计、低分归因及专家处理闭环，难以客观评估版本进退 | 建立 Oncall 原位结单真值流转 + 统一自动评测与版本回归对照门禁 | [#2](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/2) · [#3](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/3) |
| **7. 单机瓶颈与运维职责** | 多引擎、知识库与 PG 共挤单台 VM；故障接管、扩容与换包回退机制待落实 | 迁云数据库 PG + 节点列表弹性扩展 + 原子续传恢复、滚动发版与 10s 回退 | [#1](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/1) · [#8](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/8) |

---

## 二、五模块总体架构（PPT 原版）与深水区 5 类核心工程瓶颈

### 2.1 五模块解耦服务化总体架构（PPT 原版）

![总体架构先行：五模块解耦服务化架构](../assets/arch-five-module-ppt.png)

### 2.2 深水区 5 类核心工程瓶颈（对照 PPT《深水区五大核心工程突破》）

| 核心突破维度 | 锚定模块 | 深水区具体问题（提炼观点 : 具体痛点） | 系统解法与对应 Issue |
|---|---|---|---|
| **1. 诊断准确率跃升** | 模块 `[4]` / `[3]` | • **知识提质/活经验/进化难**：手册滞后、活经验进不来，文件式库管不住记忆/Skill 倒逼建 Agent 数据底座<br>• **检索混淆与缺证乱答**：路由与库内召回混用漏步骤，缺日志证据仍敢强行编造 | 活语料四态提纯 + ContextBase（[#6](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/6) · [#10](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/10)）+ 两级检索与数学置信封顶门禁（[#4](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/4)） |
| **2. 工具高准稳安** | 模块 `[5]` MCP | • **选错与断流低效**：百余接口裸包致错参，时区偏移/EOF/静默 0 结果频发<br>• **生产越权风险**：绝不容许一次误写、注入或全表大查询拖垮现网 | 统一 MCP 网关契约治准与稳（预算 / `NotFor` / 治 EOF）+ 纵深安全硬拦截（[#5](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/5)） |
| **3. 代码分级定界** | 模块 `[3]` + 代码源 | • **全仓错版拖慢**：百万行大仓扫得慢，拿 master 分支看老实例经常判反<br>• **运维研发目标割裂**：值班等不起半小时啃代码，关键要快恢与无损交研发修 Bug | CMDB 版本精确锚定 Commit + Worktree 快照 + L1 分钟快恢 / L2 研发定界回流（[#4](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/4) · [#6](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/6)） |
| **4. 生产高可靠观测** | 模块 `[2]` + 监控 | • **变更窗口严苛**：任务一旦中断立刻引发人工升级单爆增<br>• **长任务黑盒盲区**：长耗时任务卡在排队、模型还是哪条 MCP 不可见 | 云 PG 幂等 `claim` 原子续传 + 引擎容器硬隔离 + Phoenix 请求级 Trace & Grafana 监控（[#1](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/1) · [#8](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/8)） |
| **5. 自进化与规模复用** | 模块 `[1]` -> 全局 | • **进化失真与片面**：半成品易反污染，靠零散补文档和叠 Prompt 越改越脆<br>• **跨引擎/跨团队复用难**：其他引擎与兄弟团队缺人力啃底座与评测，难低成本复用 | 闭环语料准入 + 三轨协同进化 + 大小飞轮四层评测总门禁 + 底座直接复用与方法论复制（[#3](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/3) · [#7](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/7) · [#9](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/9)） |

---

### 2.3 问题全景因果地图（表层症状 → 深水区困局 → 架构解题映射）

```mermaid
flowchart LR
    subgraph S1["表层业务痛点 (一线真实体感)"]
        P1["长单卡死 / 异常取消 / 僵尸悬停"]
        P2["简单咨询太慢 / 跨引擎串台"]
        P3["结论像机器腔 / 缺证照样瞎编高危建议"]
        P4["修好 A 故障导致 B 故障退化"]
        P5["升级工单难回溯 / 改完策略无法验证"]
    end

    subgraph S2["四大深水区结构性困局"]
        D1["困局 1: Skill 过拟合陷阱\n超长单文件 + 个案补丁堆叠"]
        D2["困局 2: 咨询与诊断混池混链\n浅层 FAQ 淹没深度诊断"]
        D3["困局 3: 三源脏语料直灌\n敷衍工单 / 群聊错猜 / 废命令入库"]
        D4["困局 4: 易逝现场评测死穴\n故障恢复后瞬时内存态湮灭"]
        D5["底座断点: 无硬超时熔断 / 单机紧耦合"]
    end

    subgraph S3["系统性架构解法 (对应 GitHub Issues)"]
        I1["#1 & #8: 硬超时熔断 + 状态机续传 + 六大底座"]
        I2["#2 & #4: 统一入口 M0-M3 分流 + 首尾硬代码锁"]
        I3["#5: MCP 网关错误归一化 + 第0秒快照束 + 白屏沙箱"]
        I4["#6 & #10: 四维分池 + 四态提纯 + ContextBase 切换"]
        I5["#7: Anthropic 三级渐进 Skill + 反例消融门禁"]
        I6["#3: 第0秒黑匣子 + 四层离线/影子评测总门禁"]
    end

    P1 --> D5 --> I1
    P2 --> D2 --> I2
    P3 --> D5
    P3 --> D2
    P3 --> I2
    P3 --> I3
    P4 --> D1 --> I5
    P4 --> D3 --> I4
    P5 --> D4 --> I6
```

---

## 三、四大深水区结构性困局解剖

如果只停留在“零散修几个 MCP、洗一批文档、加几段 Prompt、搭一套静态题库”的表层动作，系统必然陷入以下四个深水区死结：

### 困局 1：Skill 过拟合陷阱（In-Context Overfitting）
- **根因机制**：把单次历史故障的事后根因或大量开源数据库教科书常识不断硬塞进常驻 `SKILL.md`（导致单次注入文本膨胀至数万字量级），在概率上等价于推理期的**单样本强先验锚定**。
- **工程后果**：既造成严重的上下文注意力稀释（Lost-in-the-Middle）与耗时飙升，更导致遇到“**同症状、异根因**”的新故障时出现严重隧道视野——**修好一个 Case，反而让另几个 Case 不如裸模型**。
- **对应破局**：**[Issue #7](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/7)**（[07-skill-governance-and-sandbox.md](../architecture/07-skill-governance-and-sandbox.md)）——Anthropic 三级渐进披露 + 偏门经验三向无损安放 + `No-Skill` 与同症状异根因对抗消融门禁。

### 困局 2：咨询与诊断混池、入口与物理路由失配
- **根因机制**：未区分静态咨询（参数/规格/概念问答）与深度故障诊断（现场取证/多轮反证）；同时信任用户手选引擎而非权威 CMDB 实例元信息。
- **工程后果**：纯静态咨询被迫走重型诊断链路慢如蜗牛；深度故障诊断检索 Top-5 被海量浅层客服 FAQ 淹没；跨引擎路由错配导致调错引擎工具、查错知识库。
- **对应破局**：**[Issue #2](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/2)** & **[Issue #4](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/4)**（统一输入框 + 后台 `M0–M3` 四态自适应分流 + 首跳 CMDB 物理纠偏 + 咨询/诊断双池物理隔离）。

### 困局 3：三源脏语料直灌与多引擎“知识饥饿 vs 毒药污染”
- **根因机制**：
  - 外部工单含大量对客安抚辞令（如“偶发网络抖动/已重启恢复”），应急大群前大半楼层是排障早期的错误头脑风暴猜测，专家终端记录混杂刷屏日志与敏感凭据——不经解缠、逆向锚定与脱敏编译直接切片入库，只会系统性毒害检索；
  - 多引擎知识库“纯硬隔离”导致衍生引擎知识饥饿，“无防线混搜”又会把标准单机引擎的旧机理（如 `SHOW SLAVE STATUS / xtrabackup / 本地 SSD`）污染到存算分离等衍生引擎上。
- **对应破局**：**[Issue #6](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/6)** & **[Issue #10](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/10)**（[06-knowledge-and-contextbase.md](../architecture/06-knowledge-and-contextbase.md) · [10-multi-engine-kb-sharing.md](../architecture/10-multi-engine-kb-sharing.md)）——三源四态提纯编译器 + 四维正交受控共享网关 + 平滑双写演进至 ContextBase。

### 困局 4：易逝现场下的离线评测与定界死穴（Off-Policy Eval under Ephemeral State）
- **根因机制**：数据库生产故障通常在十余分钟内恢复，关键的瞬时内存态（锁等待、活跃会话、复制线程、缓冲池状态）随即物理湮灭；生产环境禁止重放故障，全集群物理复现成本太高，而新改的 Skill/策略往往会调用**历史轨迹从未录制过的新工具**。
- **工程后果**：没有可靠的离线交互评测环境，就无法科学定位“到底是工具错、知识错、Skill 错还是模型错”，也无法在上线前证明改动的真实净收益，最终退化为“凭感觉拍脑袋改 Prompt”。
- **对应破局**：**[Issue #3](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/3)** & **[Issue #8](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/8)**（进单第 0 秒旁路黑匣子快照 `Flight Recorder` + 四层离线/影子评测体系 + Oracle 阶梯反事实定界 + 四步生产实证铁律）。

---

## 四、紧迫方向 1：可用性与高可靠生死线断点（对应 [Issue #1](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/1)）

在一线高频使用场景下，若基础稳定性不过生死线，就没有真实流量和系统内规范上升，飞轮根本转不起来：

| 断点编号 | 典型故障表现 | 工程根因 | 目标硬指标（验收线） |
|---|---|---|---|
| **REL-GAP-01** | 下游检索长尾超时拖死整单 | 知识检索与 MCP 缺乏外宽内严分级超时预算与三态熔断器 | 知识检索 `12s` 硬熔断降级（0 重试）继续跑 MCP；故障窗口快返 `< 50ms` |
| **REL-GAP-02** | 高比例异常取消与 `reconciling` 僵尸悬停单 | 缺少租约（`lease`）、代际令牌（`fencing_token`）巡检对账与真取消进程穿透 | 滞留 `> 300s` 僵尸单 `= 0`；非用户主动取消异常中断率 `< 1.0%`；取消 `≤ 5s` 穿透强杀 |
| **REL-GAP-03** | 单机多引擎紧耦合、重启即断、无跨节点续传 | 入口、调度与执行耦合在单台 VM，缺乏 R4 解耦与容器资源硬隔离 | 进程崩溃自动续传 **`RTO ≤ 60s`**；滚动发版 **`RTO = 0s`**；云 DB 切换 `RTO ≤ 2 min` |
| **REL-GAP-04** | 下游凭据静默过期引发批量 401 | 依赖个人短期令牌，缺乏机机账号与提前续期预警 | 机机双缓冲提前续期 + TTL 告警 + 缺证硬封顶不瞎编 |

---

## 五、紧迫方向 2：十大已知模块核心问题总账（`ISS-U2-01` ~ `ISS-U2-10`）

| 问题编号 | 归属模块 | 抽象问题定义与根因 | 对应解决 Issue | 销账硬验收门槛 |
|---|---|---|---|---|
| **ISS-U2-01** | 路由与分流 | 跨引擎路由错配，且静态咨询与深度故障诊断混流 | [#4](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/4) | CMDB 物理纠偏上线；`router-bench`（含四态分流）准确率 `≥ 98.5%` |
| **ISS-U2-02** | Prompt / Skill | 单次输入极度膨胀，野生窄 Skill 堆叠引发过拟合退化 | [#7](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/7) | 首轮基础输入压降 `≥ 60%`；过拟合负优化 Skill 消融清退 |
| **ISS-U2-03** | MCP 加固 | 部分引擎工具报错率偏高，且存在报错被静默吞噬为“空数组” | [#5](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/5) | 统一错误归一化；高频报错压至 `< 2.5%`，Top 10 工具重放通过率 `≥ 95%` |
| **ISS-U2-04** | MCP 扩面 | 缺乏受控白屏化只读日志检索通道，大日志下载易超时爆 Token | [#5](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/5) | 白屏化原子命令过 35+ 红队防注入拦截测试（100% 拦），大日志单 `15s` 内完单 |
| **ISS-U2-05** | 知识分池清洗 | 知识检索长尾超时 + 浅层 FAQ/过期文档淹没深度排障检索 | [#1](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/1) · [#6](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/6) | `12s` 熔断上线；咨询/诊断池物理分治，诊断池 `Noise@5` 降 `≥ 50%` |
| **ISS-U2-06** | 知识闭环 | 定界出的知识缺失与版本差异混淆缺少专人闭环机制 | [#6](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/6) · [#10](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/10) | 首批核心知识缺口 100% 建账闭环，原题离线虚拟回放转正率 `≥ 85%` |
| **ISS-U2-07** | 静态与活语料 | 缺 Spec/源码部署术语卡片；群聊与终端经验缺脱敏提纯标准 | [#6](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/6) · [#5](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/5) | 静态核心卡 `Hit@5 ≥ 90%`；四态提纯编译器 100% 拦截未闭环猜测与敷衍单 |
| **ISS-U2-08** | 渐进 Skill | 野生 Skill 无版本散落，偏门经验硬塞主干或面临丢失 | [#7](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/7) · [#10](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/10) | 100% 按三级渐进披露收编（`SKILL.md ≤ 200 行`），偏门经验三向无损安放 |
| **ISS-U2-09** | 输出护栏与 UI | 缺证/鉴权失败时模型仍迎合瞎编根因与高危指令；报告可读性差 | [#2](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/2) · [#4](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/4) | 4 段式“人话”卡片 + `τ_cap ≤ 0.45` 代码封顶；缺证陷阱题 0 瞎编、0 高危建议 |
| **ISS-U2-10** | 反馈与黑匣子 | 上升入口弱导致工单关联率低；故障恢复后缺失瞬时内存快照 | [#2](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/2) · [#3](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/3) · [#8](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/8) | Oncall 原位结单拉升关联率至 `≥ 60%`；`M2` 第 0 秒旁路黑匣子覆盖率 `≥ 98%` |

---

## 六、正交二维错因定界模型（彻底终结模块间扯皮）

为避免“拿到错单后 MCP、知识、Skill、模型各执一词”，我们建立 **「发生阶段 × 责任归属」正交二维定界体系**（详见 [error-analysis-methodology.md](../playbooks/error-analysis-methodology.md) · [diagnosis-eval-playbook.md](../playbooks/diagnosis-eval-playbook.md)）：

```mermaid
flowchart TD
    B["输入: 单次运行全息轨迹包 Canonical Trace Bundle v2.1"] --> L1["Layer 1 确定性硬信号扫描\n超时 / 401 / 工具报错 / 路由错配 / 截断"]
    L1 -->|"命中硬断点"| F1["直接派单: 运行时 #1 / 路由 #4 / MCP #5"]
    L1 -->|"过程工具正常"| L2["Layer 2 忠实度与推理过程审计\n是否缺证瞎编 / 忽略反证 / 跳步猜结论"]
    L2 --> Q["Layer 3 Q1-Q4 四象限冲突裁决\n结合 Tier0 GOLD 真值与反事实注入剥离"]
    Q -->|"Q1 过程严谨 + 结论对"| OK["PASS: 沉淀正向样板"]
    Q -->|"Q2 过程造假却蒙对"| H["FAIL (HALLUCINATION): 追责护栏 #4 & Skill #7"]
    Q -->|"Q3 结论错"| OC["Oracle 阶梯反事实定界\n注入真知识 / 剥离 Skill / 补工具"]
    Q -->|"Q4 过程严谨但与外部口径冲突"| SME["打包离线 HTML 推专家 60s 仲裁晋升 GOLD"]
    OC --> R1["知识缺口/毒药 -> 派单 #6"]
    OC --> R2["Skill 过拟合/漏分支 -> 派单 #7"]
    OC --> R3["取证能力缺失 -> 派单 #5"]
```

---

## 七、问题 → 解决方案 → 专项 Issue 完整追溯表

| 问题域 | 对应总纲与专题文档 | 跟踪 Issue | 当前工程状态 |
|---|---|---|---|
| **问题全景与立项依据** | [PROBLEM-ANALYSIS.md](PROBLEM-ANALYSIS.md)（本文） | **[#11](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/11)** | `DESIGN_SPEC` |
| **顶层竞争力与全景总纲** | [COMPETITIVENESS.md](COMPETITIVENESS.md) · [00 总纲](../architecture/00-master-architecture.md) · [09 MVL](../architecture/09-mvp-loop-bootstrap.md) | **[#9](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/9)** | `DESIGN_SPEC` / MVL 外部仿真 `EXTERNAL_E2E_VERIFIED` |
| **高可靠、超时熔断与 RTO** | [01 高可靠与 RTO](../architecture/01-reliability-and-rto.md) · [08 共同底座](../architecture/08-shared-foundation-and-infra.md) | **[#1](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/1)** · **[#8](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/8)** | `DESIGN_SPEC` / 生产 `NOT_RUN` |
| **产品合一交互与 Oncall 真值** | [02 产品体验与 Oncall](../architecture/02-product-experience-and-oncall.md) | **[#2](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/2)** | `DESIGN_SPEC` / 生产 `NOT_RUN` |
| **四层离线/影子评测与大飞轮** | [03 大飞轮与总门禁](../architecture/03-macro-flywheel-and-release-gate.md) | **[#3](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/3)** | `EXTERNAL_E2E_VERIFIED`（`taurus-eval`） |
| **M0–M3 分流与末跳证据护栏** | [04 路由与护栏](../architecture/04-router-and-guardrail.md) | **[#4](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/4)** | `EXTERNAL_E2E_VERIFIED`（`taurus-eval`） |
| **MCP 网关、T=0 快照与白屏沙箱** | [05 MCP 网关与沙箱](../architecture/05-mcp-gateway-and-sandbox.md) | **[#5](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/5)** | `DESIGN_SPEC` / 生产 `NOT_RUN` |
| **知识分池、四态提纯与 ContextBase** | [06 知识治理](../architecture/06-knowledge-and-contextbase.md) · [10 多引擎共享](../architecture/10-multi-engine-kb-sharing.md) · [双写计划](../plans/contextbase-dual-write.md) | **[#6](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/6)** · **[#10](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/10)** | `DESIGN_SPEC` / `DRAFT_FOR_REVIEW` |
| **三级渐进 Skill 治理与消融沙箱** | [07 Skill 治理与沙箱](../architecture/07-skill-governance-and-sandbox.md) | **[#7](https://github.com/zcimon57-svj/taurus-agent-architecture/issues/7)** | `EXTERNAL_E2E_VERIFIED`（`taurus-eval`） |
