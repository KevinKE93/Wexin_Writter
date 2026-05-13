#!/usr/bin/env python3
"""Create WeChat Official Account article drafts from local Markdown.

This script intentionally uses only the Python standard library. It does not
store credentials and it redacts tokens/secrets from errors printed to users.
"""

from __future__ import annotations

import argparse
import html
import json
import mimetypes
import os
import re
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


API_BASE = "https://api.weixin.qq.com/cgi-bin"
PUBLISH_CONFIRMATION = "I understand this will publish to WeChat"
STYLE_ROOT = "font-family:-apple-system,BlinkMacSystemFont,'Helvetica Neue',Arial,sans-serif;color:#1f2933;line-height:1.85;font-size:16px;"
STYLE_P = "margin:0 0 1em 0;"
STYLE_H2 = "font-size:20px;font-weight:700;margin:1.6em 0 .8em;padding-left:12px;border-left:4px solid #1f7a54;color:#102a43;line-height:1.45;"
STYLE_H3 = "font-size:18px;font-weight:700;margin:1.35em 0 .65em;color:#102a43;line-height:1.45;"
STYLE_QUOTE = "margin:1.1em 0;padding:10px 14px;border-left:3px solid #9fb3c8;background:#f5f7fa;color:#52606d;"
STYLE_LI = "margin:.35em 0;"
STYLE_CODE = "font-family:Menlo,Consolas,monospace;background:#f5f7fa;border-radius:4px;padding:2px 4px;font-size:14px;"
STYLE_PRE = "white-space:pre-wrap;word-break:break-word;background:#f5f7fa;border-radius:6px;padding:12px;margin:1em 0;font-size:14px;line-height:1.65;"
STYLE_IMG = "max-width:100%;height:auto;display:block;margin:14px auto;border-radius:4px;"
STYLE_TABLE = "width:100%;border-collapse:collapse;margin:1em 0;font-size:14px;line-height:1.6;"
STYLE_TH = "border:1px solid #d9e2ec;background:#f5f7fa;padding:8px;text-align:left;font-weight:700;color:#102a43;"
STYLE_TD = "border:1px solid #d9e2ec;padding:8px;vertical-align:top;"


class WeChatError(RuntimeError):
    """Raised when WeChat returns an error response."""


@dataclass
class Credentials:
    appid: str | None
    secret: str | None
    access_token: str | None


def redact(value: str) -> str:
    redacted = value
    for key in ("WECHAT_MP_SECRET", "WECHAT_SECRET", "WECHAT_MP_APPID", "WECHAT_APPID"):
        secret = os.environ.get(key)
        if secret:
            redacted = redacted.replace(secret, "***REDACTED***")
    redacted = re.sub(r"(access_token=)[^&\s]+", r"\1***REDACTED***", redacted)
    redacted = re.sub(r'("access_token"\s*:\s*")[^"]+', r"\1***REDACTED***", redacted)
    return redacted


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def request_json(url: str, method: str = "GET", data: bytes | None = None, headers: dict[str, str] | None = None) -> dict:
    req = urllib.request.Request(url, data=data, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            raw = response.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise WeChatError(redact(f"HTTP {exc.code}: {body}")) from exc
    except urllib.error.URLError as exc:
        raise WeChatError(redact(f"Network error: {exc}")) from exc

    try:
        payload = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise WeChatError(redact(f"Invalid JSON response: {raw[:300]}")) from exc

    errcode = payload.get("errcode")
    if errcode not in (None, 0):
        raise WeChatError(redact(json.dumps(payload, ensure_ascii=False)))
    return payload


def get_credentials(args: argparse.Namespace) -> Credentials:
    return Credentials(
        appid=args.appid or os.environ.get("WECHAT_MP_APPID") or os.environ.get("WECHAT_APPID"),
        secret=args.secret or os.environ.get("WECHAT_MP_SECRET") or os.environ.get("WECHAT_SECRET"),
        access_token=args.access_token or os.environ.get("WECHAT_MP_ACCESS_TOKEN"),
    )


def get_access_token(credentials: Credentials) -> str:
    if credentials.access_token:
        return credentials.access_token
    if not credentials.appid or not credentials.secret:
        raise WeChatError("Missing credentials. Provide --appid/--secret or WECHAT_MP_APPID/WECHAT_MP_SECRET.")
    query = urllib.parse.urlencode(
        {
            "grant_type": "client_credential",
            "appid": credentials.appid,
            "secret": credentials.secret,
        }
    )
    payload = request_json(f"{API_BASE}/token?{query}")
    token = payload.get("access_token")
    if not token:
        raise WeChatError(redact(f"Missing access_token in response: {payload}"))
    return token


def multipart_body(field_name: str, file_path: Path) -> tuple[bytes, str]:
    boundary = f"----codex-wechat-{int(time.time() * 1000)}"
    mime_type = mimetypes.guess_type(file_path.name)[0] or "application/octet-stream"
    file_data = file_path.read_bytes()
    headers = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="{field_name}"; filename="{file_path.name}"\r\n'
        f"Content-Type: {mime_type}\r\n\r\n"
    ).encode("utf-8")
    body = headers + file_data + f"\r\n--{boundary}--\r\n".encode("utf-8")
    return body, f"multipart/form-data; boundary={boundary}"


