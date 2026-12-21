# WeChat Article Workflow

Use this reference when drafting, rewriting, styling, or packaging a WeChat Official Account article.

## Required Context

Use `references/profile.md` only if it exists locally. Without it, work from the current brief and the style catalog. The example file is a blank template for contributors.

Load these files for full article work:

1. `article_layout/README.md`
2. `article_layout/style_index.json`
3. `article_layout/markdown规范/共性原则.md`
4. The selected style file under `article_layout/markdown规范/`

Load `references/wechat-api.md` before changing API behavior, troubleshooting WeChat errors, uploading images, creating drafts, or publishing.

## Production Flow

```text
brief
-> local account preferences (if available)
-> style routing
-> article structure
-> writing and layout pass
-> cover/body image plan
-> Markdown package
-> WeChat-safe HTML render and local preview
-> dry-run payload or draft creation
```

## Brief Intake

Infer missing values when safe. Ask only when the missing value would materially change the output.

- Audience: who will read this article.
- Purpose: inform, explain, persuade, sell, announce, summarize, or invite interaction.
- Content type: knowledge, industry analysis, story, tutorial, marketing, or report.
- Length: short, medium, long, or user-provided target.
- Freshness: whether current facts, data, policy, product details, prices, or market claims need browsing.
- Images: cover needed, body images needed, user-provided images, generated images, charts, or screenshots.
- Draft goal: Markdown only, HTML render, dry-run payload, or WeChat draft box.

## Style Routing

Use this routing table unless the user explicitly chooses a style:

| Content type | Style |
|---|---|
| 科普、方法论、专业解读 | 极简知识科普风 |
| 行业分析、人物报道、深度评论 | 商业媒体深度风 |
| 故事、观点、情感共鸣 | 情绪故事治愈风 |
| 教程、运营、职场、技能分享 | 教程干货效率风 |
| 活动推文、上新、宣传物料 | 品牌营销活动风 |
| 商业复盘、报告摘要、趋势洞察 | 财经专业报告风 |

Tie-break priority:

1. User-specified style.
2. Account or column default, if configured.
3. Strong conversion target.
4. Heavy data/report structure.
5. Step-by-step operational content.
6. Story or emotional pacing.
7. Industry/company/person depth.
8. General knowledge or methodology.

Always report:

- Selected style.
- One short reason.
- Any style mismatch or tradeoff, if relevant.

## Article Package Contract

Return these fields for a complete article package:

- Selected style:
- Style reason:
- Title options: 3-8 options.
- Recommended title:
- Digest: ideally 45–75 Chinese characters, always under 120. Add a finding, benefit, or detail the title leaves out. Avoid repeating the opening line.
- Article Markdown:
- Cover image plan:
- Body image plan:
- WeChat article HTML (`公众号排版.html`) and local preview (`预览.html`).
- WeChat render notes:
- Final checklist:

The Markdown should use constructs supported by `scripts/wechat_mp.py`:

- Headings: `#`, `##`, `###`
- Paragraphs
- Blockquotes
- Bullet lists
- Ordered lists
- Markdown tables
- Images: `![alt](path-or-url)`
- Inline emphasis: `**bold**`, `*emphasis*`, and backtick code

Do not depend on raw HTML in the article body unless the user explicitly asks for a custom HTML pass.

## Writing and evidence

- Open with something the reader can verify or picture. For a review or tutorial, show the result and its strongest evidence within the first two screens. Move long tables below the point they support.
- Use direct Chinese sentences with a clear subject and verb. Cut stock transitions such as `值得注意的是` or `不难发现`, formulaic contrasts, and announcements about what comes next. Avoid invented anecdotes and imitation of past AI drafts. Keep familiar technical terms in their usual form.
- Choose numbers that explain what changed for the reader. Keep the same baseline, time window, and units across headlines, charts, and body text. Explain any change of basis. Round only when precision is immaterial and keep exact figures and sources in the chart or a local `数据核验清单.md`.
- When a subtopic warrants a separate article, save it in a local `下篇储备·*.md` file. Link to earlier posts only when relevant and verified for this account. Omit links if those posts are unavailable.
- Close with a useful takeaway or a specific question. Keep necessary qualifications next to the claims they affect.

## Layout Pass

After the first draft, run a layout pass:

1. Split long paragraphs for mobile reading.
2. Ensure title hierarchy does not exceed 3 levels.
3. Check how quickly the opening delivers on the title.
4. Use short headings and paragraphs. Reserve callouts, quotes, tables, FAQ, or CTA for information that benefits from them.
5. Keep highlighting sparse.
6. Place image/chart suggestions where they support comprehension.
7. End with a clear conclusion, action, or interaction prompt.

## Image Plan

Cover plan should include:

- Concept:
- Style:
- Main visual:
- Text overlay, if any:
- Aspect ratio:
- Image generation prompt, if needed:

Body image plan should include:

- Placement:
- Purpose:
- Image type: generated image, chart, screenshot, photo, or diagram.
- Upload note: local body images must be uploaded with `--upload-inline-images` before draft creation.

## Local preview and editor checks

- Match the cover and body graphics to the chosen style. Favor legible contrast and short captions. Keep GIFs small enough for mobile viewing and drop purely decorative images.
- Render the inline-styled article first. Build `预览.html` separately with 390px and 680px views and one-click copying of the article body alone. Keep any preview JavaScript, CSS, and controls outside the copied content.
- Measure the article container at 390 CSS pixels, even if the browser window is wider. Check `scrollWidth <= clientWidth`, wait for images to load, verify each image has a nonzero natural width, and inspect the full article visually. Prefer narrow tables with short labels and up to three columns.
- For editor paste, escape the code and wrap each line in its own `<p>` inside a styled `<section>`. Preserve indentation and blank lines. Check the result after pasting. Use native WeChat links for verified posts (`data-linktype="2"`) and check each destination.
- The bundled renderer emits `<pre><code>` for fenced code. The draft command renders Markdown again, so edits to the preview or pasted HTML do not carry over to the API payload. Check the actual delivery format before requesting approval.

## Draft And API Boundary

Default to Markdown or draft-box delivery. Publishing requires a fresh explicit user confirmation in the same turn.

Use the dry-run command before real draft creation when possible:

```bash
python3 scripts/wechat_mp.py create-draft --input article.md --title "标题" --digest "摘要" --thumb-media-id THUMB_MEDIA_ID --dry-run --output draft_payload.json
```

Use a real cover upload or existing `thumb_media_id` for real draft creation:

```bash
python3 scripts/wechat_mp.py create-draft --input article.md --title "标题" --digest "摘要" --cover cover.png
```

If the user approves saving through an authenticated WeChat editor, save only as a draft and inspect the opening, middle, and end of the saved draft. Publishing still requires separate confirmation.

## Quality Checklist

- Style was selected from `article_layout/style_index.json`.
- Common layout principles and any local voice and terminology preferences were applied.
- Selected style checklist was used.
- Digest adds information to the title and stays under 120 Chinese characters.
- The opening delivers the main point. Figures use consistent units and time windows.
- The article fits a 390px container with legible tables and no broken images.
- Code line breaks and article links were checked in the intended delivery format when applicable.
- Text, HTML, and visuals were checked for personal email addresses, local file paths, credentials, and confidential names.
- Claims needing current verification were verified or flagged.
- Cover/body image plan is explicit.
- HTML render is free of blocked tags and event handlers.
- User approval exists before draft creation.
- Publishing is not attempted without explicit confirmation.
