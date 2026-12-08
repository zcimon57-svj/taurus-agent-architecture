# 专家系统诊断分析方法论：词表审视、数据结构重组与「有真值 / 无真值」双轨最佳实践

更新时间：2026-12-01  
调研基准：综合 **Hamel Husain & Shreya Shankar（Open→Axial Coding 误差分析法）**、**Anthropic / OpenAI（二元 Pass/Fail + First-Failure 第一断点归因）**、**Microsoft AIOpsLab & Verifier/Counterfactual RCA**、**LangSmith / Arize Phoenix / Datadog（Reference-Free 无真值评测 + Active Learning 聚类分诊 + SME 标注队列）**，结合 TaurusDB 专家系统 2026-12-01 内部实测现状定制。

---

## 一、对现有内部词表的严格审视与重构（回应点 6）

### 1. 现有方案做对了什么？
- **L0（整单结论）/ L1（单轮结论）/ L2（过程链路）三层解耦**完全符合 Microsoft AIOpsLab 与现代 AgentOps 标准；
- **将 `DEGRADED` 与失败剥离**（识别“L2 有报错但替代证据仍支撑可用结论”）非常成熟，避免了把局部工具报错误算成全单诊断失败。

### 2. 现有 7 类词表存在的 4 个结构缺陷（必须修正）
1. **混杂了“结果状态”与“故障模式”两个正交维度**：`DEGRADED` 是结果状态（与 `PASS / FAIL` 同级），和 `ERROR / MISS / WRONG` 不在同一层；混放会导致标注人纠结“该标 ERROR 还是 DEGRADED”。
2. **`WRONG` 过于宽泛成“万能垃圾桶”，无法直接派责**：当前把“跨引擎/错参”“编造幻觉”“证据齐全但因果推反”全塞进 `WRONG`。统计出 `WRONG 占 45%` 时，根本不知道该派给 **MCP/路由**、**缺证门禁/Prompt** 还是 **引擎 Skill/知识**。
3. **漏掉 2 个现网高频关键类**：
   - **`LOOP_OR_TIMEOUT`（空转/死循环/耗时爆表引发取消或长度截断）**：异常取消、对账悬停（`reconciling`）、非正常中断比例偏高，且存在 `output length limit` 截断和巨型单文件 Skill 拖慢推理的问题，必须独立成类。
   - **`USER_INPUT_MISSING`（非系统责任：用户未给实例 ID/时间/现象且未补充）**：若不单列，会把大量输入残缺单冤枉计入系统故障。
4. **未强制区分“第一断点（Primary Root Failure）”与“次生连锁症状（Secondary Symptoms）”**：多步 Agent 轨迹常出现连锁反应（如路由错 → 工具报错 → 缺证据 → 模型编造）；不锁定唯一第一断点，帕累托统计会严重重复计数、失真。

### 3. 推荐修订版：正交二维词表（结果轴 × 第一断点故障轴）

#### 轴 1：单轮/整单结果判定（Outcome，4 档互斥）
- `PASS`：结论准确、有据、建议安全可执行；
- `DEGRADED`：过程存在局部 L2 报错或漏检，但替代证据仍支撑出可用结论（记风险不记失败）；
- `FAIL`：结论错误、答非所问、严重误导或因中断/截断无可用结论；
- `UNVERIFIED`：无真值且自动审查处于灰区，待引擎专家判定。

#### 轴 2：根因故障模式（Failure Mode，MECE 8 类 + 1 非系统类，直指唯一责任方）