def post_multipart(url: str, file_path: Path, field_name: str = "media") -> dict:
    if not file_path.exists():
        raise WeChatError(f"File not found: {file_path}")
    body, content_type = multipart_body(field_name, file_path)
    return request_json(url, method="POST", data=body, headers={"Content-Type": content_type})


def upload_article_image(access_token: str, image_path: Path) -> str:
    query = urllib.parse.urlencode({"access_token": access_token})
    payload = post_multipart(f"{API_BASE}/media/uploadimg?{query}", image_path)
    url = payload.get("url")
    if not url:
        raise WeChatError(redact(f"Upload image response missing url: {payload}"))
    return url


def upload_cover_thumb(access_token: str, cover_path: Path) -> str:
    query = urllib.parse.urlencode({"access_token": access_token, "type": "thumb"})
    payload = post_multipart(f"{API_BASE}/material/add_material?{query}", cover_path)
    media_id = payload.get("media_id")
    if not media_id:
        raise WeChatError(redact(f"Upload cover response missing media_id: {payload}"))
    return media_id


def post_json(access_token: str, endpoint: str, payload: dict) -> dict:
    query = urllib.parse.urlencode({"access_token": access_token})
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    return request_json(
        f"{API_BASE}/{endpoint}?{query}",
        method="POST",
        data=data,
        headers={"Content-Type": "application/json; charset=utf-8"},
    )


def add_draft(access_token: str, article: dict) -> str:
    payload = post_json(access_token, "draft/add", {"articles": [article]})
    media_id = payload.get("media_id")
    if not media_id:
        raise WeChatError(redact(f"Draft response missing media_id: {payload}"))
    return media_id


def get_draft(access_token: str, media_id: str) -> dict:
    return post_json(access_token, "draft/get", {"media_id": media_id})


def publish_draft(access_token: str, media_id: str, confirmation: str) -> dict:
    if confirmation != PUBLISH_CONFIRMATION:
        raise WeChatError(f'Publishing blocked. Pass --confirm-publish "{PUBLISH_CONFIRMATION}" exactly.')
    return post_json(access_token, "freepublish/submit", {"media_id": media_id})


def publish_status(access_token: str, publish_id: str) -> dict:
    return post_json(access_token, "freepublish/get", {"publish_id": publish_id})


def normalize_image_path(raw: str, base_dir: Path) -> Path | None:
    parsed = urllib.parse.urlparse(raw)
    if parsed.scheme in ("http", "https"):
        return None
    candidate = Path(urllib.parse.unquote(raw))
    if not candidate.is_absolute():
        candidate = base_dir / candidate
    return candidate


def upload_markdown_images(markdown: str, base_dir: Path, access_token: str) -> str:
    image_re = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")

    def replace(match: re.Match[str]) -> str:
        alt = match.group(1)
        target = match.group(2).strip()
        image_path = normalize_image_path(target, base_dir)
        if image_path is None:
            return match.group(0)
        uploaded_url = upload_article_image(access_token, image_path)
        return f"![{alt}]({uploaded_url})"

    return image_re.sub(replace, markdown)


def inline_code(text: str) -> str:
    pieces = re.split(r"(`[^`]+`)", text)
    rendered: list[str] = []
    for piece in pieces:
        if piece.startswith("`") and piece.endswith("`") and len(piece) >= 2:
            rendered.append(f'<code style="{STYLE_CODE}">{html.escape(piece[1:-1])}</code>')
        else:
            rendered.append(html.escape(piece))
    return "".join(rendered)


