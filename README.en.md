# Mr. Li’s Resume Assistant · v1.0.1

[简体中文](README.md) · [Download the bilingual skill](downloads/mr-li-resume-assistant-v1.0.1.zip) · [English guide PDF](docs/Guide-EN.pdf) · [中文使用教程 PDF](docs/Guide-ZH.pdf)

Start with one thing you did. The assistant interviews you one question at a time, suggests wording grounded in your experience, shows visual options and prepares a resume or portfolio you can edit.

Choose English, Chinese or both. You can discuss your experience in one language and apply in another.

## Get started

1. Download the [skill ZIP](downloads/mr-li-resume-assistant-v1.0.1.zip). Attach it in Codex and send this message.

   > Install mr-li-resume-assistant from this ZIP in my personal skills folder. Back up any existing version first. Check that SKILL.md is in the correct folder and show me how to start.

2. Open a new chat and try a prompt below. If the skill is missing, restart Codex. For manual installation, check for `~/.codex/skills/mr-li-resume-assistant/SKILL.md`.

**Your first application**

> $mr-li-resume-assistant I am applying for my first job. Ask me one question at a time. Show me layouts and palettes before you produce an editable resume.

**Changing careers**

> $mr-li-resume-assistant I worked at a cafe and want to become a bakery assistant. Help me describe what I did on shift and what I practiced at home. Keep them separate.

**Two languages**

> $mr-li-resume-assistant Interview me in English. Make separate English and Chinese resumes for the same role. Check the spelling of my name, dates, responsibilities, numbers and links in both. Give me editable files and PDFs.

## Choose a look

![Fictional layout and palette options for a record sleeve designer](mr-li-resume-assistant/assets/style-guide-en.png)

Pick a letter for layout and a number for color. **B1** keeps B’s layout and uses palette 1. [See the combination](mr-li-resume-assistant/assets/mix-b1-en.png). You can also describe details to keep or avoid. Ask for a recommendation whenever you feel stuck. Say “You choose” to delegate the decision. Fixed formats, anonymity and plain-text requirements take priority.

## Compare the same experience in two languages

| Fictional example | Preview | Edit |
| --- | --- | --- |
| Bakery Assistant · English | [PDF](examples/Resume-EN.pdf) | [Word](examples/Resume-EN.docx) |
| 烘焙助理 · Chinese | [PDF](examples/Resume-ZH.pdf) | [Word](examples/Resume-ZH.docx) |

The examples use fictional names, employers and projects. Provide your own facts. Explain which photos and work samples may appear in your files and which are for reference only. You can ask for a photo-free application or authorize a portrait based on a photo of yourself.

## Practical notes

- Designed for Codex and compatible skill hosts. Image generation, file formats and rendering depend on the tools available. Optional checks use Python 3.9+, pypdf for PDF text and Pillow for comparison sheets.
- No applications, publication or website by default. Keep personal resumes, IDs, client materials and chat transcripts out of this public repository and its issues.
- Check the final text, fonts, pagination and links on your own device. If migrating from the development name `resume-to-portfolio`, back it up outside the skills directory before installing the new package.

Created by **热心市民李先生 / Mr. Li**.