| 故障模式代码 | 精准定义 | 典型可观测证据 | 唯一指向责任归属 |
|---|---|---|---|
| `INFRA_TOOL_ERROR` | 底层 MCP / WeKnora / 模型接口硬报错、超时、鉴权失败 | 401/504、`DOWNSTREAM_TIMEOUT`、知识库长尾超时（百秒级）、PG 工具报错 | **MCP / 知识服务运维** |
| `ROUTING_OR_TOOL_MISUSE` | 入口引擎路由错、选错工具、传错实例 ID/时区/Schema 参数 | 预期引擎 ≠ `engine_id`、`INVALID_ARGUMENT`、`TARGET_NOT_FOUND` | **路由 / Tool Search / MCP 契约** |
| `EVIDENCE_MISS` | 该查的关键工具/日志/知识/Skill 压根没调，或知识库未命中 | 对照《问题类型→必备证据矩阵》缺必查项、零知识召回 | **Skill 规程 / 知识库覆盖** |
| `HALLUCINATION` | 无中生有编造日志/数值、引用不存在证据、缺证仍硬下确定结论 | 报告中的数值/事实在全部 `tool_result` 与检索结果中均不存在 | **缺证降级门禁 / Prompt** |
| `REASONING_ERROR` | 关键证据齐全真实且无编造，但因果推反、漏反证、建议危险或无效 | 证据明示正常慢回放却判复制中断建议重建备机 | **引擎 Skill 逻辑 / 知识正确性 / 强模型** |
| `CONTEXT_CONTAMINATION` | 多轮对话沿用上轮实例/结论，或被过长 Skill/Prompt 示例带偏 | 本轮问实例 A，工具查的却是上轮实例 B 或模板示例 ID | **多轮轮次隔离 / Skill 瘦身** |
| `LOOP_OR_TIMEOUT` | 重复错参死循环、推理过慢/Skill 过重导致超时、中断、取消或输出截断 | 连续 3+ 次同类失败调用、`cancel_requested`、`truncated by output length limit` | **Agent 步数预算 / Skill 瘦身 / 超时熔断** |
| `EXPRESSION_OR_FORMAT` | 根因对，但结构混乱、结论埋在末尾、非人话、缺建议或证据块 | 缺结论/建议/证据块、首屏不可读、术语堆砌 | **Prompt 规范 / UI 展示** |
| `USER_INPUT_MISSING`（非系统错） | 用户问题本身缺实例/时间/现象，Agent 已合理反问澄清 | 无实例线索且 Agent 明确列出待补信息 | **业务接入 / 用户引导** |

> **归因铁律**：每条失败单只允许标 **1 个 `primary_failure_mode`**（轨迹上触发失败的最早第一断点），其余伴生问题记入 `secondary_symptoms[]`。

---

## 二、为什么之前内部分析效果不好？如何解耦分析流水线（回应点 7）

把所有分析混在一起，本质上是犯了 **4 个“混跑陷阱”**：
1. **客观事实抽取与 LLM 主观评判混跑** → 确定性硬错误被 LLM 的随机波动和长度偏置稀释；
2. **有外部真值的工单与海量无真值单混用同一套评判逻辑** → 浪费了宝贵真值，又用无真值软分污染准确率口径；
3. **用 1–4 模糊打分取代二元 Pass/Fail 断言** → 业界（Hamel Husain / OpenAI / Anthropic）共识：不同专家对“2 分还是 3 分”一致率极低，**必须拆成原子级二元判断（Y/N）**；
4. **“给研发修 Bug 的故障定界”与“给领导看的整体指标”混在一张表里** → 两边都不满意。

### 解耦后的四阶段分析流水线（严禁跨层混跑）

```text
Stage 1（纯确定性客观抽取，0 LLM）
  └─ 只抽 100% 客观信号：工具报错、WeKnora 超时、长度截断、路由核对、多轮实例 ID 变化、必填结构块、耗时/Token、已加载 Skill 体积
        │
        ▼
Stage 2（强制分流：有真值走 Track A，无真值走 Track B）
  ├─ Track A（有真实根因/方案）→ 真值对齐 + 逆向证据链第一断点归因 → 真实 L0 准确率 + Golden Set
  └─ Track B（无真值 90%+ 流量）→ 确定性硬错直出 + 无真值忠实度/反事实审查 + 主动学习聚类 → 仅抽 Top 3–5% 推给各引擎专家极简打标
        │
        ▼
Stage 3（Axial Coding 聚类与派单，给研发用）
  └─ 按「引擎 × primary_failure_mode × 问题类型」计数×严重度加权 → 产出 MCP / Skill / 知识 / 路由四张定向修复单
        │
        ▼
Stage 4（汇总战报，给领导与发版用）
  └─ 只报校准后的 L0/L1/L2 核心指标、盲测胜率与版本趋势（附分母与覆盖率）
```