def render_inline(text: str) -> str:
    escaped = inline_code(text)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", escaped)
    return escaped


def render_markdown(markdown: str) -> str:
    lines = markdown.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    out: list[str] = [f'<section style="{STYLE_ROOT}">']
    paragraph: list[str] = []
    list_items: list[str] = []
    list_tag = "ul"
    table_lines: list[str] = []
    in_code = False
    code_lines: list[str] = []

    def flush_paragraph() -> None:
        nonlocal paragraph
        if paragraph:
            text = " ".join(line.strip() for line in paragraph if line.strip())
            out.append(f'<p style="{STYLE_P}">{render_inline(text)}</p>')
            paragraph = []

    def flush_list() -> None:
        nonlocal list_items, list_tag
        if list_items:
            out.append(f'<{list_tag} style="margin:0 0 1em 1.2em;padding:0;">')
            for item in list_items:
                out.append(f'<li style="{STYLE_LI}">{render_inline(item)}</li>')
            out.append(f"</{list_tag}>")
            list_items = []
            list_tag = "ul"

    def add_list_item(tag: str, item: str) -> None:
        nonlocal list_items, list_tag
        if list_items and list_tag != tag:
            flush_list()
        list_tag = tag
        list_items.append(item)

    def is_table_line(value: str) -> bool:
        stripped = value.strip()
        return stripped.startswith("|") and stripped.endswith("|") and stripped.count("|") >= 2

    def split_table_row(value: str) -> list[str]:
        return [cell.strip() for cell in value.strip().strip("|").split("|")]

    def is_separator_row(cells: list[str]) -> bool:
        return all(re.fullmatch(r":?-{3,}:?", cell.replace(" ", "")) for cell in cells)

    def flush_table() -> None:
        nonlocal table_lines
        if not table_lines:
            return
        rows = [split_table_row(line) for line in table_lines]
        if len(rows) >= 2 and is_separator_row(rows[1]):
            headers = rows[0]
            body_rows = rows[2:]
        else:
            headers = []
            body_rows = rows
        out.append(f'<table style="{STYLE_TABLE}">')
        if headers:
            out.append("<thead><tr>")
            for cell in headers:
                out.append(f'<th style="{STYLE_TH}">{render_inline(cell)}</th>')
            out.append("</tr></thead>")
        out.append("<tbody>")
        for row in body_rows:
            out.append("<tr>")
            for cell in row:
                out.append(f'<td style="{STYLE_TD}">{render_inline(cell)}</td>')
            out.append("</tr>")
        out.append("</tbody></table>")
        table_lines = []

    for raw_line in lines:
        line = raw_line.rstrip()
        if line.strip().startswith("```"):
            flush_paragraph()
            flush_list()
            flush_table()
            if in_code:
                code = html.escape("\n".join(code_lines))
                out.append(f'<pre style="{STYLE_PRE}"><code>{code}</code></pre>')
                code_lines = []
                in_code = False
            else:
                in_code = True
            continue
        if in_code:
            code_lines.append(raw_line)
            continue
        if is_table_line(line):
            flush_paragraph()
            flush_list()
            table_lines.append(line.strip())
            continue
        flush_table()
        if not line.strip():
            flush_paragraph()
            flush_list()
            continue

        image_match = re.match(r"!\[([^\]]*)\]\(([^)]+)\)", line.strip())
        if image_match:
            flush_paragraph()
            flush_list()
            flush_table()
            alt = html.escape(image_match.group(1))
            src = html.escape(image_match.group(2).strip(), quote=True)
            out.append(f'<img src="{src}" alt="{alt}" style="{STYLE_IMG}" />')
            continue

        heading = re.match(r"^(#{1,3})\s+(.+)$", line)
        if heading:
            flush_paragraph()
            flush_list()
            flush_table()
            level = len(heading.group(1))
            text = render_inline(heading.group(2).strip())
            if level == 1:
                out.append(f'<h2 style="{STYLE_H2}">{text}</h2>')
            elif level == 2:
                out.append(f'<h2 style="{STYLE_H2}">{text}</h2>')
            else:
                out.append(f'<h3 style="{STYLE_H3}">{text}</h3>')
            continue

        quote = re.match(r"^>\s?(.+)$", line)
        if quote:
            flush_paragraph()
            flush_list()
            flush_table()
            out.append(f'<blockquote style="{STYLE_QUOTE}">{render_inline(quote.group(1).strip())}</blockquote>')
            continue

        bullet = re.match(r"^\s*[-*]\s+(.+)$", line)
        if bullet:
            flush_paragraph()
            add_list_item("ul", bullet.group(1).strip())
            continue

        ordered = re.match(r"^\s*\d+[\.)]\s+(.+)$", line)
        if ordered:
            flush_paragraph()
            add_list_item("ol", ordered.group(1).strip())
            continue

        paragraph.append(line)

    flush_paragraph()
    flush_list()
    flush_table()
    if in_code:
        code = html.escape("\n".join(code_lines))
        out.append(f'<pre style="{STYLE_PRE}"><code>{code}</code></pre>')
    out.append("</section>")
    return "\n".join(out)


