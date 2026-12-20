#!/usr/bin/env python3
"""Generate multi-language README files for an awesome-<model>-prompts repo.

One data file is the source of truth, a bot
rewrites README*.md on a schedule, only the top N items are shown, and every
item deep-links to Genspark with UTM params so traffic is measurable.
"""
import json
import sys
import urllib.parse
from datetime import datetime, timezone
from pathlib import Path

MAX_ITEMS = 120
FOLD_OVER = 1200

LANGS = {
    # code: (label, README path from repo root, prefix back to repo root)
    "en": ("English", "README.md", ""),
    "zh": ("简体中文", "docs/i18n/README.zh-CN.md", "../../"),
    "ja": ("日本語", "docs/i18n/README.ja.md", "../../"),
    "ko": ("한국어", "docs/i18n/README.ko.md", "../../"),
}

T = {
    "en": {
        "subtitle": "Real, copy-ready {model} prompts with the result next to each one. Every prompt opens in Genspark with one click.",
        "copyright": "All prompts are credited to their original authors and linked to the source post. If you own content here and want it removed, [open an issue]({issues}) and we will take it down promptly.",
        "gallery": "Open the full gallery on Genspark",
        "cmp_title": "README vs Genspark",
        "cmp": [("Browse", "Linear list", "Gallery with filters"), ("Run a prompt", "Copy and paste", "One click, prompt prefilled"), ("Edit / remix", "-", "Change one line and regenerate"), ("All prompts", "Top {n}", "All {total}+")],
        "what": "What is {model}?",
        "stats": "Statistics",
        "total": "Prompts in this repo",
        "updated": "Last updated",
        "featured": "Featured",
        "all": "All prompts",
        "toc": "Contents",
        "prompt": "Prompt",
        "result": "Result",
        "why": "Why it works",
        "author": "Author",
        "source": "Source",
        "try": "Try this prompt on Genspark",
        "demo": "Open the live demo",
        "watch": "Download the clip",
        "watch_gs": "Watch it on Genspark",
        "more": "{n} more prompts are not shown here because of GitHub's size limit.",
        "more_cta": "See every prompt on Genspark",
        "contrib": "Contribute",
        "star_cta": "If this list saves you time, a ⭐ helps other creators find it.",
        "more_libs": "More prompt libraries from Genspark",
        "license": "License",
        "footer": "This README is generated automatically from data/prompts.json",
        "no_prompt": "The author did not publish the full prompt. See the source post.",
        "tagline": "Copy-ready {model} prompts, each with its result. One click opens any of them in Genspark.",
        "nav_gallery": "Gallery",
        "nav_submit": "Submit a prompt",
        "license_body": "Repository content is released under [CC BY 4.0]({license}). Prompts and media belong to their original authors, credited on each item.",
        "contrib_body": "Found a great {model} result? [Submit it with the issue form]({submit}); approved prompts are added on the next update. See the [contributing guide]({guide}) for what we accept.",
    },
    "zh": {
        "subtitle": "真实可复制的 {model} 提示词，每条都附效果。点一下就能在 Genspark 里直接用。",
        "copyright": "所有提示词都注明原作者并附原帖链接。如果你是内容所有者并希望删除，请[提交 issue]({issues})，我们会尽快处理。",
        "gallery": "在 Genspark 打开完整图库",
        "cmp_title": "README 与 Genspark 对比",
        "cmp": [("浏览", "线性列表", "可筛选的图库"), ("运行提示词", "手动复制粘贴", "一键打开，提示词已填好"), ("修改 / 二创", "-", "改一句话重新生成"), ("全部提示词", "精选 {n} 条", "全部 {total}+ 条")],
        "what": "{model} 是什么？",
        "stats": "统计",
        "total": "本仓库提示词数",
        "updated": "最近更新",
        "featured": "精选",
        "all": "全部提示词",
        "toc": "目录",
        "prompt": "提示词",
        "result": "效果",
        "why": "好在哪",
        "author": "作者",
        "source": "原帖",
        "try": "在 Genspark 用这条提示词",
        "demo": "打开在线演示",
        "watch": "下载视频",
        "watch_gs": "在 Genspark 看",
        "more": "受 GitHub 篇幅限制，还有 {n} 条没有展示。",
        "more_cta": "去 Genspark 看全部提示词",
        "contrib": "参与贡献",
        "star_cta": "如果这份清单帮到了你，点个 ⭐ 让更多创作者看到它。",
        "more_libs": "Genspark 的更多提示词库",
        "license": "许可",
        "footer": "本 README 由 data/prompts.json 自动生成",
        "no_prompt": "作者没有公开完整提示词，请看原帖。",
        "tagline": "可直接复制的 {model} 提示词，每条都附效果，点一下就在 Genspark 里打开。",
        "nav_gallery": "图库",
        "nav_submit": "提交提示词",
        "license_body": "仓库内容以 [CC BY 4.0]({license}) 发布。提示词和视频归原作者所有，每条都已注明出处。",
        "contrib_body": "看到好的 {model} 作品？[用 issue 表单投稿]({submit})，审核通过后下次更新会自动加入。收录标准见[贡献指南]({guide})。",
    },
    "ja": {
        "subtitle": "そのまま使える {model} プロンプトを、生成結果つきで紹介します。どのプロンプトもワンクリックで Genspark で開けます。",
        "copyright": "すべてのプロンプトに原作者と元投稿のリンクを記載しています。削除をご希望の権利者の方は [issue を作成]({issues}) してください。速やかに対応します。",
        "gallery": "Genspark でギャラリーを開く",
        "cmp_title": "README と Genspark の違い",
        "cmp": [("閲覧", "リスト", "絞り込みできるギャラリー"), ("プロンプトを実行", "コピー＆ペースト", "ワンクリック、入力済み"), ("編集・アレンジ", "-", "一行変えて再生成"), ("プロンプト数", "上位 {n} 件", "全 {total}+ 件")],
        "what": "{model} とは？",
        "stats": "統計",
        "total": "このリポジトリのプロンプト数",
        "updated": "最終更新",
        "featured": "注目",
        "all": "すべてのプロンプト",
        "toc": "目次",
        "prompt": "プロンプト",
        "result": "結果",
        "why": "ここがいい",
        "author": "作者",
        "source": "元投稿",
        "try": "Genspark でこのプロンプトを試す",
        "demo": "デモを開く",
        "watch": "動画をダウンロード",
        "watch_gs": "Genspark で見る",
        "more": "GitHub の文字数制限のため、ほかに {n} 件は表示していません。",
        "more_cta": "Genspark ですべて見る",
        "contrib": "コントリビュート",
        "star_cta": "役に立ったら ⭐ をお願いします。ほかのクリエイターにも届きやすくなります。",
        "more_libs": "Genspark のほかのプロンプト集",
        "license": "ライセンス",
        "footer": "この README は data/prompts.json から自動生成されています",
        "no_prompt": "作者はプロンプト全文を公開していません。元投稿をご覧ください。",
        "tagline": "そのまま使える {model} プロンプトを生成結果つきで。ワンクリックで Genspark で開けます。",
        "nav_gallery": "ギャラリー",
        "nav_submit": "プロンプトを投稿",
        "license_body": "このリポジトリの内容は [CC BY 4.0]({license}) で公開しています。プロンプトと動画の権利は原作者にあり、各項目に出典を記載しています。",
        "contrib_body": "{model} のいい作品を見つけたら、[issue フォームから投稿]({submit}) してください。承認されると次回の更新で追加されます。掲載基準は[コントリビューションガイド]({guide})をご覧ください。",
    },
    "ko": {
        "subtitle": "바로 복사해 쓸 수 있는 {model} 프롬프트를 결과물과 함께 모았습니다. 모든 프롬프트는 클릭 한 번으로 Genspark에서 열립니다.",
        "copyright": "모든 프롬프트에는 원작자와 원본 게시물 링크를 표기했습니다. 삭제를 원하시는 권리자는 [issue를 남겨 주세요]({issues}). 바로 삭제하겠습니다.",
        "gallery": "Genspark에서 전체 갤러리 열기",
        "cmp_title": "README와 Genspark 비교",
        "cmp": [("둘러보기", "목록", "필터가 있는 갤러리"), ("프롬프트 실행", "복사해서 붙여넣기", "클릭 한 번, 자동 입력"), ("수정·리믹스", "-", "한 줄만 바꿔 다시 생성"), ("전체 프롬프트", "상위 {n}개", "전체 {total}+개")],
        "what": "{model}란?",
        "stats": "통계",
        "total": "이 저장소의 프롬프트 수",
        "updated": "마지막 업데이트",
        "featured": "추천",
        "all": "전체 프롬프트",
        "toc": "목차",
        "prompt": "프롬프트",
        "result": "결과",
        "why": "좋은 점",
        "author": "작성자",
        "source": "원본 게시물",
        "try": "Genspark에서 이 프롬프트 사용하기",
        "demo": "데모 열기",
        "watch": "영상 다운로드",
        "watch_gs": "Genspark에서 보기",
        "more": "GitHub 용량 제한 때문에 {n}개는 여기 표시하지 않았습니다.",
        "more_cta": "Genspark에서 전체 보기",
        "contrib": "기여하기",
        "star_cta": "도움이 되었다면 ⭐ 를 눌러 주세요. 더 많은 크리에이터가 이 목록을 찾을 수 있습니다.",
        "more_libs": "Genspark의 다른 프롬프트 모음",
        "license": "라이선스",
        "footer": "이 README는 data/prompts.json에서 자동 생성됩니다",
        "no_prompt": "작성자가 전체 프롬프트를 공개하지 않았습니다. 원본 게시물을 확인하세요.",
        "tagline": "바로 복사해 쓰는 {model} 프롬프트와 결과물. 클릭 한 번으로 Genspark에서 열립니다.",
        "nav_gallery": "갤러리",
        "nav_submit": "프롬프트 제출",
        "license_body": "이 저장소의 콘텐츠는 [CC BY 4.0]({license})로 공개됩니다. 프롬프트와 영상의 권리는 원작자에게 있으며 항목마다 출처를 표기했습니다.",
        "contrib_body": "좋은 {model} 작품을 찾았다면 [issue 양식으로 제출해 주세요]({submit}). 승인되면 다음 업데이트 때 추가됩니다. 수록 기준은 [기여 가이드]({guide})를 참고하세요.",
    },
}


