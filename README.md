# 李先生简历助手 Skill · v1.0.1

[English](README.en.md) · [下载双语安装包](downloads/mr-li-resume-assistant-v1.0.1.zip) · [中文使用教程 PDF](docs/Guide-ZH.pdf) · [English guide PDF](docs/Guide-EN.pdf)

从一句“我不知道自己有什么值得写”开始。助手一次问一件事，先帮你说清做过的工作，再让你看图选风格和配色，最后做出方便投递和自己修改的文件。

支持中文、英文和双语求职。你可以用中文讲经历，用英文投简历。

## 第一次使用

1. 点开 [安装包](downloads/mr-li-resume-assistant-v1.0.1.zip)，下载原文件。把 ZIP 拖进 Codex，发送下面这句话。

   > 请将附件里的 mr-li-resume-assistant 安装到我的个人 Skills 目录。已有同名版本请先备份。检查 SKILL.md 所在位置，告诉我如何调用。

2. 新开对话，复制一条开场白。如果找不到助手，重启 Codex。手动安装时，入口应为 `~/.codex/skills/mr-li-resume-assistant/SKILL.md`。

**第一次求职**

> $mr-li-resume-assistant 我想找份工作，还没写过简历。一次问我一个问题，等我回答。先让我看风格和颜色，再做可编辑的简历。

**中文沟通，英文投递**

> $mr-li-resume-assistant 我会用中文回答。请按我发的英文招聘要求做一份英文简历，先确认我的英文署名。不要编造数据。给我 PDF 和能在 Word 里修改的版本。

**中英文各一份**

> $mr-li-resume-assistant 请用同一份经历做中英文两份简历，分别排版。姓名、时间、职责、数字和链接逐项核对。

## 怎么选样式

![虚构的音乐设计风格选择板](mr-li-resume-assistant/assets/style-guide.png)

字母选构图，数字选配色。回 **B1** 就是 B 的排版配第 1 组颜色。[查看混搭结果](mr-li-resume-assistant/assets/mix-b1.png)。只喜欢某个细节也可以直接说。“我不会选”会得到推荐，“你来定”才交给助手决定。岗位有固定模板、需要匿名或只收纯文字时，优先遵守投递要求。

## 看同一份经历的两种写法

| 虚构样例 | 预览 | 可修改 |
| --- | --- | --- |
| 烘焙助理 · 中文 | [PDF](examples/Resume-ZH.pdf) | [Word](examples/Resume-ZH.docx) |
| Bakery Assistant · English | [PDF](examples/Resume-EN.pdf) | [Word](examples/Resume-EN.docx) |

示例姓名、雇主和经历均为虚构，仅供学习。按需要准备旧简历、招聘要求、本人可展示的作品和照片。告诉助手哪些能放进成品，哪些只能参考。它可以根据本人照片制作获准的形象照，也能做无照简历。

## 使用边界

- 这是一项供 Codex 等兼容环境读取的 Skill。可用格式、图像生成和渲染效果取决于本机工具。可选校验脚本支持 Python 3.9+，PDF 文字检查使用 pypdf，对照图使用 Pillow。
- 默认不代投、不建站、不公开材料。公开仓库只放通用方法和虚构示例。请勿把自己的简历、证件、聊天记录或客户资料提交到这个仓库或公开 Issue。
- 发送前请用你自己的设备核对文字、字体、页数、联系方式和链接。若从内部旧版 `resume-to-portfolio` 迁移，请先备份旧版并移出 Skills 目录，再安装新版。旧项目可保留。

由 **热心市民李先生** 制作。
