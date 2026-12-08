import { defineConfig } from 'vitepress'

const base = process.env.VITEPRESS_BASE || '/'

export default defineConfig({
  lang: 'zh-CN',
  title: 'X 收藏知识库',
  description: 'AI 时代软件工程、系统架构与基础设施深度整合及全量书签主题索引',
  base,
  cleanUrls: true,
  lastUpdated: true,

  srcExclude: [
    'AGENTS.md',
    'README.md',
    'data/**',
    'scripts/**',
    'node_modules/**'
  ],

  rewrites: {
    'X收藏编程与技术深度整合-2026-12-01.md': 'tech.md',
    'X收藏主题整理-2026-11-30.md': 'bookmarks.md'
  },

  markdown: {
    config(md) {
      md.core.ruler.before('block', 'rewrite-local-file-links', (state) => {
        state.src = state.src
          .replace(/file:\/\/\/[^)\s]*X收藏主题整理[^)\s]*\.md/g, '/bookmarks')
          .replace(
            /file:\/\/\/[^)\s]*X收藏编程与技术深度整合[^)\s]*\.md/g,
            '/tech'
          )
      })
    }
  },

  themeConfig: {
    nav: [
      { text: '首页', link: '/' },
      { text: '编程与技术深度整合', link: '/tech' },
      { text: '全量主题整理索引', link: '/bookmarks' }
    ],

    sidebar: [
      {
        text: '阅读导航',
        items: [
          { text: '首页概览', link: '/' },
          { text: '编程与技术深度整合', link: '/tech' },
          { text: 'X 收藏全量主题整理', link: '/bookmarks' }
        ]
      }
    ],

    outline: {
      level: [2, 3],
      label: '本页目录'
    },

    search: {
      provider: 'local',
      options: {
        translations: {
          button: {
            buttonText: '搜索文档',
            buttonAriaLabel: '搜索文档'
          },
          modal: {
            noResultsText: '未找到相关内容',
            resetButtonTitle: '清除查询条件',
            footer: {
              selectText: '选择',
              navigateText: '切换',
              closeText: '关闭'
            }
          }
        }
      }
    },

    docFooter: {
      prev: '上一篇',
      next: '下一篇'
    },

    lastUpdated: {
      text: '最近更新'
    },

    returnToTopLabel: '回到顶部',
    sidebarMenuLabel: '菜单',
    darkModeSwitchLabel: '主题切换',
    lightModeSwitchTitle: '切换到浅色模式',
    darkModeSwitchTitle: '切换到深色模式'
  }
})
