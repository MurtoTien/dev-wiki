[Skill的官方网站](https://agentskills.io/home)
## 什么是Skill
是一个包含指令、脚本、模板的可复用的技能包，是大模型可以随时翻阅的说明文档。从本质上讲，技能是一个包含SKILL.md文件的文件夹。

Skill至少包含一个SKILL.md文件，其他可以是任何文件和目录，不过一般是scripts、references、assets
```
my-skill/
├── SKILL.md          # Required: 主体流程步骤规则
├── scripts/          # Optional: 代码目录，里面是可执行的代码脚本
├── references/       # Optional: 参考文献的目录，里面是各种补充文档，有需要的时候再加载。
├── assets/           # Optional: 其它材料目录，里面存放图标、模板、图片、字体等资源
└── ...               # Any additional files or directories
```

## SKILL.md格式
必须包含 YAML 前置元数据，后跟 Markdown 内容。

字段说明：
| 字段 | 是否必须 | 说明 |
| name | 是 | 技能名字，最多64个字符。仅限小写字母、数字和连字符。不得以连字符开头或结尾 |
| description | 是 | 描述技能的作用和使用时机，应包含有助于代理识别相关任务的特定关键词，最多1024个字符 |
| license | 否 |  许可证名称或捆绑许可证文件的引用|
| compatibility | 否 | 说明环境要求（目标产品、系统软件包、网络访问等），最多 500 个字符 |

最小示例：
```
---
name: skill-name
description: A description of what this skill does and when to use it.
---
```
包含可选字段的示例：
```
---
name: pdf-processing
description: Extract PDF text, fill forms, merge files. Use when handling PDFs.
license: Apache-2.0
metadata:
  author: example-org
  version: "1.0"
---
```

正文内容
前置元数据之后的 Markdown 正文包含技能说明，格式没有限制，只需编写有助于代理人有效完成任务的内容即可。

推荐版块：
- 分步说明
- 输入和输出示例
- 常见边界情况

PS：引用其他文件时，请使用相对于技能根目录的相对路径，比如：references/REFERENCE.md

## 可选目录
### scripts
包含可以运行的可执行代码。脚本应：
- 要么是自包含的，要么清楚地记录依赖关系
- 包含有用的错误信息
- 优雅地处理极端情况

### references
包含Agent需要时可查阅的其他文档：
- REFERENCE.md- 详细技术参考
- FORMS.md- 表单模板或结构化数据格式
- 域特定文件（finance.md，，legal.md等）

按需加载这些文件，因此文件越小，对上下文信息的依赖就越少

### assets
包含静态资源：
- 模板（文档模板、配置模板）
- 图片（图表、示例）
- 数据文件（查找表、模式）

### 三层渐进式披露（Progressive Disclosure） 机制
- 第 1 层（对话启动时）：只加载每个 Skill 的 name 和 description（YAML 头部）
- 第 2 层（命中 Skill 时）：全量读取主文件 SKILL.md，让 Agent 知道整体 SOP 流程。
- 第 3 层（执行到对应步骤时，按需加载）：references、scripts、assets目录文件都是按需加载的，实际需要查看的时候再加载。