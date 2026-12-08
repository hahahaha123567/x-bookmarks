# X 收藏知识库

持续增量整理的 X 收藏知识库，包含两份核心文档：

- [编程与技术深度整合长文](./X收藏编程与技术深度整合-2026-12-01.md)（站内路由：`/tech`）
- [X 收藏全量主题整理索引](./X收藏主题整理-2026-11-30.md)（站内路由：`/bookmarks`）

## 本地预览与构建

```zsh
npm install
npm run docs:dev     # 本地预览
npm run docs:build   # 生成静态站点到 .vitepress/dist
```

## GitHub Pages 自动部署

仓库已内置 [.github/workflows/deploy.yml](.github/workflows/deploy.yml)。推送到 `main` 分支后，在 GitHub 仓库的 **Settings → Pages → Source** 中选择 **GitHub Actions**，即可自动构建并发布在线阅读站。