def utm(cfg: dict, content: str) -> dict:
    return {
        "utm_source": "github",
        "utm_medium": "awesome",
        "utm_campaign": cfg["repo"],
        "utm_content": content,
    }


def deep_link(cfg: dict, item: dict, lang: str) -> str:
    """One item on the Genspark prompt gallery page: ?id= opens it (result,
    full prompt, Generate). Only a short id rides the URL, never the prompt."""
    params = {"id": item["id"], **utm(cfg, item["id"])}
    return cfg["link_base"] + "?" + urllib.parse.urlencode(params)


def gallery_link(cfg: dict, lang: str) -> str:
    """The whole gallery page on Genspark."""
    return cfg["link_base"] + "?" + urllib.parse.urlencode(utm(cfg, "gallery"))


def rel(prefix: str, path: str) -> str:
    """Repo-relative asset or file path as seen from a README at `prefix` depth."""
    if path.startswith("http"):
        return path
    return prefix + path


def render_item(cfg: dict, item: dict, no: int, lang: str, prefix: str) -> str:
    t = T[lang]
    out = [f"### No. {no}: {item['title']}", ""]
    badges = [f"![{item['category']}](https://img.shields.io/badge/-{shield(item['category'])}-blue)"]
    out += [" ".join(badges), ""]
    media = item.get("local_poster") or item.get("thumbnail_url")
    target = item.get("video_url") or item.get("demo_url") or item["source_url"]
    out.append(f"#### {t['result']}")
    if media:
        out.append(f'<a href="{target}"><img src="{rel(prefix, media)}" width="640"></a>')
        out.append("")
    links = []
    if item.get("video_url"):
        links.append(f"[{t['watch']}]({item['video_url']})")
        links.append(f"[{t['watch_gs']}]({deep_link(cfg, item, lang)})")
    if item.get("demo_url"):
        links.append(f"[{t['demo']}]({item['demo_url']})")
    if links:
        out += [" · ".join(links), ""]
    out.append(f"#### {t['prompt']}")
    if item.get("prompt") and len(item["prompt"]) > FOLD_OVER:
        summary = item["prompt"].strip()[:280].replace("<", "&lt;")
        out += [f"<details><summary>{summary} ...</summary>", "", "```text", item["prompt"].strip(), "```", "", "</details>"]
    elif item.get("prompt"):
        out += ["```text", item["prompt"].strip(), "```"]
    else:
        out.append(f"_{t['no_prompt']}_")
    out.append("")
    if item.get("why"):
        out += [f"**{t['why']}:** {item['why']}", ""]
    meta = []
    if item.get("author"):
        handle = item["author"].lstrip("@")
        if "/" in handle:
            meta.append(f"**{t['author']}:** {item['author']}")
        else:
            meta.append(f"**{t['author']}:** [@{handle}](https://x.com/{handle})")
    meta.append(f"**{t['source']}:** [{t['source']}]({item['source_url']})")
    out += [" | ".join(meta), ""]
    out += [f"**[{t['try']} →]({deep_link(cfg, item, lang)})**", "", "---", ""]
    return "\n".join(out)


