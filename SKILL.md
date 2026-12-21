---
name: Weixin_Writer
description: Write, polish, style, illustrate, render, and push WeChat Official Account articles to the WeChat MP draft box. Use when the user asks to draft or rewrite a WeChat article, choose a WeChat layout style, apply mobile-first article formatting, prepare cover/body image plans, convert Markdown to WeChat-safe HTML, upload images/materials, create a WeChat draft, inspect draft/publish status, or publish only after explicit confirmation.
---

# Weixin_Writer

Use this skill to produce WeChat Official Account article packages and, when credentials are available, create drafts in the WeChat MP backend.

Default to draft-box delivery. Never publish automatically.

## Core Workflow

1. Clarify or infer the article brief:
   - target reader, purpose, desired length, column/category, freshness requirements, tone, conversion goal, and image needs.
   - If facts, dates, market claims, product details, policy details, or current events may have changed, browse and cite current sources before writing.
2. Load account and workflow context:
   - If a local `references/profile.md` exists, use it for account positioning, columns, tone, style, CTA preferences, and risk boundaries. The current brief takes priority over defaults.
   - If the file is absent, use the brief and built-in style rules. Ask only about gaps that materially affect the article. Keep `references/profile.example.md` blank.
   - Load `references/article-workflow.md` before producing or restructuring a full article.
3. Route the article style:
   - Load `article_layout/README.md` and `article_layout/style_index.json`.
   - Always load `article_layout/markdown规范/共性原则.md` as the global writing and layout rule.
   - Select one style file from `article_layout/markdown规范/` by content type, user request, or account defaults.
   - Tell the user the selected style and one short reason before presenting the article package.
4. Produce the article package:
   - Include 3–8 title options, one recommendation, a digest that adds information to the title (ideally 45–75 Chinese characters, always under 120), the selected style, article Markdown, cover and body image plans, and a final checklist.
   - Apply the writing and mobile checks in `references/article-workflow.md`. Lead with a concrete finding, keep figures and units consistent, and make the first two screens useful to readers.
5. Prepare WeChat-safe HTML:
   - Use inline styles only. Do not rely on `<style>`, JavaScript, external CSS, forms, embeds, objects, or iframes.
   - Render Markdown with the bundled script:
     `python3 scripts/wechat_mp.py render --input article.md --output 公众号排版.html`
   - For a full package, build a separate local `预览.html` with 390px and 680px views and a button to copy only the article. Keep preview controls and scripts out of the WeChat content.
6. Handle images:
   - Prefer user-provided local images when available.
   - If new bitmap images are needed, use the image generation workflow and save local files before upload.
   - Upload body images through the WeChat article image endpoint and replace local/third-party URLs with returned WeChat image URLs before creating a draft.
   - Upload the cover as permanent `thumb` material, or pass an existing `thumb_media_id`.
7. Create the draft only after the user has approved the final title, digest, article body, and images:
   `python3 scripts/wechat_mp.py create-draft --input article.md --title "..." --digest "..." --cover cover.png`
8. After creating a draft, report the returned `media_id` and tell the user to inspect it in `https://mp.weixin.qq.com`.

## Style Routing

Use `article_layout/style_index.json` as the machine-readable catalog:

- 科普、方法论、专业解读 -> 极简知识科普风
- 行业分析、人物报道、深度评论 -> 商业媒体深度风
- 故事、观点、情感共鸣 -> 情绪故事治愈风
- 教程、运营、职场、技能分享 -> 教程干货效率风
- 活动推文、上新、宣传物料 -> 品牌营销活动风
- 商业复盘、报告摘要、趋势洞察 -> 财经专业报告风

If content matches multiple styles, prefer the user's explicit style, then account profile defaults, then the strongest article goal: conversion > data/report > tutorial > story/emotion > industry depth > general knowledge.

## Publishing Boundary

- Default action: create a draft in the WeChat MP draft box.
- Protected action: publishing requires the user to explicitly request publication after seeing the draft details. Before calling `publish`, ask for a fresh confirmation in the same turn.
- Never publish from inferred intent such as "prepare", "push", "send", "update", or "continue maintaining"; treat those as draft creation unless the user says to publish.

Protected publish command:

```bash
python3 scripts/wechat_mp.py publish --media-id MEDIA_ID --confirm-publish "I understand this will publish to WeChat"
```

## Credentials And Safety

- Read credentials only from process-scoped flags or environment variables:
  - `WECHAT_MP_APPID` or `WECHAT_APPID`
  - `WECHAT_MP_SECRET` or `WECHAT_SECRET`
  - optional `WECHAT_MP_AUTHOR` or `WECHAT_AUTHOR`
- Never write AppID, AppSecret, access tokens, or returned tokens into skill files, shell startup files, article files, logs, screenshots, or final answers.
- If the API returns an IP whitelist error, tell the user to add the current egress IP in WeChat MP Admin > Development > Basic Configuration > IP whitelist.
- Read `references/wechat-api.md` before troubleshooting WeChat API errors or changing the upload/publish flow.

## Script Usage

The bundled scripts intentionally use only the Python standard library.

Validate the style catalog:

```bash
python3 scripts/layout_catalog.py validate
```

Render Markdown to WeChat-safe HTML:

```bash
python3 scripts/wechat_mp.py render --input article.md --output article.html
```

Dry-run payload generation without network calls:

```bash
python3 scripts/wechat_mp.py create-draft --input article.md --title "标题" --digest "摘要" --thumb-media-id THUMB_MEDIA_ID --dry-run --output draft_payload.json
```

Create a real draft:

```bash
python3 scripts/wechat_mp.py create-draft --input article.md --title "标题" --digest "摘要" --cover cover.png
```

Use `--access-token` only when the caller already has a valid token. Otherwise the script obtains one from AppID/AppSecret.

## Output Checklist

Before calling the API, verify:

- The selected style, common layout rules, and any applicable local preferences were used.
- Title is not empty and is within WeChat title limits.
- The digest complements the title and stays under 120 Chinese characters.
- Check the Chinese prose, numbers, and sources. Remove private addresses, local paths, internal names, and any sensitive details visible in images.
- At 390px, check for horizontal overflow, awkward table labels, and broken images. For editor paste, check code line breaks and any article links.
- Cover exists locally or an existing `thumb_media_id` was provided.
- Body images are uploaded to WeChat or intentionally absent.
- HTML contains no `<script>`, `<style>`, iframe/embed/object tags, external CSS, event handler attributes, or non-WeChat body image URLs.
- The user approved the final package for draft creation.
