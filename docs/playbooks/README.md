# 可复用方法论与工程操作手册（`docs/playbooks/`）

本目录沉淀与具体时间窗口解耦、可跨引擎长期复用的**诊断质量审计、错误定界与客观评测方法论**，全部工具实现位于独立零依赖评测仓 [`zcimon57-svj/taurus-eval`](https://github.com/zcimon57-svj/taurus-eval)。

---

## 手册清单

| 手册 | 核心解决的问题 | 推荐读者 |
|---|---|---|
| **[诊断分析思路与行动手册（统一主链版）](diagnosis-eval-playbook.md)** | **★ 首选实操手册**：确立“统一过程审计主链（Layer 1+2 全量必跑）+ 多源参考四级门禁（Gold/Silver/Bronze）+ Q1–Q4 四象限冲突裁决”，厘清在线置信度与事后忠实度边界 | 全员、评测研发、各引擎专家、内网执行 Agent |
| **[业界对齐的完整评测体系方案](evaluation-scheme.md)** | 对标 AIOpsLab / RAGAS / DeepEval / Promptfoo / Phoenix 与 Pairwise 盲测最佳实践，定义 Taurus 四套评测矩阵（跨系统盲测、内部版本回归、知识库三方 PK、UI 一致性与可读性）与 5 维 Rubric | 评测组、技术负责人、质量把关专家 |
| **[正交二维错误分析与定界方法论](error-analysis-methodology.md)** | 将传统单维错因重构为“发生阶段 × 责任归属”正交二维词表，定义四阶段解耦分析流水线与“第一断点归因”规则 | 评测研发、问题自动分析 Skill 负责人 |