def shield(text: str) -> str:
    """shields.io static-badge escaping: dashes and underscores are doubled."""
    return urllib.parse.quote(text.replace("-", "--").replace("_", "__"))


def anchor(text: str) -> str:
    """GitHub heading anchor for a plain heading."""
    keep = [c for c in text.lower() if c.isalnum() or c in " -" or ord(c) > 127]
    return "#" + "".join(keep).strip().replace(" ", "-")


def render(cfg: dict, items: list, lang: str) -> str:
    t = T[lang]
    prefix = LANGS[lang][2]
    model = cfg["model"]
    slug = f"{cfg['org']}/{cfg['repo']}"
    total = len(items)
    shown = items[:MAX_ITEMS]
    featured = [i for i in shown if i.get("featured")]
    regular = [i for i in shown if not i.get("featured")]
    issues = f"https://github.com/{slug}/issues/new"
    submit = issues + "?template=submit-prompt.yml"
    gallery = gallery_link(cfg, lang)

    badges = [
        f'<a href="{rel(prefix, "LICENSE")}"><img src="https://img.shields.io/badge/license-CC%20BY%204.0-blue" alt="License: CC BY 4.0"></a>',
        f'<img src="https://img.shields.io/badge/prompts-{total}-orange" alt="Prompts">',
    ]
    badges += [
        f'<a href="https://github.com/{slug}/stargazers"><img src="https://img.shields.io/github/stars/{slug}?style=flat" alt="GitHub stars"></a>',
        '<a href="https://x.com/genspark_ai"><img src="https://img.shields.io/badge/follow-%40genspark__ai-000000?logo=x&logoColor=white" alt="Follow @genspark_ai on X"></a>',
    ]
    lines = [
        '<p align="center">',
        f'  <a href="{gallery}"><img src="{rel(prefix, cfg["hero"])}" alt="Awesome {model} Prompts" width="100%"></a>',
        "</p>",
        "",
        f'<h1 align="center">Awesome {model} Prompts</h1>',
        "",
        f'<p align="center"><b>{t["tagline"].format(model=model)}</b></p>',
        "",
        '<p align="center">',
        *[f"  {b}" for b in badges],
        "</p>",
        "",
    ]
    langs = []
    for code, (name, fname, _) in LANGS.items():
        if code == lang:
            langs.append(f"<b>{name}</b>")
        else:
            langs.append(f'<a href="{prefix}{fname}">{name}</a>')
    lines += ['<p align="center">', "  " + " · ".join(langs), "</p>", ""]
    nav = [
        f'<a href="{gallery}">{t["nav_gallery"]}</a>',
        f'<a href="{anchor(t["featured"])}">{t["featured"]}</a>' if featured else "",
        f'<a href="{anchor(t["all"])}">{t["all"]}</a>',
        f'<a href="{submit}">{t["nav_submit"]}</a>',
        f'<a href="{rel(prefix, "CONTRIBUTING.md")}">{t["contrib"]}</a>',
    ]
    lines += ['<p align="center">', "  " + " · ".join(n for n in nav if n), "</p>", ""]
    lines += [f'<p align="center"><a href="https://github.com/{slug}">{t["star_cta"]}</a></p>', ""]
    lines += [f"> {t['copyright'].format(issues=issues)}", ""]

    lines += [f"## {t['cmp_title']}", "", f"**[{t['gallery']} →]({gallery})**", ""]
    lines += ["| | GitHub README | Genspark |", "|---|---|---|"]
    for a, b, c in t["cmp"]:
        lines.append(f"| {a} | {b.format(n=MAX_ITEMS)} | {c.format(total=total)} |")
    lines += ["", f"## {t['what'].format(model=model)}", ""]
    lines += [f"- {b}" for b in cfg["about"][lang]]
    updated = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines += ["", f"## {t['stats']}", "", "| | |", "|---|---|", f"| {t['total']} | **{total}** |", f"| {t['updated']} | {updated} |", ""]
    no = 1
    if featured:
        lines += [f"## {t['featured']}", ""]
        for it in featured:
            lines.append(render_item(cfg, it, no, lang, prefix))
            no += 1
    lines += [f"## {t['all']}", ""]
    for it in regular:
        lines.append(render_item(cfg, it, no, lang, prefix))
        no += 1
    if total > MAX_ITEMS:
        lines += [f"### {t['more'].format(n=total - MAX_ITEMS)}", "", f"**[{t['more_cta']} →]({gallery})**", ""]
    siblings = cfg.get("siblings", [])
    if siblings:
        lines += [f"## {t['more_libs']}", ""]
        lines += [f"- [{s['name']}](https://github.com/{s['repo']}): {s['about'][lang]}" for s in siblings]
        lines += [""]
    lines += [f"## {t['contrib']}", "", t["contrib_body"].format(model=model, submit=submit, guide=rel(prefix, "CONTRIBUTING.md")), ""]
    lines += [f"## {t['license']}", "", t["license_body"].format(license=rel(prefix, "LICENSE")), ""]
    lines += ["---", "", f'<p align="center"><sub>{t["footer"]} · <a href="https://www.genspark.ai">Genspark</a> · <a href="https://x.com/genspark_ai">@genspark_ai</a></sub></p>', ""]
    return "\n".join(lines)


def main() -> None:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    cfg = json.loads((root / "data" / "config.json").read_text())
    items = json.loads((root / "data" / "prompts.json").read_text())
    items.sort(key=lambda i: (not i.get("featured"), not i.get("generated_by_genspark")))
    for code, (_, fname, _) in LANGS.items():
        path = root / fname
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(render(cfg, items, code))
    print(f"wrote {len(LANGS)} READMEs for {len(items)} items")


if __name__ == "__main__":
    main()