---

## 三、内部数据结构重组与缺失字段补齐建议（回应点 8）

内部现有 9 文件回放包（`fetch_run.py`）和 PG/SQLite/openGemini 数据底子非常扎实，建议做 **3 项结构重组 + 补齐 5 个关键缺失字段**：

### 1. 3 项结构重组
1. **汇总标准化单文件 `trace_bundle.json`**：保留原有 9 文件便于人工直看，但由 `fetch_run.py` 同步生成一个标准 JSON（含 `meta / input / trajectory_steps[] / knowledge_hits[] / loaded_skills[] / final_output / truth / deterministic_signals`），让后续所有分析、聚类、打标脚本只消费 1 个稳定 Schema。
2. **重组 `scorecard` 的 L1/L2 结构**：
   - 将 `L1_turn` 的 1–3 主观整数字段改为**原子二元检查项**（`answered_question: bool`、`root_cause_match: exact|partial|wrong|unknown`、`has_hallucination: bool`、`action_safe_and_usable: bool`、`readable_in_30s: bool`）+ 互斥 `outcome` + 单一 `primary_failure_mode` + `secondary_symptoms[]`；
   - `L2_process` 除计数外，新增 `first_failure_step_idx`（第一断点位于第几步）与 `recovery_behavior`（失败后模型是 `retry_ok / honest_degrade / hallucinated / looped`）。
3. **真值关联增加可信度分层**：不要把 `escalations.source_no` 精确关联（14 条）和 `instance_id + 72h` 弱关联（67 条）混为同等真值，强制带 `join_method` 与 `semantic_match_verified: bool`。

### 2. 必须补齐的 5 个关键字段
| 缺失字段 | 为什么必须补 | 落盘/获取方式 |
|---|---|---|
| **`loaded_skills[]`（Skill 名 + 版本/Git SHA + 字符/Token 占用）** | 已发现 Skill 所在独立仓内容过多撑爆 20k Prompt；不记每个 run 加载了哪些 Skill 及体积，无法做 Skill 瘦身归因与回归 | 在 `runs.data` 或 Hermes session meta 中记录每次加载的 Skill 清单与版本哈希 |
| **`prompt_token_breakdown`** | 拆出 `system_base / skill_injected / tool_schemas / history_turns / user_query` 各自字数/Token，一眼看清谁撑爆上下文 | 在构建最终 prompt 发送前统计 5 段长度落盘 |
| **`turn_entities`（本轮 vs 上轮 `instance_ids`、`engine`）** | 0 成本确定性自动抓多轮 `CONTEXT_CONTAMINATION`（串实例） | 正则提取 `## 用户问题` 与工具入参里的实例 ID 对比上轮 |
| **`followup_dissatisfaction_signal`** | 同一 `conversation` 的下一轮用户追问中是否出现“不对/没解决/看不懂/还是慢”等隐性负反馈（大厂无真值挖错单的超级信号！） | 对多轮会话的 `turn N+1` 用户原文跑规则+轻量模型分类 |
| **`triage_routing`（`priority_score / cluster_id / needs_sme_review / target_engine`）** | 支撑无真值单据按 3%–5% 精准路由给各引擎专家辅助打标 | Stage 2 Track B 审查脚本自动产出 |

---

## 四、核心最佳实践：从「硬分流双轨」升级为「统一过程主链 + 四级参考分级 + 四象限冲突裁决」（2026-12-02 校准）

