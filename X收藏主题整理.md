# X 收藏帖子主题整理

- 整理日期：2026-11-30
- 最近增量刷新：2026-12-29（新增 14 条，其中编程与技术 13 条）
- 帖子发布时间范围：2026-04-18 至 2026-12-29
- 已整理：189 条唯一内容（含 3 篇外部文章），每条附一句简介和原帖/原文链接。
- 完整性说明：2026-11-30 初次全量分页读取在 184 条后遇到重复游标，未返回可证明列表已到底的完成回执；2026-12-02 增量读取最近 40 条书签，自第 8 条起与既有索引衔接，确认新增 8 条均已纳入；仍不能确认早期历史列表是否包含全部收藏。
- 归类说明：编程内容按 Agent 工作流、测试交付、架构、语言与形式化、分布式数据系统、AI 工程和开源学习细分；外链或图片缺少正文时单独标明不确定性。

## 编程与技术（131 条）

### AI 编程与 Agent 工作流（26 条）

- 实测 Thariq 的反 AI slop 提示词（输出未写明的审美设计取舍与备选项）：报告更完整、思考 Token +70%、费用 +36%/耗时 +14%，但仅约两成备选出现在前置思考中，更适合作为开放式界面/新功能的可选菜单 [原帖](https://x.com/dotey/status/2137437601707487394)
- 回应团队引入 SDD 争议：不要为 SDD 而搞 SDD，代码才是唯一真相，关键是交代问题/验收标准/验证方式与小步快跑；并引述《Plan mode is dead》阐述规划正融入连续执行循环 [原帖](https://x.com/dotey/status/2135673800440127872)
- （2026-04 原稿、2026-12 校准修订）提出从对话、工作流、自主智能体迈向第四阶段“工程智能体（Engineered Agent）”：流程编排是工程问题而非智能问题，区分决策路径质检与执行路径硬闸，主张将稳定高频的方法类记忆“毕业”为可审计脚本与混合骨架，并用 2026 下半年 Temporal Agent Kit、Code Mode、TraceCompiler、SkillCompiler、Freehand 与 ClawHavoc 等进展逐一对照校准。 [原文](https://github.com/xicilion/thoughts/blob/main/ai/%E6%99%BA%E8%83%BD%E4%BD%93%E6%BC%94%E8%BF%9B%E4%B8%8E%E4%B8%8B%E4%B8%80%E9%98%B6%E6%AE%B5%E6%9E%84%E6%83%B3.md) <!-- id:ext_f6db147422d7 -->
- 结合 OpenAI 沙箱留言板、Anthropic 群体动力学研究与 Raft 产品实践，指出真正的 Multi-Agent 是在干净、共享、低熵的持久化工作区中自生长出的异步协作网络，并以工作区颗粒度拆分降低 Memory 检索熵、平衡 AX 与 UX。 [原帖](https://x.com/jakevin/status/2134614270927380843)
- 长文《Gemini 4 实现了 Agentic 软件工程》复盘用 Carbon（Swarm 模式消耗 18 亿 Token）联合 Opus/Astra“三司会审”重构 Rust 日志库 Logforth 的全过程，涵盖设计先行、清空旧测试上下文、仓库级 `deslopify` 技能及 Gemini 4 的高抽象对话优势。 [原帖](https://x.com/tison1096/status/2128793535063511337)
- 发布 `/ambition` Skill（`sorrycc/skills`），通过将简短提示词放大百倍，驱使 Agent 覆盖全局、选用最强方法（如用 TLA+ 建模检查所有隐式状态机）并给出可证明结果的验收手段。 [原帖](https://x.com/chenchengpro/status/2129104650121134435)
- 推荐 Grok Bot 1.0 深度分享中的 Skill 评测方法，并实测结合明确评分标准与 LLM Judge 评测 `/ambition` 后评分显著提升。 [原帖](https://x.com/chenchengpro/status/2129144180962423030)
- 分享一套审计仓库内 `AGENTS.md`/skills/rules 等非结构化文本的提示词方案：先盘点并把可执行规则转成类型、Lint 与测试，再通过三组盲测消融实验与预设剪枝规则验证哪些文本真正值得占用上下文。 [原帖](https://x.com/poteto/status/2128595523787431957)
- 结合新版 TRAE 合并 Agent 与 IDE 模式的趋势，总结搭建可验证环境、多 Agent 并行、模型分级、复用模板与自动化 Skill 等五个实践做法。 [原帖](https://x.com/dotey/status/2108559188725043473)
- 长文以 Cronexpr 手写 Parser 替换、DataSketches 性能重构与 HawkEye v7 重写为例，探讨何时可不看代码、如何看清愿望与内联替代外部依赖。 [原帖](https://x.com/tison1096/status/2092934388963275199)
- 长文分析 Agentic Coding 三重边界：语料决定默认倾向、软件质量缺量化回归指标，以及隐性知识与架构基座仍需真人提供。 [原帖](https://x.com/tison1096/status/2045492574945976478)
- 分享在日常工作仓库推广规范化 CHANGELOG 方案的效果，并预告《Agentic Software Engineering》文章。 [原帖](https://x.com/tison1096/status/2127992637915574423)
- 回顾 `datasketches-rust` 删掉两千多行代码的 PR 带有“许愿式编程”成分，提醒规则写太死易让 Agent 死板执行。 [原帖](https://x.com/tison1096/status/2127710328196915454)
- 分享为不同主力模型调整项目上下文、精简规则并补足约束的经验。 [原帖](https://x.com/tison1096/status/2126873316443275742)
- 分享用原则性编码约定指导模型、限制过度设计的实践。 [原帖](https://x.com/geniusvczh/status/2126557122662162527)
- 建议把项目最佳实践作为可迭代约束，随模型能力变化持续调整。 [原帖](https://x.com/geniusvczh/status/2123615467852214736)
- 建议让 Agent 按意图分组解释 PR 或组织提交，帮助人理解代码变更。 [原帖](https://x.com/tison1096/status/2123355973008146683)
- 建议给 Codex 提供正反例和项目经验，以改善提示效果并避免过度工程化。 [原帖](https://x.com/geniusvczh/status/2118564430070063159)
- 分享通过让模型先完成示例任务再复现其输入输出，迭代还原 Skill 工作流的方法。 [原帖](https://x.com/dotey/status/2118146071020888193)
- 分享在仓库中准备上下文，并让 Agent 在多操作系统上执行长时间测试的做法。 [原帖](https://x.com/geniusvczh/status/2117909681876443629)
- 分享先让 AI 阅读代码、提出方案，再通过低成本 PR 快速验证设计的工作方式。 [原帖](https://x.com/tison1096/status/2117200038657151057)
- 总结以可执行 CLI、功能地图和验证流程构建 Agent 友好型产品工作流的方法。 [原帖](https://x.com/chenchengpro/status/2113243170788278767)
- 在 Prompt/Context Engineering 讨论中，将其概括为定义问题并设计解决问题的框架。 [原帖](https://x.com/tison1096/status/2112751494021939485)
- 建议按目的、需求、约束和验收标准组织 Prompt，并先让 AI 审查方案可行性。 [原帖](https://x.com/geniusvczh/status/2110918274053722600)
- 分享用 Claude Code 并行运行三个工作循环、定期清理结果的简化工作流。 [原帖](https://x.com/yetone/status/2109855710444237018)
- 总结使用 Opus 5.5 和 Claude Code 的任务拆解、长任务控制、验收及安全设置建议。 [原帖](https://x.com/vikingmute/status/2106642299883049014)

### 代码评审、测试与交付质量（16 条）

- 分享将原本用于自动化测试的轻量浏览器 ego-lite 切换为日常主力浏览器的使用体验。 [原帖](https://x.com/TanZeng1021/status/2133612292839497865)
- 讨论设计文档与测试在大规模重构中的分工，文档解释设计理由，测试提供可重复的行为验证。 [原帖](https://x.com/geniusvczh/status/2130903217580167171)
- 介绍用变异测试评估并精简测试套件的 `/prune-tests`，作者称在自己的项目中删减了约四成测试用例。 [原帖](https://x.com/chenchengpro/status/2130241141488693370)
- 强调工程判断仍需由人负责，AI 生成的测试要做代码审查，文档应解释设计理由。 [原帖](https://x.com/geniusvczh/status/2126936609975382501)
- 认为 AI 让测试用例重构成本下降，适合趁此机会补齐自动化测试。 [原帖](https://x.com/geniusvczh/status/2126876165080322103)
- 总结把重复纠正写成 lint 规则、清理坏示例并约束代码库质量的 AI 工程实践。 [原帖](https://x.com/dotey/status/2121835140850602200)
- 介绍发布前多轮回顾并收敛 PR 的方法，同时提醒反复自动审查可能陷入局部优化。 [原帖](https://x.com/tison1096/status/2117191363041321438)
- 推荐配置错误检测论文，并讨论 AI 生成代码增加后 SRE 对低成本健壮性验证的需求。 [原帖](https://x.com/Manjusaka_Lee/status/2113901064064000100)
- 介绍 Claude 与 Theorem Labs 用形式化验证检查大规模真实软件安全属性的合作。 [原帖](https://x.com/AnthropicAI/status/2113390212911083894)
- 用多层检查比喻解释 Claude 团队如何用自动化和人工判断共同审查 AI 生成代码。 [原帖](https://x.com/dotey/status/2111384189656252712)
- 强调 PR 要小且聚焦，便于同事理解、验证并对变更负责。 [原帖](https://x.com/GenAI_is_real/status/2110223030912004267)
- 介绍 OpenClaw 的 test-audit Skill 如何先判断测试价值再决定是否让 Agent 写测试。 [原帖](https://x.com/vikingmute/status/2103471213733630148)
- 介绍用变更影响范围选择测试、分级运行测试来缩短高频 CI 并降低资源消耗。 [原帖](https://x.com/yaogangqiang/status/2100137303603609802)
- 建议测试业务行为而非实现，先写 BDD 验收场景并优先使用真实依赖与 E2E。 [原帖](https://x.com/yaogangqiang/status/2099757363519709283)
- 总结 Vibe Coding 下仍需分层架构、自动测试、CI、发布验证和可复用 Skill。 [原帖](https://x.com/dotey/status/2094103823362974202)
- 介绍一套高标准代码审查 Skill，重点删除复杂分支、控制文件规模并警惕非原子更新。 [原帖](https://x.com/vikingmute/status/2092059170812108811)

### 软件架构与工程治理（15 条）

- 王巍（onevcat）连载《中大型 AI 项目工程治理》（上/下），系统梳理 CDD 代码腐烂、决策锚与切片、对抗式 review 轮次上限、测试减法、模块硬边界及星型多 Agent 工作小组实践 [原帖](https://x.com/onevcat/status/2137495571057545603)
- 强调审查 AI 产出时要盯紧命名与模块化，一旦出现异常依赖或抽象符号引用须及时介入，否则代码腐化极快 [原帖](https://x.com/tison1096/status/2137022808169611626)
- 提出从真实入口分析全程序可达性来识别冗余代码与资源，逐步删除并用测试和输出基线检查行为。 [原帖](https://x.com/chenchengpro/status/2129906800980041948)
- 反思过去一年高强度使用 Agent 写代码的体验，指出代码产出变快但项目并未更易维护，并分享中大型项目中与 AI 协作的工程治理与开发流程长文（上半部分）。 [原帖](https://x.com/onevcat/status/2129027192650858950)
- 详述 BaoCut 字幕翻译的六步工程管线，涵盖词级时间戳对齐、diff 降本断句、上下文分页翻译与 Rust 渲染。 [原帖](https://x.com/dotey/status/2128196006265164000)
- 探讨 AI 时代软件工程范式转移：从对抗人力复杂度转向对抗 AI 处理不了的复杂度，业务与技术边界逐渐消融。 [原帖](https://x.com/ixiaowenz/status/2127334282490523723)
- 指出软件开发者若不理解业务，就难以真正理解所解决的问题。 [原帖](https://x.com/CatChen/status/2127080332424098062)
- 指出 AI 编码提速会增加系统熵，需同步进行架构治理、重构和全局评估。 [原帖](https://x.com/Barret_China/status/2123604275708514774)
- 介绍云端开发环境在跨设备续接、统一配置和新成员上手方面的优点。 [原帖](https://x.com/TanZeng1021/status/2120135145412018250)
- 讨论 Agent 能否根据长期维护成本自行决定何时提取重复代码。 [原帖](https://x.com/istdrc/status/2117140914875621465)
- 分享在 Swift 客户端中调用其他语言工具解决 Markdown 格式化问题的跨语言实践。 [原帖](https://x.com/HiTw93/status/2113276119860613209)
- 介绍在 Mac 上开发 Windows 原生应用时选择 C#、WinUI 3 和 .NET 的考虑。 [原帖](https://x.com/HiTw93/status/2112915889523941780)
- 梳理 Web 壳、跨端框架与原生技术等桌面和移动客户端开发路线。 [原帖](https://x.com/HiTw93/status/2112526198807183766)
- 用 BaoCut 说明 AI 双语字幕对齐中的语音识别、说话人、翻译切分和时间轴难点。 [原帖](https://x.com/dotey/status/2110506741888590241)
- 介绍用分拆 PR 清理 Rust Disk Cache 中的 AI 生成冗余代码，同时保留核心设计价值。 [原帖](https://x.com/tison1096/status/2102430640528601156)

### 编程语言、算法与形式化方法（9 条）

- 由 apache/asyncband PR #582 引发对 Rust async 状态机膨胀与 impl Future 文档割裂的反思，强调全仓库一致规则优于局部特化 [原帖](https://x.com/tison1096/status/2137499942445056478)
- 发布开源静态数据表示法 Delin：显式定界、缩进无关、点路径折叠、Zig 风格原始多行文本与确定性双向往返，克制只做纯静态数据并兼容 JSON [原帖](https://x.com/tison1096/status/2137709425729438149)
- 指出在 AI 编程场景下语言抽象层次越低越浪费 Token 且更易迅速腐化为屎山——既然 AI 可在高抽象层思考，强行让其写 C 或汇编的边际 Token 成本极不划算。 [原帖](https://x.com/geniusvczh/status/2134111697422160351)
- 分析 Rust HyperLogLog 实现中的锁字段、抽象成本和技术债取舍。 [原帖](https://x.com/tison1096/status/2117824473495986453)
- 回顾从 Java 转 Rust 时因 Future 和 Iterator 心智模型不同而遇到的适应问题。 [原帖](https://x.com/tison1096/status/2108216930595397639)
- 介绍新加坡约会应用如何用 Gale-Shapley 稳定匹配算法进行配对。 [原帖](https://x.com/tuakdotsol/status/2105105417760391258)
- 讨论 Paxos 等共识算法在真实 IO 故障和复杂业务逻辑中落地时遇到的验证边界。 [原帖](https://x.com/tison1096/status/2102936312995258675)
- 以 Paxos、Raft、TLA+ 和 Jepsen 为例讨论形式化验证依赖的现实假设。 [原帖](https://x.com/tison1096/status/2102798692298395727)
- 讨论 Rust 异步原语的功能边界、同步异步适配和公开 API 复杂度取舍。 [原帖](https://x.com/tison1096/status/2092854321193132451)

### 分布式系统、数据库与可观测性（29 条）

- 分享 Linux 内存低水位排查分级指南（PageCache/buffer、高阶内存碎片与 slab/pgscand、内核堆栈耗时），附 5 年未重启机器、Aegis 与 rsyslogd 泄露 1.9G 实战案例 [原帖](https://x.com/plantegg/status/2137471459345977438)
- 深度拆解 DeepSeek 3FS vnext 架构（USRBIO、FoundationDB 元数据、CRAQ+整数规划放置、Rust chunk_engine、KVCache 直连与纠删码），并论证其不适合作为常规 Agent Sandbox 工作区文件系统 [原帖](https://x.com/gaocegege/status/2135387601037373518)
- 呼应 3FS 文章总结 AI Infra 存储五点判断：存储是 low hanging fruit 与生存底线，FUSE+bypass 复兴，AI Infra 团队需具备结合 NVMe 的 Kernel Module 定制能力 [原帖](https://x.com/Manjusaka_Lee/status/2135468993851068716)
- 指出具备一定规模的应用需要框架层面自带开箱即用的性能分析与可观测性能力（如早期 Java Spring Actuator 与各组件的集成），而当下许多现代技术栈仍缺乏同类内置支撑。 [原帖](https://x.com/strrlthedev/status/2134076244438425974)
- 对比复盘阿里云 2023-11-12 白名单刷新超时无校验下发故障与华为云 2026-07-26 管控缺陷致百万级实例跨区锁定关停事故，强调云管控高危操作必须具备熔断与人工二次确认。 [原帖](https://x.com/plantegg/status/2087720345084031195)
- 梳理云厂商管控面三类典型事故（白名单脚本超时无灰度、元数据库磁盘写满、DAS 监控缺失误锁实例）及华为云无灰度全量升级停机事件，建议谨慎选用重管控云服务。 [原帖](https://x.com/plantegg/status/2081533929799176576)
- 点出华为云国际站 CSB 故障一句话根因：分布式锁超时释放后回滚未校验锁持有状态，误读他任务共享内存导致大量子客户 ECS/RDS/ELB/Kafka 被批量误冻结关机。 [原帖](https://x.com/plantegg/status/2082751931148063140)
- 指出云厂商重内核轻管控的组织失衡是重大故障频发根源，并引用冯若航对阿里云 RDS 后台监控查 `innodb_trx` 触发全局锁致实例五天两次主备切换的深度源码剖析。 [原帖](https://x.com/plantegg/status/2083434128461140462)
- 复盘云盘 PGMaster 从 x86 换自研倚天 ARM 机型后，因集群关闭 cgroup 触发跨 Die/NUMA 访问致 QPS 上限腰斩并在 ChunkServer 升级时引发心跳超时与 EBS IOHang，并附两篇 CPU/NUMA 原理深文。 [原帖](https://x.com/plantegg/status/2084487742067761327)
- 实测对比 AWS Aurora MySQL 与标准 RDS MySQL 性能（仅约 AWS RDS 的 50%、阿里云 RDS 的 35%）并吐槽其控制台监控指标难用，给出慎用厂商自研数据库的选型建议。 [原帖](https://x.com/plantegg/status/2084640574863556954)
- X 长文《The new set of problems for engineers to solve》：指出大规模持久多 Agent 系统正催生基础设施、身份授权、安全隔离与防篡改监控/急停开关四大全新系统工程难题。 [原帖](https://x.com/katelyn_lesse/status/2114542280535318557)
- 拆解 MySQL 事务提交与落盘全链路（3 次全局锁、2 次写 PageCache 约 2us、2 次 NVMe fsync 约 25us），统计高并发下各环节耗时占比变化以辅助性能定位与知识沉淀。 [原帖](https://x.com/plantegg/status/2131253669916299524)
- 复盘压测中云盘刷盘瓶颈引发 MySQL binlog 卡顿与 RT 双波峰的排查过程，总结分位数指纹、Heatmap 低谷定性、变量隔离拆回单峰及占空比红线治理的四步诊断 SOP。 [原帖](https://x.com/plantegg/status/2128826014021349600)
- 借 Gemini 4 Neon 探讨事务型数据库在单线程下基于主键的读、insert、update 合理响应时间量级，吐槽单条主键 update 耗时 3-5ms 的异常表现。 [原帖](https://x.com/plantegg/status/2128645888159674719)
- 实测 AWS RDS MySQL 三节点 Multi-AZ DB Cluster，批评其强制 1+1+1 跨 AZ 部署而不提供 2+1 选项，且滚动升级必触发跨 AZ Failover，迫使低延迟业务永久承担跨 AZ 网络延迟税。 [原帖](https://x.com/plantegg/status/2128466278004429252)
- 以 AWS RDS MySQL 写入延迟出现 0.5ms 与 7ms 双波峰的真实案例，探讨排查云数据库写路径瓶颈的工程基本功。 [原帖](https://x.com/plantegg/status/2128060856282091947)
- 对比 DeepSeek Harness 与企业级 Node.js 框架的依赖注入和插件生命周期设计。 [原帖](https://x.com/Barret_China/status/2119787495638618577)
- 声称部分 iOS 应用会借助后台扩展和特定签名重新激活进程并访问设备资源。 [原帖](https://x.com/arnoldchow117/status/2118580168533098726)
- 介绍 ScopeDB 用统一数据基础设施覆盖 SaaS 产品漏斗事件分析的思路。 [原帖](https://x.com/tison1096/status/2118343547489497432)
- 总结 DeepSeek Harness 的 Agent 优先开发、Git Worktree、插件演进和可逆副作用设计。 [原帖](https://x.com/jakevin/status/2118227700641132896)
- 讨论 DuckDB 等单机分析工具的规模边界，以及用一致系统覆盖不同数据规模的价值。 [原帖](https://x.com/tison1096/status/2117464689966002450)
- 认为 Agent 同时读取源代码与线上日志后，能直接定位并修复业务问题。 [原帖](https://x.com/tison1096/status/2115768043024621972)
- 比较列存 ScopeDB 与 PostgreSQL 在大规模日志分析、临时下钻和存储成本上的差异。 [原帖](https://x.com/tison1096/status/2115588636922298380)
- 介绍 ScopeDB 如何承载 Agent Trace 与产品事件，并用动态 JSON 列和 ScopeQL 查询降低数据管道维护成本。 [原帖](https://x.com/tison1096/status/2115470840611721424)
- 用面试笑话说明浏览器图标缓存曾被用于追踪用户，涉及隐私指纹识别。 [原帖](https://x.com/__soragoto__/status/2114617921595183217)
- 借闰秒取消说明物理时钟漂移及其对分布式系统事件顺序判断的影响。 [原帖](https://x.com/lichuang/status/2114639043283808428)
- 分享用 AI 辅助阅读 SQLite B-tree 源码并尝试实现独立 KV 库的计划。 [原帖](https://x.com/lichuang/status/2110927099456524417)
- 讨论业务系统的数据管理和表结构拆分，以及配置元数据何时应进入数据库。 [原帖](https://x.com/tison1096/status/2102427750829334987)
- 通过 Kafka 消息时间轨迹拆分 Broker、复制、网络和消费者延迟以定位慢点。 [原帖](https://x.com/plantegg/status/2100046488454009315)

### AI 工程、模型应用与工具生态（13 条）

- 参与 xuanwo 小模型训练挑战并发布 ettin-opendal-zebro v0.1.0（32M/17M），零 PyTorch、无外部 API，单核非 VNNI x86 跑一条 PR 仅 226ms/103ms [原帖](https://x.com/monoumaru/status/2136469081805214174)
- 长文《Super Input：下一代 AI 超级应用的机会》：指出模型 Output 能力日趋同质化，下一代 AI 应用的核心壁垒在于“Super Input, Minimal Output”，其两大基石是第三人称视角的持续实时智能注意力与第一人称视角的心智理论（Theory of Mind）。 [原帖](https://x.com/yusen/status/2134858025735500233)
- 预告系列博客首篇，探讨为何公开 Benchmark 常与真实体感脱节，以及为何 Vibe Check 能捕捉到多数榜单忽略的模型隐性维度。 [原帖](https://x.com/xdotli/status/2128639659278479540)
- 整理 Anthropic Agent Infra 六大模块技术阅读路线，辨析 Always-on Runtime、Context 压缩/清理/记忆、Orchestrator-Workers 与 A2A 及轨迹级评测安全。 [原帖](https://x.com/SuSu698822/status/2127792615206846971)
- 推荐图解文章《A Visual Guide to Agent Harnesses》，对比 Pi、OpenCode、Hermes 与 OpenClaw 架构并赞赏 Pi 大道至简。 [原帖](https://x.com/vikingmute/status/2127652680516645087)
- 以 ACP 和 MCP 为例讨论生态影响力如何推动技术协议普及与迭代。 [原帖](https://x.com/jakevin/status/2126597270426779885)
- 介绍 Claude 通过“梦境”整理记忆、纠正错误并改善后续检索的工程思路。 [原帖](https://x.com/AnthropicAI/status/2118814753154064501)
- DeepSeek Harness 官方账号分享项目链接，推文正文未说明具体内容。 [原帖](https://x.com/DeepSeekHarness/status/2116857257245987236)
- 讨论面向个人 Agent 的创业机会，认为更自然的表达风格可能成为差异化方向。 [原帖](https://x.com/lifesinger/status/2115456061071384710)
- 建议把轻量决策模型接入 CI 或 Git 提交检查，以识别 AI 生成变更中的潜在问题。 [原帖](https://x.com/Manjusaka_Lee/status/2113921251345609079)
- 提出用置信度模型过滤 SRE 日常告警噪声，重点判断问题是否值得跟进。 [原帖](https://x.com/Manjusaka_Lee/status/2113917432511529264)
- 讨论用 Codex Computer Use 操作 iPhone 镜像并读取手机应用信息的可能性。 [原帖](https://x.com/vista8/status/2103044150161744162)
- 梳理 AI 应用工程的模型、数据、Agent、评估和迭代能力，并强调动态判断的重要性。 [原帖](https://x.com/chenchengpro/status/2091767775375311354)

### 开源协作与技术学习（23 条）

- 强调零项目上下文的 Agent 扫 bug 与重构 PR 只会消耗维护者注意力，鼓励从自己真实项目的使用痛点出发做开源贡献 [原帖](https://x.com/xuanwo/status/2137144264836690355)
- 借 Brooks《没有银弹》的本质复杂性与偶然复杂性解析 AI 现状：AI 极大消除了偶然复杂性，剩下的本质复杂性即「品味」，反驳“大睡理论” [原帖](https://x.com/siqileo/status/2137116424388960504)
- 推荐《Fundamentals of Software Architecture: A Modern Engineering Approach》，认为 AI 时代开发者正从编码者转向项目架构者 [原帖](https://x.com/huangzworks/status/2136021527934238904)
- 从 Zig 与 Godot 的 AI Ban、开源与职场学徒制及缄默知识出发，借用 Jon Gjengset 三问将 AI 时代程序员的核心价值凝练为判断力：定义真问题与 ROI（Build the Right Thing）、把握 source of truth 边界（Build the Thing Right）及在真实世界验证成效（Run It Right）。 [原文](https://jt26wzz.com/posts/0017-the-value-of-programmers-in-the-ai-era/) <!-- id:ext_763454ae8c77 -->
- 发布开源在线书《性能与代价（Speed is not free）》，用十二章正文与八篇附录完整记录抢座系统从 300 座位演进至 3 亿用户/7.8 万 QPS 的每一步优化与代价，并呈现人机协作性能工程全过程。 [原帖](https://x.com/marchliu/status/2131797120600735895)
- 分享自制的 21 期《LLM in One Minute》核心概念短视频合集，涵盖从 Tokenizer 到 RLVR 的大模型基础知识。 [原帖](https://x.com/dongxi_nlp/status/2128760927260758094)
- 基于一次真实生产事故设计 AI 辅助性能优化课程，演示如何将 300 用户/300 SKU 即崩溃的系统逐步演进为五分钟服务两千万、一小时服务三亿用户的高速系统。 [原帖](https://x.com/marchliu/status/2128370920838627429)
- 长文剖析 AI 产能升级下开源门槛降低、下游 fork 魔改回潮与开发者注意力稀缺，论证软件工程本质是组织上下文及为何仍需高质量开源构件块。 [原帖](https://x.com/tison1096/status/2108774196210020818)
- 回顾从无障碍 AI 黑客松与书生浦语、飞桨文档贡献起步，成长为开源社区运营与 DevRel 并发起 OMDSH、OpenAIGames 独立社区的经历。 [原帖](https://x.com/leonliuzx/status/2114220105014063592)
- 推荐 Gergely Orosz 访谈 Addy Osmani（Chrome DevTools 与 Core Web Vitals 缔造者），涵盖认知债、Agent 协作、Loop Engineering 及“别只做工程师”的跨界建议。 [原帖](https://x.com/chenchengpro/status/2090354386497311209)
- 反驳 AI 时代丧失技术挑战欲的看法，借《异形工厂 2》类比工程师重心正升级为打造满速无废料解决一类问题的 Pipeline / Loop。 [原帖](https://x.com/xuanwo/status/2127776439852507460)
- 讨论 AI 时代开源贡献者的价值，强调主动理解问题、补充边界条件并对实现负责。 [原帖](https://x.com/tison1096/status/2127204254574346357)
- 回顾 AI 如何改变个人参与 Apache 开源项目的体验与贡献动机。 [原帖](https://x.com/molamaker11/status/2126365417275040139)
- 建议开发者把 OpenDAL 当作参考实现，遇到问题时先研究成熟开源项目的做法。 [原帖](https://x.com/xuanwo/status/2126183597073973617)
- 推荐 AI Engineer 大会的讲座资料，包含视频、文字稿、摘要和演示文稿。 [原帖](https://x.com/vikingmute/status/2119318698653782067)
- 推荐斯坦福 AI Agent 课程，供希望学习 Agent 工程的人参考。 [原帖](https://x.com/xDinoDeer/status/2115090047766819252)
- 推荐 AI Coding Dictionary，用短解释和关系图梳理快速增长的编程术语。 [原帖](https://x.com/vikingmute/status/2113965773534400682)
- 对比 AI 时代前后的计算机课程热门清单，列出模型训练与 Agent 方向课程。 [原帖](https://x.com/zm_bad/status/2114018533705482335)
- 提出代码变便宜后开源协作是否仍必要，以及如何持续维护开源项目的问题。 [原帖](https://x.com/tison1096/status/2112211053157503029)
- 分享 Asyncband 原语实现完成后，通过首篇博客介绍项目并沉淀知识的经验。 [原帖](https://x.com/tison1096/status/2110685997654524295)
- 重发作者关于开源社群参与、项目维护和持续贡献动机的经验总结。 [原帖](https://x.com/tison1096/status/2103151067437670854)
- 推荐用 tldraw 绘制图示，帮助向社区解释复杂内容。 [原帖](https://x.com/xuanwo/status/2098413657407525360)
- 分享 Andrew Ng 绘制的 AI Engineering 重要技能地图。 [原帖](https://x.com/AndrewYNg/status/2088302050706686198)

## AI 创作与内容工具（3 条）

- 长文《从此以后，你也可以是AI摄影师》分享开源 AI 人像摄影 Skill 及背后的核心 Prompt 框架，讲解如何扩展自定义摄影风格。 [原帖](https://x.com/MANISH1027512/status/2095347397509652954)
- 介绍 Opus 5.5 执行视频剪辑任务的能力，并分享把初剪交给专业软件继续处理的经验。 [原帖](https://x.com/dotey/status/2115282464935473225)
- 分享一组婚纱人像的图像生成提示词，重点控制低机位透视、背景和构图。 [原帖](https://x.com/nanyuan0412/status/2070324146610069802)

## 职业发展与招聘（20 条）

- 结合历次工业革命大周期与传统媒体、PC 论坛、防抖拍摄等亲历小周期，回应 AI 导致专业技能贬值的焦虑：主张以兴趣驱动自我教育，从“创造者”而非“工人”视角结合高效新工具开拓新领域。 [原帖](https://x.com/guanyuhan426/status/2134723401067692333)
- 借跨行业职场辅导谈如何应对积累难以对应招聘岗位的焦虑，建议持续提升能力、展示成果并接受机会的不确定性。 [原帖](https://x.com/ixiaowenz/status/2130857322880827495)
- 晒出学生私信反馈：按其建议找实习、组队发布开源项目后，获得老师赞助、大厂内推、直博直硕橄榄枝与 AI 金融实习机会。 [原帖](https://x.com/lidangzzz/status/2120531690900931032)
- 在 AI 时代向工程师力荐产品经典著作《启示录：打造用户喜爱的产品》（Marty Cagan 著），称每次重读都功力大增。 [原帖](https://x.com/HiTw93/status/2111697267614961830)
- 晒出 28 岁人大法学本科、做过互联网法务与教培的私信者欲赴港三读 AI PhD 转行的咨询并猛烈吐槽，评论建议依托法务原业务切入 AI。 [原帖](https://x.com/lidangzzz/status/2101343538717806643)
- 晒出聊天截图（量化背景从业者加入 DeepSeek 做 Harness），呼应前文调侃聪明人“找一个赚钱的方向去喜欢”的职业选择规律。 [原帖](https://x.com/tison1096/status/2070365105624375323)
- 建议有本职工作的程序员选择副业时，优先贴近真实终端用户需求的方向。 [原帖](https://x.com/ixiaowenz/status/2128110088791724249)
- 从资质、场地、师资、设备和招生渠道分析开办少儿编程培训班的成本与难点。 [原帖](https://x.com/binghe/status/2118654348813381830)
- 概括 OpenAI 应用 AI 工程团队负责人的简历建议，包括精简内容、突出成果和方便扫读。 [原帖](https://x.com/dotey/status/2117639131929129316)
- 分享招聘负责人寻找团队成员、补足团队能力短板的经历与参考文章。 [原帖](https://x.com/JohnChever/status/2117316296035676509)
- 给计算机专业学生建议，涵盖方向选择、城市、AI 工具使用和职业成长。 [原帖](https://x.com/HiTw93/status/2117521154747625813)
- 分享一位普通博士在 2026 年的求职经历。 [原帖](https://x.com/SuJinyan6/status/2116730566678868190)
- 建议优先选择能带来主动成长的工作，并在职业早期重视成长而非短期薪酬。 [原帖](https://x.com/ixiaowenz/status/2116861861262250471)
- 整理匿名候选人描述的 OpenAI 软件工程师面试流程，并注明该经历不代表公司统一安排。 [原帖](https://x.com/dotey/status/2115556902876991894)
- 主张工程师面试应考察快速学习、推理和判断力，而非只考 LeetCode。 [原帖](https://x.com/istdrc/status/2115422333649453118)
- 介绍 Anthropic 一位工程经理不再用传统编程题面试，并更重视学习能力和实际表现。 [原帖](https://x.com/dotey/status/2115218749888634988)
- 建议 AI 工程师靠近模型训练、量化、推理或 AI 基础设施等更具技术深度的方向。 [原帖](https://x.com/dongxi_nlp/status/2113541703231566184)
- 回顾 AI 爆发前对软件工程专业和初级程序员成长路径的讨论。 [原帖](https://x.com/tison1096/status/2111800237673386363)
- 用 Agent 的 goal 命令追问候选人是否理解 Harness 中验收、持久化、预算和上下文管理难点。 [原帖](https://x.com/LinearUncle/status/2103689404133089484)
- 提出让候选人用自己的 Agent 总结一年工作，再结合岗位描述分析优缺点。 [原帖](https://x.com/plantegg/status/2100950827800088829)

## 经济、投资与公共政策（28 条）

- 观察 A 股、美股、比特币等风险资产与流动性高度相关，指出美联储鹰鸽指数与中国信贷脉冲约领先 3 个月 [原帖](https://x.com/MacroMargin/status/2135709772536226277)
- 解读 Google DeepMind 论文《Organizing Intelligence》的组织经济学模型，用“单兵胜任力 θ”与“多体协同力 y*”两条正交曲线推导 AI 冲击的四个阶段（稀缺租金压缩、水平与规模分离致协调者工资反超专家、跨过科斯天花板后的市场集中与重组效应陷阱、利基市场李嘉图比较优势），并指出层级架构、异质模型、算力瓶颈、垄断壁垒、法律责任与总需求六道现实摩擦。 [原文](https://mizore.blog/posts/organizing-intelligence/) <!-- id:ext_1067271282e4 -->
- 以 5A 游戏开发成本被 AI 压低十倍但营销成本仍维持高位的案例，指出注意力稀缺决定了入局门槛不变，AI 短期与长期都可能先造成大规模从业者失业与有效需求萎缩。 [原帖](https://x.com/Alinsees/status/2133413124065710247)
- 2.2 万字 X 长文《许家印和他的朋友们》：梳理许家印从农村寒门到首富再到 2026 年 8 月一审获无期徒刑的三十年轨迹，剖析恒大高杠杆扩张、政商朋友圈演替、多元化失血、财务造假与土地财政制度背景。 [原帖](https://x.com/t66ylab/status/2131608451906519331)
- 结合历史上南洋华人未能建立政治控制的案例，从“缺乏基于公约的跨宗族自治能力”与“传统财政动员效率低、缺乏公司与金融等制度创新”两方面论述制度创新的决定性意义。 [原帖](https://x.com/mtrainier2020/status/2128395285013594494)
- 长文系统对比 Wind（万得）、同花顺 iFinD 与东方财富 Choice 三大专业金融数据终端及 API，剖析机构与散户间的信息工具差距。 [原帖](https://x.com/LMDFinance/status/2109161394784600095)
- 长文《其实你的 AI 生产力不重要，至少近期不重要》指出高薪岗位本质是社会资源与权力分配网络节点，短期内资源分发权与生产关系比个人 AI 生产力增量更具决定性。 [原帖](https://x.com/myanTokenGeek/status/2102985587020206291)
- 长文《试论习近平——他的使命、初心，及其结局》从体制组织结构与历史脉络切入，探讨中国当代最高权力集中与政党治理逻辑。 [原帖](https://x.com/wenjie8964/status/2097237989906911302)
- 长文《中共的内殖民统治：从剪刀差、土地财政到边疆治理，一部国家汲取史》借比较政治社会学的“内部殖民主义”理论框架剖析财政与边疆汲取机制。 [原帖](https://x.com/KA594594/status/2094977365759742422)
- 讲述朋友被秘密拘押并被要求诱其回深圳的个人经历。 [原帖](https://x.com/hengzichao/status/2126133667592601737)
- 讨论房地产税、社保现金流和收入再分配改革所面临的制度阻力。 [原帖](https://x.com/jasonbugui/status/2120284949395976335)
- 转发一篇讨论提高农村养老金争议的问答。 [原帖](https://x.com/jasonbugui/status/2119594438301483504)
- 分享投资外链，评论围绕标普等权指数与债券基金提问（据评论线索）。 [原帖](https://x.com/SVScholar/status/2105834583132705009)
- 讨论养老金缴费基数与低收入、灵活就业群体的保障争议。 [原帖](https://x.com/giantcutie666/status/2114866160462127343)
- 转述关于养老金替代率、再分配差距和财政负担的政策讨论。 [原帖](https://x.com/jasonbugui/status/2113901071726940180)
- 从台湾和伊朗经验讨论体制内福利削减与社会稳定成本的不同政治逻辑。 [原帖](https://x.com/lidangzzz/status/2112702097494012199)
- 解释中国城镇职工养老保险统筹账户现收现付、个人账户长期空账运行的情况。 [原帖](https://x.com/Fenng/status/2112130880185782777)
- 用养老金公式比较普通企业职工与体制内退休待遇的构成差异。 [原帖](https://x.com/plantegg/status/2111278706056671454)
- 围绕房地产企业重组、银行坏账和预售房风险评论地产行业处置。 [原帖](https://x.com/giantcutie666/status/2110180203200758269)
- 梳理中国基本养老、年金和个人养老金三类体系及围绕待遇差距的争论。 [原帖](https://x.com/ChinaMacroFacts/status/2109908350498713691)
- 根据个人社保对账单解释缴费基数、年限、统筹账户与个人账户对退休金额的影响。 [原帖](https://x.com/plantegg/status/2109451648435364057)
- 分析中国人口规模和区域产业转移如何让低端制造业在国内多轮流动。 [原帖](https://x.com/lidangzzz/status/2109261275448410181)
- 从水质、空气、气候、交通和基建条件比较中国沿海宜居地。 [原帖](https://x.com/lidangzzz/status/2107116772587401488)
- 用税收、企业利润、就业和消费数据讨论当年加税对不同群体的影响。 [原帖](https://x.com/Ansel_Flipradio/status/2103676085296873783)
- 讨论学术观点进入短视频舆论场时需要补充适用范围并转换为公众易懂表达。 [原帖](https://x.com/CDTChinese/status/2091834476683055126)
- 介绍一篇分析民选领导人破坏公共机构和侵蚀民主制度的政治学文章。 [原帖](https://x.com/chinatransition/status/2091304659218534579)
- 质疑青年就业和灵活就业数据的公共表述前后变化。 [原帖](https://x.com/giantcutie666/status/2091342008702926860)
- 围绕社保缴费基数转发一张图表，但具体数值需查看原图核实。 [原帖](https://x.com/JonesunJS/status/2083436570456326311)

## 教育、成长与自我管理（3 条）

- 长文《普通年轻人如何改命？鲁社长拆解“空间迁徙、职业抉择与阶层跃迁”的生存法则》：从底层社会规则认知、国内南迁与出国底线、考公/刚需技能与 AI 新媒体杠杆/美股二级市场三条路径，以及择偶与“真诚 × 时间”人脉观四个维度梳理务实生存指南。 [原帖](https://x.com/CN_JP_Insight/status/2132813747773464750)
- 把商业、创业和职场选择视作概率博弈，强调守住下限、提高上限并积累复利。 [原帖](https://x.com/ixiaowenz/status/2119041206277800169)
- 推荐 Stanford CS336、推理模型与人类反馈强化学习等 AI 学习资料。 [原帖](https://x.com/dongxi_nlp/status/2114597689228698006)

## 生活、文化与关系（4 条）

- 分享使用 Codex 分析健身训练动作视频、精准定位动作问题的日常健身应用体验。 [原帖](https://x.com/Jiaxi_Cui/status/2133560924204360098)
- 推荐重看香港电影《岁月神偷》，称其温情耐看。 [原帖](https://x.com/HiTw93/status/2107297889722712194)
- 回忆恋爱时期通过同城生活化解争吵的经历，并感叹见面后怒气很快消散。 [原帖](https://x.com/tison1096/status/2073091581993984173)
- 转引李诞关于人为了他人而活的观点。 [原帖](https://x.com/oran_ge/status/2063989670741172290)

## 外链、图片与主题待核实（0 条）