def assert_safe_html(rendered: str) -> None:
    blocked = [
        r"<\s*script\b",
        r"<\s*style\b",
        r"<\s*iframe\b",
        r"<\s*object\b",
        r"<\s*embed\b",
        r"<\s*form\b",
        r"\son[a-z]+\s*=",
    ]
    for pattern in blocked:
        if re.search(pattern, rendered, flags=re.IGNORECASE):
            raise WeChatError(f"Unsafe HTML pattern detected: {pattern}")


def build_article(
    title: str,
    digest: str,
    content_html: str,
    thumb_media_id: str,
    author: str | None,
    content_source_url: str | None,
    open_comment: bool,
    fans_only_comment: bool,
) -> dict:
    if not title.strip():
        raise WeChatError("Title is required.")
    if len(digest) > 120:
        raise WeChatError("Digest must be 120 characters or fewer.")
    if not thumb_media_id:
        raise WeChatError("thumb_media_id is required. Provide --cover or --thumb-media-id.")
    article = {
        "title": title,
        "author": author or os.environ.get("WECHAT_MP_AUTHOR") or os.environ.get("WECHAT_AUTHOR") or "",
        "digest": digest,
        "content": content_html,
        "thumb_media_id": thumb_media_id,
        "need_open_comment": 1 if open_comment else 0,
        "only_fans_can_comment": 1 if fans_only_comment else 0,
    }
    if content_source_url:
        article["content_source_url"] = content_source_url
    return article


def print_json(payload: dict) -> None:
    print(json.dumps(payload, ensure_ascii=False, indent=2))


def command_render(args: argparse.Namespace) -> int:
    markdown = read_text(Path(args.input))
    rendered = render_markdown(markdown)
    assert_safe_html(rendered)
    if args.output:
        write_text(Path(args.output), rendered)
    else:
        print(rendered)
    return 0


def command_create_draft(args: argparse.Namespace) -> int:
    input_path = Path(args.input)
    markdown = read_text(input_path)
    access_token = None
    if args.upload_inline_images or args.cover:
        access_token = get_access_token(get_credentials(args))
    if args.upload_inline_images:
        markdown = upload_markdown_images(markdown, input_path.parent, access_token or "")
    rendered = render_markdown(markdown)
    assert_safe_html(rendered)

    thumb_media_id = args.thumb_media_id
    if args.cover:
        thumb_media_id = upload_cover_thumb(access_token or get_access_token(get_credentials(args)), Path(args.cover))

    article = build_article(
        title=args.title,
        digest=args.digest,
        content_html=rendered,
        thumb_media_id=thumb_media_id,
        author=args.author,
        content_source_url=args.content_source_url,
        open_comment=not args.close_comment,
        fans_only_comment=args.fans_only_comment,
    )
    payload = {"articles": [article]}

    if args.dry_run:
        if args.output:
            write_text(Path(args.output), json.dumps(payload, ensure_ascii=False, indent=2))
        else:
            print_json(payload)
        return 0

    token = access_token or get_access_token(get_credentials(args))
    media_id = add_draft(token, article)
    print_json({"ok": True, "draft_media_id": media_id, "title": args.title, "inspect_url": "https://mp.weixin.qq.com"})
    return 0


def command_get_draft(args: argparse.Namespace) -> int:
    token = get_access_token(get_credentials(args))
    print_json(get_draft(token, args.media_id))
    return 0


def command_publish(args: argparse.Namespace) -> int:
    token = get_access_token(get_credentials(args))
    print_json(publish_draft(token, args.media_id, args.confirm_publish))
    return 0


def command_publish_status(args: argparse.Namespace) -> int:
    token = get_access_token(get_credentials(args))
    print_json(publish_status(token, args.publish_id))
    return 0