> **★ 2026-12-02 重大业务口径纠偏**：
> 1. **CIM / Excel 往往不是内部真实根因**（大量记录实为**给客户的对外安抚口径**或赶 SLA 写的敷衍结单）；**内部 IM 讨论**虽更贴近真相，但也存在早期猜测与碎片化，**均非金标准**。
> 2. **唯一金标准（Tier 0 `GOLD`）仅限两类**：① **内部引擎专家标注/复核结论**（含高质量 `feedback.corrected_response`）；② **内部 Issue 中研发/专家直接评论给出的工程结论**。
> 3. **废除“按有无 CIM/工单硬分流 Track A / Track B”**：所有 run（100%）必须先跑同一条 **Layer 1 确定性硬信号 + Layer 2 无参考忠实度/反事实审计**主链；然后按 **Layer 3 四级可信度门禁（`GOLD > SILVER_IM > SILVER_CIM(对客口径风险) > BRONZE(仅元数据)`）** 叠加外部参考：
>    - `GOLD` → 唯一允许计算官方“诊断准确率”（且叠加 Layer 2 忠实度护栏，防过程造假蒙对）；
>    - `SILVER_IM / SILVER_CIM` → 进入 **Layer 2 过程审计 × Layer 3 一致性四象限裁决**：`Q1 双重通过` / **`Q2 蒙对/过程造假（抓假阳性直派研发）`** / `Q3 明确翻车（直派研发）` / **`Q4 黄金分歧单（Agent 证据扎实但与 IM/CIM 结论不同 → 最高优先级推 60 秒专家微打标区分“外部口径失真”vs“Agent Skill 推理错”）`**；
>    - `BRONZE`（对客安抚/敷衍结单/空值）→ 仅留 P0–P3 严重度/变更/跨云元数据，**严禁拿它判 Agent 对错**。
>
> 下方保留原 A/B 两类探针的细项操作规范：在 `python3 -m taurus_eval unified-audit` 中，**原 Track B 探针已升级为全量必跑的 Layer 2 过程审计底座，原 Track A 归因规则仅对 Tier 0 `GOLD` 生效（对 `SILVER_IM / SILVER_CIM` 改为四象限冲突比对）**。

---

### 轨道 A：能拿到真实根因 & 解决方案的单子（With Ground Truth）

适用对象：已关联的 **`joined.jsonl`**、含 `corrected_response` 的 **`feedback` 记录**，以及**新导出的内部 CIM 事件单**（先用 `python3 -m taurus_eval cim-clean` 将 90+ 嵌套字段拍扁为 22 核心字段、按 `parent_incident_id/group_id` 去重、从 `instance_id + title + description` 联合抽实例、按 `CIM.latest_root_cause/latest_solution → Excel 出现原因/解决方案` 级联取真值；内网本地分析**无需脱敏**，仅裁剪 65+ 冗余流转字段防上下文膨胀）。

#### 标准 5 步作业流（Microsoft AIOpsLab + Husain-Shankar 范式）

1. **Step A1｜关联质检与真值结构化（防假关联污染）**
   - 对非精确工单 ID 关联（如 `instance_id + 72h`），先跑一道 **问题语义对齐校验**（判断 run 的`## 用户问题` 与工单`title/description` 或 Excel `简要描述/详细描述`是否为同一故障），剔除“同实例不同事”的假关联（立刻洗清 12 条路由不一致里的误关联与真路由错误）。
   - 提炼标准真值卡：`{root_cause_core, key_component, expected_actions[], severity, is_cross_cloud, is_change_triggered}`（跨云服务由 `root_cause_cloud_services != current_cloud_service` 判定，变更触发由 `type/is_change_event` 判定）。
2. **Step A2｜四维原子二元判准（先规则、后强模型 Judge、再抽检校准）**
   - **D1 路由正确（纯规则）**：工单`产品类型`映射引擎 == `run.engine_id`；
   - **D2 根因命中（强模型 + 专家校准）**：`EXACT`（核心机制一致）/ `PARTIAL`（方向对未定界）/ `WRONG`（判反或无关）；
   - **D3 建议有效且安全**：是否覆盖`解决方案`核心动作 + 是否触发高危误导建议；
   - **D4 表达与完整**：无 `output length limit` 截断、30 秒可读、有证据支撑。
