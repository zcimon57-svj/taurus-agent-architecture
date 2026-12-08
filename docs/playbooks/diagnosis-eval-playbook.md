# TaurusDB 专家系统：诊断分析思路与近期行动手册（统一主链版 v2）

更新时间：2026-12-02（**重大架构纠偏**：废除“有真值 Track A / 无真值 Track B 硬分流”，升级为「统一过程审计主链 + 多源参考可信度分级 + 四象限冲突裁决」）  
配套代码、案例与 Prompt 仓（私有）：[zcimon57-svj/taurus-eval](https://github.com/zcimon57-svj/taurus-eval)（零第三方依赖 Python 3.9+，内网单仓自包含）

> 本文档去除历史过程噪音，给出一套**统一、防脏真值误判、可直接拿给内部团队与开发机 Agent 照做**的诊断分析方法论与行动清单。

---

## 一、先理清三个核心认知

### 1. 为什么不能按“有无 CIM/工单”硬分流 Track A / Track B？
此前曾考虑把“关联到 CIM/Excel 的单子”归入 Track A 当有真值、其余归入 Track B，但这在真实云运维中存在**致命前提漏洞**：
- **CIM / Excel 往往不是内部真实根因**：大量字段实质是**给客户的对外答复口径**（如将内部组件 Bug/误操作轻描淡写成“偶发网络抖动 / 参数优化 / 实例异常已恢复 / 已重启恢复”），或只写了表面处置动作（“已扩容解决”），甚至包含客户应用侧 Agent 只读 MCP 根本不可见的原因。
- **内部 IM 群讨论虽比 CIM 更接近内部真相，但也非金标准**：IM 里常有早期猜测、中途推翻、多人各说各话与碎片结论。
- **硬分流的 3 个严重后果**：① **False PASS（漏抓过程造假/蒙对）**——进了 Track A 若跳过忠实度核查，Agent 没查工具瞎猜撞上粗糙 CIM 结论会被判过；② **False FAIL（冤杀好诊断）**——Agent 查到真实底层证据却和 CIM 对客口径不一致，反而冤枉对应引擎 Skill；③ **准确率口径失真**——把“与噪声 CIM 一致率”冒充“诊断准确率”汇报。

**→ 唯一正确的金标准（Tier 0 Gold）红线**：**只有「内部引擎专家人工标注/复核结论」与「内部 Issue 中研发/专家直接评论给出的工程结论」才是金标准真值！** 其余所有外部来源（内部 IM、CIM、Excel）一律降级为**带可信度标签的弱参考或仅元数据**，绝不替代过程审计、绝不冒充准确率。

### 2. 「在线诊断置信度」vs「事后忠实度核查」不是一回事（互补且互校）

| 维度 | 内部在线置信度（`diagnosis_confidence` / 分段封顶 `τ_cap(E)`） | 事后忠实度核查（Claim-to-Evidence Faithfulness） |
|---|---|---|
| **发生时机** | 线上回答**之前/之时**（前置门禁） | 离线/异步回答**之后**（事后审计） |
| **核心问题** | **“证据够不够？”**（关键日志/工具查全没、来源权威吗、有没有 401/缺证） | **“有没有照实写？”**（就算工具全返回 200 OK，模型有没有看串数字、张冠李戴节点、编造工具没返回过的报错） |
| **防什么坑** | 防**无米硬炊**（缺证时敢降级说不知道） | 防**有米胡写**（工具查到了真实数据，模型写报告时却篡改/臆造） |
| **联动价值** | **事后忠实度是检验在线置信度是否虚高的唯一标尺**：凡出现 `diagnosis_confidence ≥ 0.80` 但事后忠实度失败的单，立即触发 **`OVERCONFIDENT_DRIFT`（高置信虚高告警）**，反向校准在线置信度公式！ |

### 3. 为什么以前内部分析效果不好？
把**确定性硬错误、过程忠实度审查、外部弱参考比对、主观 1–4 打分、以及研发修 Bug 与领导看指标**混在一个脚本/Prompt 里跑，导致客观硬故障被 LLM 随机性冲淡、口径互相污染。必须按 **Layer 1 → Layer 2 → Layer 3 → 专家 60 秒拍板** 严格分层解耦。

---

## 二、统一评估语言：L0/L1/L2 三层 × 正交二维词表

### 1. 三层解耦模型（严禁把不同层级的错混为一谈）
- **L0（整单结论层 · Issue/Session）**：最终根因对不对、建议有效吗、问题解决了吗（**官方准确率仅锚定 Tier 0 Gold**）。
- **L1（单轮结论层 · Run）**：答的是不是这个问题、有无编造、建议是否安全、30 秒能否看懂（拆为原子二元判断，不用 1–4 模糊分）。
- **L2（过程链路层 · Tool/Stage）**：路由、MCP、知识检索、Skill 体积、多轮上下文、输出截断。
- **核心原则**：`L2 有报错 ≠ L1 结论错`（有局部报错但替代证据仍支撑正确结论，记 **`DEGRADED`** 风险，不记诊断失败）。

### 2. 正交二维词表（结果轴 × 唯一第一断点故障轴）
- **轴 1｜结果判定（Outcome，4 档互斥）**：`PASS`（准确可用）/ `DEGRADED`（带伤可用）/ `FAIL`（不准确或不可用）/ `UNVERIFIED`（无 Gold 真值灰区待专家判）。
- **轴 2｜第一断点故障模式（Primary Failure Mode，MECE 8+1 类，每单只锁 1 个最早触发断点，1 对 1 直指唯一责任人）**：

| 故障模式代码 | 定义 | 唯一责任归属 |
|---|---|---|
| `INFRA_TOOL_ERROR` | MCP / WeKnora / 模型接口硬报错、401/504、知识库长尾超时（百秒级） | MCP / 知识服务运维 |
| `ROUTING_OR_TOOL_MISUSE` | 入口引擎路由错、选错工具、传错实例/时区/Schema 参数 | 入口路由 / Tool Search / MCP 契约 |
| `EVIDENCE_MISS` | 对照《问题类型→必备证据矩阵》，该查的关键工具/日志/知识没查 | Skill 规程 / 知识库覆盖 |
| `HALLUCINATION` | 编造工具未返回过的数据/日志、缺证仍自信硬下结论 | 缺证门禁 / Prompt |
| `REASONING_ERROR` | 证据齐全真实无编造，但因果推反、漏反证、建议危险 | 对应引擎 Skill 专家 / 知识维护 |
| `CONTEXT_CONTAMINATION` | 多轮沿用上轮实例/结论、或被 20k 过重 Skill 示例污染 | 会话轮次隔离 / Skill 瘦身 |
| `LOOP_OR_TIMEOUT` | 重复错参死循环、耗时过长被用户 `cancel/interrupted`、长度截断 | 步数预算 / Skill 瘦身 / 超时熔断 |
| `EXPRESSION_OR_FORMAT` | 根因对，但非人话、结论埋末尾、缺建议/证据块 | Prompt 规范 / UI |
| `USER_INPUT_MISSING`（非系统错） | 用户未给实例/时间/现象且系统已合理反问 | 业务接入 / 用户引导 |

---

## 三、核心新架构：统一过程审计主链 + 多源参考四级可信度 + 四象限冲突裁决

**彻底废除硬分流：不管有没有 CIM/IM/Issue，100% 的 run 都先走同一条 Layer 1 + Layer 2 过程审计主链；所有外部来源先过可信度门禁，再叠加 Layer 3！**

### 1. 多源外部参考四级可信度门禁（严格区分 Gold 与非 Gold）

| 参考分级 | 允许来源 | 可信度定位 | 怎么用（严格边界） |
|---|---|---|---|
| **Tier 0 `GOLD`（唯一金标准）** | **① 内部引擎专家标注/复核**（含 60 秒微打标回收、高质量 `feedback.corrected_response`）<br>**② 内部 Issue 中研发/专家直接评论结论** | **内部真实工程结论** | **唯一允许计算官方“诊断准确率”**与自动回归门禁；即便结论命中 Gold，若 Layer 2 忠实度失败（胡编过程）仍判 `FAIL/HALLUCINATION` |
| **Tier 1 `SILVER_IM`** | **内部 IM 系统（值班/应急群）定位讨论结论** | 比 CIM 更贴近内部真实，但**仍非金标准**（可能有早期猜测/碎片结论） | 进入**四象限冲突裁决**找分歧，仅报一致率，**严禁冒充准确率** |
| **Tier 1 `SILVER_CIM`** | **CIM / Excel 中含具体技术机制的记录**（已通过 `cim-clean` 剔除敷衍结单） | **弱参考，且强制标注 `external_wording_risk=true`（可能为对外客户口径）** | 进入**四象限冲突裁决**找分歧，仅报一致率，**严禁冒充准确率** |
| **Tier 2 `BRONZE`** | **CIM/Excel 对外安抚/敷衍结单**（如“已重启恢复/自行恢复/网络抖动/已协助客户处理”）、空值、客户侧不可观测原因 | **严禁用于判 Agent 对错** | 仅保留业务元数据（`P0–P3 严重度 / is_change_event / root_cause_services / is_reopen / net_handle_min`）用于加权排序 |

### 2. 三层统一流水线（`python3 -m taurus_eval unified-audit`）

1. **Layer 1｜100% 确定性硬信号（纯代码，全量必跑，0 LLM）**：
   - 将 `fetch_run.py` 9 文件合为标准 `trace_bundle.json`，提取工具报错、知识库长尾超时（百秒级）、截断、cancel/reconciling、入口路由检查、多轮串实例、必备证据漏检、下轮用户不满追问 → **直接出研发快修派单，0 专家打扰**。
2. **Layer 2｜无参考过程审计（强模型，全量必跑）**：
   - **Claim-to-Evidence 忠实度核查** × 在线 `diagnosis_confidence` 交叉校准（`conf ≥ 0.80` 却忠实度失败 → 报 `OVERCONFIDENT_DRIFT`）；
   - **对抗式反事实挑刺** + 可选 **双强模型分歧抽样**（`maas-qwen4-max` vs `maas-glm-5.4`）；
   - 产出**实质过程通过标记** `process_audit_pass`（仅看实质证据/执行缺陷，不把纯排版格式误杀为过程失败）。
3. **Layer 3｜多源外部参考叠加 + 「四象限冲突裁决矩阵」**：
   - **有 `GOLD`**：算官方 Gold 准确率 + 逆向第一断点帕累托派单（叠加 Layer 2 忠实度护栏，防“过程胡编但蒙对”）。
   - **有 `SILVER_IM` / `SILVER_CIM`**：把 `Layer 2 过程审计` × `与弱参考一致与否` 交叉为 **4 个象限**：

| 象限 | Layer 1+2（Agent 实质证据链与忠实度） | Agent 结论 vs Silver IM/CIM | 真实业务含义 | 正确处置动作 |
|---|---|---|---|---|
| **Q1 双重通过** | 证据扎实、忠实度过关 | 一致 | 高置信真对（`LIKELY_PASS`） | 仅 5% 随机抽检，不打扰专家 |
| **Q2 蒙对/过程造假** | **证据缺失/工具报错/忠实度失败** | **居然一致** | **高危假阳性**（靠猜蒙中敷衍单，或胡编数据凑结论） | **直接抓错派研发！**（原硬分流 Track A 的最大盲区） |
| **Q3 明确翻车** | 证据缺失/报错/胡编 | 不一致 | 高置信真错，且第一断点已在 Layer 1+2 锁定 | **直接按第一断点派研发**，不浪费专家时间 |
| **Q4 黄金分歧单** | **Agent 证据链扎实、忠实度高** | **但与 IM/CIM 不一致** | 只有两种可能：① **CIM 是对外口径/IM 判偏了**；② **Agent 推理逻辑有深层 Skill 缺陷** | **最高优先级（+45 分）推专家 60 秒微打标！** 专家一拍板既揪深层推理错、又反向标出失真 CIM/IM，并立刻晋升 **Tier 0 GOLD** |

4. **Layer 4｜统一 60 秒离线 HTML 专家微打标（`sme-pack` + `sme-merge`）**：
   - 把 **Q4 黄金分歧单 + Layer 2 高置信虚高/双模型分歧单** 统一汇总，按引擎聚类压缩至每引擎每周 **10–15 条**；
   - HTML 卡片并排展示 Agent 证据链 + 外部参考摘录（**醒目标注 `⚠ CIM/IM 均非金标准，CIM 含对外安抚口径风险，请以底层证据拍板`**），并增加一键勾选 `外部参考有误/对客口径`；
   - 专家回收 JSON 后跑 `sme-merge`，自动算双标 **Cohen's Kappa**、校准强模型 Verifier，并**晋升为真正可信的 Tier 0 GOLD Golden Set**！

---

## 四、数据接入规范（CIM 22 核心字段 + 内部 5 缺口字段，内网免脱敏）

### 1. CIM 事件单清洗拍扁白名单（`python3 -m taurus_eval cim-clean`）
CIM 原始导出含 90+ 嵌套对象字段。**内网本地分析无需做脱敏处理**，但必须经 `cim-clean` 裁剪为 ~22 核心字段防撑爆上下文，并**强制过参考质量门禁（原始 CIM 产出 `GOLD=0`，仅分 `SILVER_CIM` 与 `BRONZE`）**：
- **清洗规则**：① 仅保留终态 `status ∈ {2,3,5,7,8}` 且非删非撤回；② 按 `parent_incident_id / group_id` 母子单去重；③ 从 `instance_id + title + description` 联合提取 `instance_ids`；④ 用 `revised_start_time`（回退 `fault_found_time / start_time`）关联 `portal.runs`；⑤ 优先 `CIM.latest_root_cause/latest_solution`，空值回退 Excel `出现原因/解决方案`；⑥ **自动识别敷衍/对客口径**（已重启恢复/自行恢复/偶发网络抖动/已协助处理等）降级为 `BRONZE`（仅留元数据）。
- **保留的核心字段**：
  - 关联与时间：`incident_id`、`dedup_key`、`instance_ids`、`fault_time`、`status`；
  - 跨云与局点：`current_service`、`root_cause_services`、`external_cause_service`、`location`、`is_edge`；
  - 弱参考与风险标签：`type_path`、`is_change_event`、`title`、`description_excerpt`、`root_cause`、`solution`、`truth_source`、**`reference_tier`（`SILVER_CIM | BRONZE`）**、**`customer_facing_wording_risk`**；
  - 难度、权重与净耗时：`level`（P0–P3）、`is_service_interrupt`、`is_reopen`、`is_alarm`、`is_reasonably_ascend`、`difficulty_hint`（`L1/L2/L3`）、`net_handle_min`（严格剔除 `*_pause_duration`）。

### 2. 多源参考统一挂载格式（`bundle["references"]`）
每条 `trace_bundle.json` 可同时挂多条来源（按可信度自动择优、同时保留全部供专家对照）：
```json
"references": [
  {"source": "internal_issue_comment", "ref_id": "ISSUE-123", "root_cause": "...", "solution": "...", "severity": "P1"},
  {"source": "im_discussion", "ref_id": "IM-456", "root_cause": "...", "severity": "P1"},
  {"source": "cim", "ref_id": "20261201000065", "root_cause": "...", "solution": "...", "severity": "P1"}
]
```

### 3. `runs.data` / `trace_bundle.json` 建议立刻补齐的 5 个字段
1. `loaded_skills[]`（Skill 名 + 另仓版本 + 字符占用）
2. `prompt_token_breakdown`（系统底座 / Skill / 工具 Schema / 历史轮次 / 用户问题各自字数）
3. `turn_entities`（本轮 vs 上轮实例 ID，0 成本抓多轮串实例）
4. `followup_dissatisfaction_signal`（下一轮用户追问是否含否定/不满）
5. `triage_routing`（`priority_score / cluster_id / needs_sme_review / target_engine`）

---

## 五、汇报口径隔离（对外/对领导绝不混账）

| 面向受众 | 必须报的指标 | 严禁犯的错 |
|---|---|---|
| **领导汇报 / 发版门禁** | **① 官方诊断准确率**（仅限 **Tier 0 Gold**：专家标注 + Issue 研发结论）<br>**② 匿名盲测胜率** | **严禁**把 CIM/IM 一致率当成“诊断准确率”汇报！ |
| **研发日常质量大盘** | **① Layer 1 硬健康度**（PG/各引擎 MCP 报错率、WeKnora 超时率、路由错率、截断/取消率）<br>**② Layer 2 过程质量**（忠实度通过率、高置信虚高告警率 `OVERCONFIDENT_DRIFT`）<br>**③ Layer 3 弱参考一致率 + Q1/Q2/Q3/Q4 四象限分布**（重点跟踪 Q2 假阳性与 Q4 黄金分歧复核进度） | 严禁把 Q4 分歧单直接归责给引擎 Skill（必须等专家 60 秒拍板区分“CIM 对客口径”vs“Skill 推理错”） |

---

## 六、配套脚本、案例与 Prompt 索引（全部自包含在本仓 `taurus-eval`）

| 类别 | 路径 | 说明 |
|---|---|---|
| **Stage-0 CIM 清洗与降级** | `taurus_eval/cim_ingest.py`（`cim-clean`） | 90+→22 拍扁、母子单去重、三字段抽实例、Excel 回退、自动识别对客/敷衍口径降为 `BRONZE`（原始 CIM 永不为 `GOLD`） |
| **Stage-1 确定性抽取** | `taurus_eval/trace_bundle.py`（`bundle-enrich`） | 0 LLM 提取全部 L2 客观信号与必备证据漏检 |
| **★ 统一主链审计引擎** | `taurus_eval/dual_track.py`（`unified-audit`） | Layer 1+2 全量必跑 + 四级参考门禁（`GOLD / SILVER_IM / SILVER_CIM / BRONZE`）+ Q1–Q4 冲突裁决 + 统一 SME 队列（旧 `track-a`/`track-b` 保留兼容） |
| **60 秒专家微打标工作台** | `taurus_eval/sme_review_pack.py`（`sme-pack` / `sme-merge`） | 并排展示 IM/CIM/Issue 来源与非 Gold 警示，支持一键勾“外部参考有误/对客口径”，回收算 Kappa 并晋升 **Tier 0 GOLD** |
| **直接可用 Prompt × 7** | `prompts/00_claude_code_design_kickoff_prompt.md`<br>**`prompts/06_internal_session_revise_plan_prompt.md`**<br>`prompts/01~05` | `00` 新会话启动设计；**`06` 直接发给已有内部会话修改方案**；`01~05` 分步执行、裁判与模板 |
| **端到端验证测试** | `tests/test_dual_track_e2e.py`（`make verify`） | 覆盖 `cim-clean` 降级、`unified-audit` 四级参考+四象限及 SME HTML `node --check` |