def command_self_test(_: argparse.Namespace) -> int:
    sample = """# 标题会降级为正文小标题

第一段包含 **重点** 和 `code`。

> 这是引用。

- 要点一
- 要点二

1. 第一步
2. 第二步

| 项目 | 说明 |
|---|---|
| 风格 | 极简知识科普风 |

![示意图](https://mmbiz.qpic.cn/test.png)

<script>alert('x')</script>
"""
    rendered = render_markdown(sample)
    assert_safe_html(rendered)
    if "<script>" in rendered.lower():
        raise AssertionError("script tag was not escaped")
    if "<ol" not in rendered or "<table" not in rendered:
        raise AssertionError("ordered list or table was not rendered")
    article = build_article(
        title="测试标题",
        digest="这是一段摘要",
        content_html=rendered,
        thumb_media_id="THUMB_MEDIA_ID",
        author="作者",
        content_source_url=None,
        open_comment=True,
        fans_only_comment=False,
    )
    encoded = json.dumps({"articles": [article]}, ensure_ascii=False)
    if "测试标题" not in encoded or "\\u6d4b" in encoded:
        raise AssertionError("JSON encoding did not preserve Chinese characters")
    with tempfile.TemporaryDirectory() as tmp:
        input_path = Path(tmp) / "article.md"
        output_path = Path(tmp) / "article.html"
        input_path.write_text(sample, encoding="utf-8")
        rendered_from_file = render_markdown(input_path.read_text(encoding="utf-8"))
        output_path.write_text(rendered_from_file, encoding="utf-8")
        if not output_path.read_text(encoding="utf-8").startswith("<section"):
            raise AssertionError("render output missing root section")
    print_json({"ok": True, "tests": ["render", "safety", "payload", "utf8", "ordered_list", "table"]})
    return 0


def add_credential_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--appid", help="WeChat Official Account AppID. Prefer process-scoped use.")
    parser.add_argument("--secret", help="WeChat Official Account AppSecret. Do not store in files.")
    parser.add_argument("--access-token", help="Existing access token, if already available.")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="WeChat Official Account draft helper")
    sub = parser.add_subparsers(dest="command", required=True)

    render = sub.add_parser("render", help="Render Markdown to WeChat-safe HTML")
    render.add_argument("--input", required=True, help="Input Markdown path")
    render.add_argument("--output", help="Output HTML path")
    render.set_defaults(func=command_render)

    create = sub.add_parser("create-draft", help="Create or dry-run a WeChat MP draft")
    add_credential_args(create)
    create.add_argument("--input", required=True, help="Input Markdown path")
    create.add_argument("--title", required=True, help="Article title")
    create.add_argument("--digest", required=True, help="Article digest, <=120 chars")
    create.add_argument("--cover", help="Local cover image path to upload as permanent thumb material")
    create.add_argument("--thumb-media-id", help="Existing permanent thumb media_id")
    create.add_argument("--author", help="Article author")
    create.add_argument("--content-source-url", help="Original/source URL")
    create.add_argument("--upload-inline-images", action="store_true", help="Upload local body images and replace Markdown URLs")
    create.add_argument("--close-comment", action="store_true", help="Disable comments")
    create.add_argument("--fans-only-comment", action="store_true", help="Allow comments from followers only")
    create.add_argument("--dry-run", action="store_true", help="Write payload without calling WeChat draft API")
    create.add_argument("--output", help="Dry-run payload output path")
    create.set_defaults(func=command_create_draft)

    draft = sub.add_parser("get-draft", help="Fetch a draft by media_id")
    add_credential_args(draft)
    draft.add_argument("--media-id", required=True)
    draft.set_defaults(func=command_get_draft)

    publish = sub.add_parser("publish", help="Protected publish call")
    add_credential_args(publish)
    publish.add_argument("--media-id", required=True)
    publish.add_argument("--confirm-publish", required=True)
    publish.set_defaults(func=command_publish)

    status = sub.add_parser("publish-status", help="Fetch publish status by publish_id")
    add_credential_args(status)
    status.add_argument("--publish-id", required=True)
    status.set_defaults(func=command_publish_status)

    self_test = sub.add_parser("self-test", help="Run offline self-tests")
    self_test.set_defaults(func=command_self_test)

    return parser


def main(argv: Iterable[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except (WeChatError, OSError, ValueError) as exc:
        print(redact(f"Error: {exc}"), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