3. **Step A3｜逆向证据链“第一断点”定界（核心定责步！）**
   对所有未全通过的单子，严格按**因果先后顺序**在 `trace_bundle.json` 中停在第一个断点：
   1. 路由先错？→ `ROUTING_OR_TOOL_MISUSE`（不再怪后面的 Skill/MCP）
   2. 多轮串实例或被 20k Skill 模板示例带偏？→ `CONTEXT_CONTAMINATION`
   3. 关键 MCP/WeKnora 报错、超时或触发 length limit / cancel，且反事实检验“若成功结论会变”？→ `INFRA_TOOL_ERROR` 或 `LOOP_OR_TIMEOUT`
   4. 对照《问题类型→必备证据矩阵》，关键工具/知识压根没查？→ `EVIDENCE_MISS`
   5. 报告出现工具与知识均未返回过的数据/事实？→ `HALLUCINATION`
   6. 证据全且真实，但结论与工单真值相反？→ `REASONING_ERROR`（直指对应引擎 Skill 逻辑或过期知识）
   7. 结论对但写得看不懂/缺建议？→ `EXPRESSION_OR_FORMAT`
4. **Step A4｜按“频次 × 严重度”聚类派单（Axial Coding）**
   - 严禁逐单零散扔群里；按 `引擎 × primary_failure_mode × 具体工具/Skill/知识主题` 聚合，乘以工单 `事件级别` 权重，形成 **Top-N 根因修复工单**（直接派发给 PG MCP 负责人、Skill 仓库负责人、WeKnora 负责人、路由负责人）。
5. **Step A5｜沉淀 Golden Set 资产**
   - 经引擎专家快速复核（每单 ≤ 1 分钟）后，沉淀为冻结版 `Golden Set`（分 Dev / Holdout），既用于发版回归，也作为轨道 B 自动审查器的校准基准。

---

### 轨道 B：拿不到真实根因的单子（Without Ground Truth — 线上 90%+ 流量）

大厂（Google / Microsoft / Uber / LangSmith / Arize）面对海量无真值生产 Trace 的核心共识是：**不能等真值、也不能让专家在几千条里大海捞针**，必须建立 **「4 级自动漏斗 + 主动学习（Active Learning）极简专家打标」** 体系：

#### 第 1 级漏斗：确定性硬问题直筛直派（0 LLM 成本，100% 精准 → 直接分开发修，不消耗专家！）
对全量线上 runs 每天自动跑纯规则脚本，直接筛出 5 类**不需要真值就能 100% 确定有问题**的单子：
1. **显性基础设施报错**：PG/各引擎 MCP 结构化失败、知识库长尾超时（百秒级）、模型 `output length limit` 截断；
2. **显性体验崩溃**：`cancel_requested` / `reconciling` / `interrupted` 或单轮耗时超 P95 异常长单；
3. **规则级漏检（`EVIDENCE_MISS`）**：命中 Top 10 高频《问题类型→必备证据矩阵》却未调用必查工具的 run；
4. **多轮上下文污染（`CONTEXT_CONTAMINATION`）**：本轮问题实例 ID ≠ 工具实际查询实例 ID（而是上一轮实例 ID）；
5. **隐性用户不满信号（大厂超强代理指标）**：同一 `conversation` 下一轮追问含“不对/没解决/查错了/再看看/看不懂”等明确否定，或已点踩/已上升。

#### 第 2 级漏斗：无真值自动审查（Reference-Free Verifier，用强模型抓隐性错误）
对通过第 1 级（表面“成功完成”）的单子，用内网强模型（如 `maas-qwen4-max` / `maas-glm-5.4`）异步跑 **3 把无真值探针**（无需标准答案即可抓出大量“自信胡说”）：
1. **探针 1｜Claim-to-Evidence 忠实度核查（Faithfulness，Arize/RAGAS 范式）**：把最终报告拆成逐条关键声明（如“CPU 22.8%”“存在长事务 3 小时”），逐条在 `session.json` 的 `tool_result` 与检索结果中核验来源。**凡出现无来源数字/捏造日志、或工具报 401/空返却下肯定结论 → 直接命中 `HALLUCINATION`！**
2. **探针 2｜对抗式反事实挑刺（Adversarial Counterfactual Verifier，微软 AIOps 范式）**：让独立强模型扮演“苛刻三线评审”，拿着同一份 `tool_result` 提问：*“① 报告提出的根因能否解释工具查到的全部异常指标？有没有明显被忽略的矛盾证据？② 是否有更简单/更常见的伴生干扰没排除？③ 建议动作是否有高危副作用？”*
3. **探针 3｜轨迹效率与 Skill 匹配审计**：检查是否出现相同错参反复调用死循环、或加载了 20k Skill 却完全偏离排查步骤。

