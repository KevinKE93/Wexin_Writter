# WeChat Official Account API Notes

Use this reference before troubleshooting API calls or modifying `scripts/wechat_mp.py`.

## Core Flow

1. Obtain `access_token` with AppID/AppSecret.
2. Upload article body images with `media/uploadimg`; replace local or external URLs with returned WeChat image URLs.
3. Upload the cover image as permanent `thumb` material with `material/add_material`.
4. Create a draft with `draft/add`.
5. Stop. Publishing is protected and requires explicit user confirmation.

## Endpoints

- Access token: `GET https://api.weixin.qq.com/cgi-bin/token?grant_type=client_credential&appid=APPID&secret=APPSECRET`
- Upload article image: `POST https://api.weixin.qq.com/cgi-bin/media/uploadimg?access_token=ACCESS_TOKEN`
- Add permanent material: `POST https://api.weixin.qq.com/cgi-bin/material/add_material?access_token=ACCESS_TOKEN&type=thumb`
- Add draft: `POST https://api.weixin.qq.com/cgi-bin/draft/add?access_token=ACCESS_TOKEN`
- Get draft: `POST https://api.weixin.qq.com/cgi-bin/draft/get?access_token=ACCESS_TOKEN`
- Publish draft: `POST https://api.weixin.qq.com/cgi-bin/freepublish/submit?access_token=ACCESS_TOKEN`
- Get publish status: `POST https://api.weixin.qq.com/cgi-bin/freepublish/get?access_token=ACCESS_TOKEN`

Official docs entry point: https://developers.weixin.qq.com/doc/offiaccount/Getting_Started/Overview.html

## Draft Article Fields

Minimum fields used by this skill:

- `title`
- `author`
- `digest`
- `content`
- `thumb_media_id`
- `need_open_comment`
- `only_fans_can_comment`

WeChat may reject drafts without a valid permanent `thumb_media_id`. For real draft creation, provide either `--cover` or `--thumb-media-id`.

## Content Constraints

- Use inline styles. WeChat filters or ignores many tags and external styles.
- Do not include JavaScript, forms, iframes, embeds, external CSS, or event handler attributes.
- Body image URLs should come from the article image upload endpoint.
- Keep generated HTML compact enough for WeChat content limits.
- Use UTF-8 JSON with `ensure_ascii=False` equivalent behavior.

## Common Error Codes

- `40001`: invalid credential or access token. Recheck AppID/AppSecret and token freshness.
- `40007`: invalid media ID. Re-upload cover as permanent `thumb` material.
- `40013`: invalid AppID.
- `40164`: caller IP is not in the WeChat MP IP whitelist.
- `45009`: API call quota exceeded.
- `48001`: API unauthorized for this account or permission not enabled.

## Security Rules

- Do not store credentials in the skill folder.
- Do not add credentials to shell startup files.
- Prefer process-scoped environment variables or one-time CLI flags.
- Redact tokens and secrets in all user-visible output.
