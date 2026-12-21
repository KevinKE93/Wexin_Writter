# Weixin_Writer

用 Codex 把选题、提纲或初稿写成微信公众号文章。在本地预览手机上的排版效果，一键复制正文，或把定稿存入微信草稿箱。

**写作和本地预览无需公众号凭据。** 创建草稿前，Skill 会请你确认标题、摘要、正文和配图。正式发布需要你看过草稿后另行明确确认。

[安装](#安装) · [写第一篇文章](#写第一篇文章) · [个人配置](#个人配置) · [命令行用法](#命令行用法) · [参与维护](#参与维护) · [English](#english)

## 安装

在装有 Codex 和 Python 3 的电脑上，从默认分支 `master` 安装。仓库名是 `Wexin_Writter`，安装目录和调用名是 `Weixin_Writer`。

```bash
python3 "${CODEX_HOME:-$HOME/.codex}/skills/.system/skill-installer/scripts/install-skill-from-github.py" \
  --repo KevinKE93/Wexin_Writter \
  --ref master \
  --path . \
  --name Weixin_Writer
```

安装后重启 Codex。安装脚本不会覆盖已有目录。如果需要升级，先将旧安装目录移到 Skills 目录之外留作备份，重新安装后再恢复[个人配置](#个人配置)。

## 写第一篇文章

在 Codex 中输入以下示例，或换成自己的素材和读者。

```text
用 $Weixin_Writer 写一篇给刚开始使用 Git 的同事看的公众号教程。
从“提交前发现暂存区里混入了个人配置文件”这个场景开始，
演示怎么用 git diff --cached 检查改动，以及怎么取消暂存并保留本地文件。
控制在 1000 字以内，给我 Markdown 和手机预览，先别上传。
```

写完整稿时，Skill 会提供 3–8 个标题并推荐其中一个，说明排版风格和选用理由，给出封面与正文配图方案，附上检查清单。摘要用来补充标题信息，建议写 45–75 字，少于 120 字。

| 文件 | 怎么用 |
| --- | --- |
| `article.md` | 修改正文，保留可继续编辑的 Markdown 源稿 |
| `预览.html` | 切换 390px 和 680px 宽度，检查表格、图片和代码换行，一键复制正文 |
| `公众号排版.html` | 查看可用于微信正文的内联样式 HTML，里面没有预览按钮和脚本 |

如果要通过接口创建草稿，请把定稿改动写回 Markdown。脚本会重新渲染源稿，单独修改预览页不会改变提交给微信的内容。

### 选择排版风格

你指定的风格优先，其次是账号或栏目的默认设置。都没有指定时，Skill 根据内容选择。可以先看[六种风格总览图](article_layout/images/00_微信公众号文章排版风格地图.png)。

| 文章类型 | 排版规范 |
| --- | --- |
| 科普、方法论、专业解读 | [极简知识科普风](article_layout/markdown规范/极简知识科普风.md) |
| 行业分析、人物报道、深度评论 | [商业媒体深度风](article_layout/markdown规范/商业媒体深度风.md) |
| 故事、观点、情感共鸣 | [情绪故事治愈风](article_layout/markdown规范/情绪故事治愈风.md) |
| 教程、运营、职场、技能分享 | [教程干货效率风](article_layout/markdown规范/教程干货效率风.md) |
| 活动推文、上新、宣传物料 | [品牌营销活动风](article_layout/markdown规范/品牌营销活动风.md) |
| 商业复盘、报告摘要、趋势洞察 | [财经专业报告风](article_layout/markdown规范/财经专业报告风.md) |

## 个人配置

没有配置文件也能写稿。想复用公众号定位、读者、栏目、口吻或署名时，在本机复制[空白模板](references/profile.example.md)。

```bash
skill_dir="${CODEX_HOME:-$HOME/.codex}/skills/Weixin_Writer"
cp -n "$skill_dir/references/profile.example.md" "$skill_dir/references/profile.md"
```

只编辑 `references/profile.md`。`cp -n` 会保留已有文件。多人维护时，每个人各用一份本地配置，Git 默认忽略它。单篇文章的明确要求优先于配置里的默认值。

从早期版本升级前，先在仓库外备份填过的 `profile.md`，升级后再放回原路径。如果它已经进入本地提交，推送前还要检查提交历史。`.gitignore` 只对未跟踪的文件生效。

## 命令行用法

下面的脚本只依赖 Python 标准库。请在存放 `article.md` 的文章目录里运行。如果直接使用 Git 仓库，把 `skill_dir` 设为仓库根目录。

### 在本地检查正文和草稿数据

```bash
skill_dir="${CODEX_HOME:-$HOME/.codex}/skills/Weixin_Writer"
python3 "$skill_dir/scripts/wechat_mp.py" render \
  --input article.md \
  --output 公众号排版.html

python3 "$skill_dir/scripts/wechat_mp.py" create-draft \
  --input article.md \
  --title "提交前，先看一眼 Git 暂存区" \
  --digest "用两条 Git 命令看清本次会提交哪些改动，再把误加的个人配置移出暂存区，保留本地文件和其他已暂存的改动。" \
  --thumb-media-id LOCAL_PREVIEW \
  --dry-run \
  --output draft_payload.json
```

`render` 只生成正文 HTML。带宽度切换和复制按钮的 `预览.html` 由 Skill 另行生成。打开 `draft_payload.json` 可以检查标题、摘要和正文，`LOCAL_PREVIEW` 是离线占位值。

**需要完全离线时，按上面的组合运行。** `--dry-run` 只跳过创建草稿。加上 `--cover` 或 `--upload-inline-images` 仍可能联网并上传素材。

### 保存到微信草稿箱

请通过当前进程的环境变量提供凭据。不要把凭据写进个人配置、文章、仓库或 Shell 启动文件。

| 环境变量 | 用途 |
| --- | --- |
| `WECHAT_MP_APPID` 和 `WECHAT_MP_SECRET` | 由脚本获取访问令牌 |
| `WECHAT_MP_ACCESS_TOKEN` | 已有有效访问令牌时，可直接使用它 |
| `WECHAT_MP_AUTHOR` | 可选，设置默认署名 |

确认稿件后，可以让 Codex 执行“把这篇定稿存入微信草稿箱”。如果手动执行，下面的命令会**上传素材并创建真实草稿**。请先准备好 `cover.png`，并替换标题和摘要。

```bash
skill_dir="${CODEX_HOME:-$HOME/.codex}/skills/Weixin_Writer"
python3 "$skill_dir/scripts/wechat_mp.py" create-draft \
  --input article.md \
  --title "提交前，先看一眼 Git 暂存区" \
  --digest "用两条 Git 命令看清本次会提交哪些改动，再把误加的个人配置移出暂存区，保留本地文件和其他已暂存的改动。" \
  --cover cover.png \
  --upload-inline-images
```

- 已有永久封面素材时，用 `--thumb-media-id` 和真实素材 ID 替换 `--cover cover.png`。
- `--upload-inline-images` 会上传 Markdown 引用的本地图片，保留 HTTP(S) 链接。第三方图片请先保存到本地并更新引用。
- 成功后脚本返回 `media_id`。到[微信公众平台](https://mp.weixin.qq.com/)检查草稿。遇到 `40164` 时，核对出口 IP 白名单。其他错误见[微信接口说明](references/wechat-api.md)。

“推送”“更新”只表示准备或保存草稿。你看过草稿并明确要求发布后，Skill 还会在同一轮对话中请你确认。发布命令和确认参数见 [SKILL.md](SKILL.md#publishing-boundary)。

## 参与维护

`master` 是默认分支。已有的 `dev` 分支保留，旧的本地仓库不会自动切换分支。

| 要改什么 | 文件 |
| --- | --- |
| 调用方式、工作步骤、发布确认 | [SKILL.md](SKILL.md) |
| 写作、事实核对、手机预览检查 | [文章工作流](references/article-workflow.md) |
| 排版规则和风格选择 | [共性原则](article_layout/markdown规范/共性原则.md)、[风格索引](article_layout/style_index.json) |
| 排版目录校验、微信接口与渲染 | [layout_catalog.py](scripts/layout_catalog.py)、[wechat_mp.py](scripts/wechat_mp.py) |

在仓库根目录运行以下本地检查。提交前再用 `git diff --cached` 确认没有个人配置、凭据或真实稿件。

```bash
python3 scripts/layout_catalog.py validate
python3 scripts/wechat_mp.py self-test
python3 -m py_compile scripts/layout_catalog.py scripts/wechat_mp.py
```

要查看全部风格，运行 `python3 scripts/layout_catalog.py list-styles`。要验证全新安装，可在[安装命令](#安装)末尾加上 `--dest "$(mktemp -d)"`，避免改动日常使用的 Skill。

## English

Weixin_Writer is a Codex skill for drafting and formatting WeChat Official Account articles. Use the [install command](#安装) to install from `master`, then restart Codex. You can write and preview articles without WeChat credentials.

```text
Use $Weixin_Writer to turn my notes into a tutorial for new Git users.
Give me the Markdown and a mobile preview. Keep everything local.
```

To save account preferences, follow the [optional profile setup](#个人配置). Edit only the local, Git-ignored `references/profile.md`. Back it up before upgrading an older installation.

Review the title, digest, article, and images before saving a draft. Publishing requires separate, explicit confirmation. For offline testing, use the [dry run](#在本地检查正文和草稿数据) exactly as shown. Upload flags can still send files to WeChat during a dry run.