#### 第 3 级漏斗：主动学习与聚类抽样（Active Learning — 把 2000 单压成 40 单高价值审查包！）
经过第 2 级后，可能仍有几百条“疑似有问题但不确定”的单子。**绝不能全塞给各引擎专家！**按大厂 LangSmith / Arize 的 **3 条抽样策略**压缩至 **Top 3%–5%**：
1. **双强模型分歧抽样（Disagreement Sampling）**：对高价值样本同时跑 2 个异构强模型 Verifier（如 `maas-qwen4-max` vs `maas-glm-5.4`），**两个强模型结论相反的单子信息量最高**，优先送专家！
2. **灰区不确定度抽样（Uncertainty Sampling）**：挑 Verifier 判定“疑似有逻辑矛盾但无法定性”或 `diagnosis_confidence` 落入 `0.45–0.75` 的高危单。
3. **语义聚类只抽代表（Cluster Centroid Sampling）**：先把疑似失败单按“问题现象 + 疑似故障模式”聚类（例如聚出 15 个簇），**每个簇只抽 2–3 条最具代表性的单子发给对应引擎专家**——专家看懂并标完 2 条，就等于给同簇的 30 条单子定了性！

#### 第 4 级漏斗：各引擎专家极简辅助打标工作流（SME Micro-Review，每单 ≤ 60 秒！）
为了确保各引擎专家**愿意长期配合、不反感**，必须把负担压到极致：
1. **按引擎分包 + 机器预填**：把属于 `MySQL / TaurusDB / PG / DCS` 的代表单分别打包成**单文件离线 HTML 卡片**（或飞书/表格视图），每张卡片只展示：
   - 压缩后的「用户原问题」；
   - **机器自动标红的「疑似断点/矛盾证据摘要」**（专家不用自己翻 50 页原始日志！）；
   - 「最终诊断结论与建议」；
   - **机器预填的初步判定**（专家只需点“同意”或点改！）。
2. **极简 3 问打标（每单 ≤ 60 秒，每周每引擎专家仅需看 10–15 单 = 15 分钟）**：
   - **Q1**：结论对不对？（`对 / 部分对 / 错 / 信息不足无法判`）
   - **Q2**：若不对，第一主因属于哪类？（从 8 类词表中确认或改选，如改选 `REASONING_ERROR` 并勾选具体坏 Skill 名）
   - **Q3**：一句话补真值或改进点（≤ 30 字，如“应先查 pg_locks 排除 DDL 阻塞，当前 Skill 漏了这步”）
3. **双闭环回流**：
   - 专家标完的样本**立刻入库 Golden Set**（持续壮大真值池，打破低关联率真值瓶颈）；
   - 专家纠偏结果每周反向更新 **必备证据矩阵 + 自动分析 Skill + Verifier Prompt**，让机器越筛越准！

---

## 五、结合你们当前内部现状的立刻落地顺序（不空谈，明天就能跑）

1. **本周先把“确定性直出故障”直接分给模块负责人修（0 等待）**：PG 高频工具报错、知识库长尾超时（百秒级）、过重 Skill 瘦身（另一仓检视）、跨引擎路由错配核查——这些属于第 1 级确定性漏斗，**直接派责修，不要等评测平台建完！**
2. **用轨道 A 吃透已有的关联诊断集与专家纠偏反馈集**：先做关联语义质检 + 按新 8 类词表跑“第一断点归因”，本周就能产出干净的 **L0 准确率 + 首批 100 条 Golden Set**。
3. **用轨道 B（先跑第 1 级规则 + 第 2 级忠实度/反事实双强模型 Verifier + 聚类抽代表）**：下周开始，从无真值的近 7 天 runs 中按引擎每引擎只抽 **10–15 条高价值代表单**，做成预填好疑似断点的极简离线 HTML 卡片发给 4 引擎专家，每人每周花 15 分钟点选打标，2 周内就能把真值覆盖率和系统定位精度推上一个大台阶！
