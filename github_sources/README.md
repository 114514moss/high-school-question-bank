# GitHub 题库原始数据

本目录保存从公开 GitHub 仓库下载的原始副本和索引。

## 已下载来源

- `cn-math-taxonomy/`
- `wrong-notebook-question-bank/`
- `gaokao-bench/`：Git 仓库副本；因 Windows 路径长度限制，另外恢复了可直接读取的 `gaokao-bench-data/`
- `study-bundle/`
- `math-question-bank/`
- `livek12bench/`
- `tizhuang-agent-skills/`

## 索引文件

- `INGEST_REPORT.json`：下载状态、commit、许可证首行和文件统计
- `QUESTION_BANK_INDEX.json`：JSON/CSV/Parquet 文件路径、结构和题库候选标记
- `SOURCE_CATALOG.md`：适合人工查看的来源目录

## 许可证说明

本次按“公开仓库都抓，许可证单独标记待核验”执行。每个仓库的 LICENSE 文件已保留，但题目正文的版权/数据授权可能与代码许可证不同。正式公开或商用前，应逐个核对 README、数据卡、题目来源和许可证条件。

## 后续导入

建议先从 `QUESTION_BANK_INDEX.json` 中选择 `question_candidate=true` 的文件，再做字段标准化、去重、来源标记和教师审核，不要直接把所有 JSON 合并进生产题库。
