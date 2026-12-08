## 变更摘要
- 本次变更解决的问题与涉及的专题 Issue（`Refs #...`）：

## Harness 门禁自检（合并前必勾）
- [ ] 已运行 `python3 scripts/validate_harness.py` 且全部 `PASS`
- [ ] 入口文件（`README.md` / `AGENTS.md` / `.harness/STATE.md`）采用**覆盖更新**，未在顶部无限追加日期日志
- [ ] 重大架构决策已同步登记至 `docs/adr/`，里程碑已在 `.harness/CHANGELOG.md` 记一行
- [ ] 确认**零个人信息、零本机路径、零本地实验现场、零内部原始导出数据、零大体积二进制/PPT 草稿**
- [ ] 状态标签严格区分 `DESIGN_SPEC` / `EXTERNAL_E2E_VERIFIED` / `NOT_RUN` / `PROD_VERIFIED`
