# Wexin Writer

Codex skill for writing, styling, illustrating, rendering, and pushing WeChat Official Account articles to the WeChat MP draft box.

## Install

```bash
python3 ~/.codex/skills/.system/skill-installer/scripts/install-skill-from-github.py \
  --repo KevinKE93/Wexin_Writter \
  --ref dev \
  --path skills/wechat-mp-publisher
```

Restart Codex after installation so the skill is picked up.

## Skill

The installable skill lives at:

```text
skills/wechat-mp-publisher
```

It includes:

- `SKILL.md` for the core WeChat article workflow.
- `article_layout/` for WeChat article style routing and layout references.
- `scripts/wechat_mp.py` for Markdown rendering, image upload, draft creation, draft lookup, protected publishing, and publish status.
- `scripts/layout_catalog.py` for validating and inspecting the bundled layout catalog.
