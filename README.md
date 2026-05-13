# Weixin Writer

Weixin Writer is a Codex skill for creating polished WeChat Official Account articles. It helps an agent draft, rewrite, route layout style, plan cover/body images, render WeChat-safe HTML, and push approved articles to the WeChat MP draft box.

The project is intentionally focused on one workflow: **WeChat article writing and layout**. It does not include generic UI, app, or engineering workflow references.

## What It Does

- Drafts or rewrites WeChat Official Account articles from a topic, outline, or raw draft.
- Selects an article layout style from a structured WeChat formatting catalog.
- Applies mobile-first article structure: short paragraphs, clear headings, summaries, quotes, tables, FAQ, and CTA.
- Plans cover images and body images for the selected article style.
- Converts Markdown to WeChat-safe inline-styled HTML.
- Uploads body images and cover materials through the WeChat Official Account API.
- Creates WeChat MP drafts by default.
- Protects publishing behind an explicit confirmation step.

## Install

Install the skill from the `dev` branch:

```bash
python3 ~/.codex/skills/.system/skill-installer/scripts/install-skill-from-github.py \
  --repo KevinKE93/Wexin_Writter \
  --ref dev \
  --path . \
  --name wechat-mp-publisher
```

Restart Codex after installation so the skill is picked up.

## Usage

In Codex, ask for the skill by name:

```text
Use $wechat-mp-publisher to write a WeChat Official Account article about ...
```

Typical outputs include:

- 3-8 title options
- recommended title
- digest under 120 Chinese characters
- selected layout style and reason
- article Markdown
- cover image plan
- body image plan
- WeChat render notes
- final pre-draft checklist

## Article Layout System

The skill includes a dedicated WeChat article layout catalog:

```text
article_layout
```

Available styles:

| Content Type | Layout Style |
|---|---|
| 科普、方法论、专业解读 | 极简知识科普风 |
| 行业分析、人物报道、深度评论 | 商业媒体深度风 |
| 故事、观点、情感共鸣 | 情绪故事治愈风 |
| 教程、运营、职场、技能分享 | 教程干货效率风 |
| 活动推文、上新、宣传物料 | 品牌营销活动风 |
| 商业复盘、报告摘要、趋势洞察 | 财经专业报告风 |

The skill always loads the common layout principles first, then selects one style file based on the user's request, article type, or account profile defaults.

## WeChat API Setup

The publishing helper reads credentials only from process-scoped flags or environment variables:

```bash
export WECHAT_MP_APPID="your-appid"
export WECHAT_MP_SECRET="your-app-secret"
export WECHAT_MP_AUTHOR="optional-author-name"
```

The script never stores AppID, AppSecret, access tokens, or returned tokens in repository files.

If the WeChat API returns `40164`, add the current egress IP to:

```text
WeChat MP Admin > Development > Basic Configuration > IP whitelist
```

## CLI Commands

Validate the bundled layout catalog:

```bash
python3 scripts/layout_catalog.py validate
```

List available styles:

```bash
python3 scripts/layout_catalog.py list-styles
```

Render Markdown to WeChat-safe HTML:

```bash
python3 scripts/wechat_mp.py render \
  --input article.md \
  --output article.html
```

Generate a draft payload without network calls:

```bash
python3 scripts/wechat_mp.py create-draft \
  --input article.md \
  --title "标题" \
  --digest "摘要" \
  --thumb-media-id THUMB_MEDIA_ID \
  --dry-run \
  --output draft_payload.json
```

Create a real WeChat MP draft:

```bash
python3 scripts/wechat_mp.py create-draft \
  --input article.md \
  --title "标题" \
  --digest "摘要" \
  --cover cover.png
```

Publishing is protected and requires an exact confirmation string:

```bash
python3 scripts/wechat_mp.py publish \
  --media-id MEDIA_ID \
  --confirm-publish "I understand this will publish to WeChat"
```

## Repository Structure

```text
.
├── README.md
├── SKILL.md
├── agents/
│   └── openai.yaml
├── article_layout/
│   ├── README.md
│   ├── style_index.json
│   ├── images/
│   └── markdown规范/
├── references/
│   ├── article-workflow.md
│   ├── profile.md
│   └── wechat-api.md
└── scripts/
    ├── layout_catalog.py
    └── wechat_mp.py
```

## Development Checks

Run these before committing changes:

```bash
python3 scripts/layout_catalog.py validate
python3 scripts/wechat_mp.py self-test
python3 -m py_compile \
  scripts/wechat_mp.py \
  scripts/layout_catalog.py
```

For installability, test with a temporary destination:

```bash
python3 ~/.codex/skills/.system/skill-installer/scripts/install-skill-from-github.py \
  --repo KevinKE93/Wexin_Writter \
  --ref dev \
  --path . \
  --name wechat-mp-publisher \
  --dest /private/tmp/wexin-skill-install-test
```

## Safety Boundaries

- Default delivery target is the WeChat MP draft box.
- Publishing is never inferred from "prepare", "push", "send", or "update".
- Real publishing requires a fresh explicit confirmation.
- API credentials and tokens must not be committed, logged, screenshotted, or pasted into final answers.
- Current or risky claims should be verified before article drafting.
