# X 收藏增量更新协议（低 Token 工作流）

## 仓库文件职责
- `X收藏主题整理-2026-11-30.md`：全量分类书签索引（仅由 `scripts/xflow.py apply` 自动修改）。
- `X收藏编程与技术深度整合-2026-12-01.md`：编程与技术深度整合长文（**严禁全量读取**；正文局部按 `data/outline.json` 行号编辑，文首元信息、导言/8.1 计数及 `8.2` 索引表均由 `xflow.py apply` 自动维护）。
- `scripts/xflow.py`：零依赖 Python 3 CLI（`init` / `outline` / `fetch` / `apply` / `remove` / `verify`）。
- `data/seen_ids.json`：已收录书签状态库及从新到旧的 `bookmark_order`；`data/outline.json`：长文章节行号地图（~7KB）；`data/pending/`：待处理批次目录。

## 合法分类白名单
- 一级分类（7 个）：`编程与技术`、`AI 创作与内容工具`、`职业发展与招聘`、`经济、投资与公共政策`、`教育、成长与自我管理`、`生活、文化与关系`、`外链、图片与主题待核实`。
- `编程与技术` 二级分类（7 个）：`AI 编程与 Agent 工作流`、`代码评审、测试与交付质量`、`软件架构与工程治理`、`编程语言、算法与形式化方法`、`分布式系统、数据库与可观测性`、`AI 工程、模型应用与工具生态`、`开源协作与技术学习`。

## 增量刷新四步流程（节省 85%+ Token）
1. **拉取新增并检测取消收藏**（需沙箱外执行以访问 `opencli`）：
   ```zsh
   python3 scripts/xflow.py fetch --limit 40
   ```
   基于 `bookmark_order` 锚点自动识别窗口内被取消收藏的旧帖（需扫描更早期取消收藏时传 `--limit 200`）。若输出 `NO_NEW_ITEMS`，直接结束任务，**不要读取任何 Markdown 文件**。
2. **仅读取最小上下文**：
   - 仅用 `read_file` 读取 `data/pending/batch.md` 与 `data/outline.json`（超长 X 文章见 `data/pending/article_<id>.md`）。
   - **禁止**读取原始大 JSON 或全量读取两份主 Markdown 文档。
3. **生成分类/移除决策并定点编辑正文**：
   - 写入 `data/pending/decisions.json`（JSON 数组）：新增项格式 `{"id": "...", "category": "...", "subcategory": "...或null", "summary": "一句中文简介（不含[原帖]链接）", "table_summary": "编程与技术条目必填的一行表内摘要"}`（放弃收录设 `"skip": true`）；取消收藏项格式 `{"id": "...", "remove": true}`。
   - 对每条新增的 `编程与技术` 条目，按 `data/outline.json` 的 `start_line`/`end_line` 局部读取目标子章节并用 `edit_file` 融入正文；对每条已取消收藏的 `编程与技术` 条目，按 `batch.md` 提示的 `body_lines` 局部读取并平滑移除对应论述。**不要手工修改**文首统计、`8.1` 计数或 `8.2` 索引表。
4. **应用更新并自动校验**（沙箱内执行）：
   ```zsh
   python3 scripts/xflow.py apply && python3 scripts/xflow.py verify
   ```
   若仅需手工移除指定取消收藏帖：先局部清理正文引用，再运行 `python3 scripts/xflow.py remove <id> && python3 scripts/xflow.py verify`。

## 长期演进约定
- 当 `X收藏编程与技术深度整合-2026-12-01.md` 超过约 250KB 或收录超过 300 篇技术帖时，再按季度/年度分卷归档旧内容并开启新一卷主文，保持索引脚本逻辑稳定。
