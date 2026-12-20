# GitHub 题库来源目录

生成时间：2026-12-20T04:55:23.252070+00:00

原始仓库保存在 `github_sources/<repo>`，本目录只做索引，不覆盖原始数据。

| 仓库 | 状态 | 许可证文件 | 可疑题库文件数 | 文件总数 |
|---|---|---|---:|---:|
| cn-math-taxonomy | downloaded | Attribution-NonCommercial 4.0 International | 25 | 150 |
| wrong-notebook-question-bank | downloaded | MIT License | 35 | 42 |
| gaokao-bench | clone_failed |                                  Apache License | 81 | 87 |
| study-bundle | downloaded | Attribution-NonCommercial-ShareAlike 4.0 International | 35 | 64 |
| math-question-bank | downloaded |                     GNU AFFERO GENERAL PUBLIC LICENSE | 1 | 12 |
| livek12bench | downloaded |                                  Apache License | 1 | 1 |
| tizhuang-agent-skills | downloaded | MIT License | 1 | 17 |
| high-school-study-bundle | directory_missing | 待核验 | 0 | 0 |

## 使用说明

- `QUESTION_BANK_INDEX.json` 记录原始文件路径、大小、JSON 顶层结构、样例字段和题库候选标记。
- `question_candidate` 仅代表文件看起来像题库文件，正式导入前仍需按来源和许可证人工复核。
- GAOKAO-Bench 因 Windows 长路径问题保留了 Git 仓库目录，并额外恢复了 `gaokao-bench-data` 的 Data、README 和 LICENSE。
- 题庄仓库主要是 API 适配器，下载结果不等于题目正文。
