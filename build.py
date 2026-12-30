#!/usr/bin/env python3
"""Build life: photo gallery + stacked essays."""

from __future__ import annotations

import html
import json
import re
import shutil
from dataclasses import dataclass
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PHOTOS = ROOT / "photos"
MANIFEST = PHOTOS / "manifest.json"
WEB = PHOTOS / "web"
ESSAYS = ROOT / "essays"
PAGE = ROOT / "page.md"
STATIC = ROOT / "static"
DIST = ROOT / "dist"

SITE_TITLE = "life"
HOME_URL = "/"
BASE = "/life"


@dataclass
class PageCopy:
    title: str
    lead: str
    photos_label: str
    essays_label: str
    essays_lead: str


def load_page_copy() -> PageCopy:
    defaults = PageCopy(
        title="life",
        lead="",
        photos_label="Photography",
        essays_label="Essays",
        essays_lead="",
    )
    if not PAGE.is_file():
        return defaults
    meta, _body = parse_front_matter(PAGE.read_text(encoding="utf-8"))
    return PageCopy(
        title=meta.get("title") or defaults.title,
        lead=meta.get("lead") or defaults.lead,
        photos_label=meta.get("photos_label") or defaults.photos_label,
        essays_label=meta.get("essays_label") or defaults.essays_label,
        essays_lead=meta.get("essays_lead") or defaults.essays_lead,
    )


@dataclass
class Photo:
    id: str
    src: str
    title: str
    place: str
    date: str
    alt: str
    w: int
    h: int


@dataclass
class Essay:
    slug: str
    date: str
    title: str
    place: str
    body_html: str


def parse_front_matter(text: str) -> tuple[dict, str]:
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    if end < 0:
        return {}, text
    raw = text[3:end].strip()
    body = text[end + 4 :].lstrip("\n")
    meta: dict = {}
    for line in raw.splitlines():
        if ":" not in line:
            continue
        key, val = line.split(":", 1)
        meta[key.strip()] = val.strip().strip('"').strip("'")
    return meta, body


def md_inline(text: str) -> str:
    text = html.escape(text)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", text)
    text = re.sub(
        r"\[([^\]]+)\]\((https?://[^)\s]+)\)",
        lambda m: (
            f'<a href="{html.escape(m.group(2), quote=True)}" '
            f'rel="noopener noreferrer">{m.group(1)}</a>'
        ),
        text,
    )
    return text


def md_to_html(text: str) -> str:
    blocks: list[str] = []
    para: list[str] = []

    def flush() -> None:
        nonlocal para
        if not para:
            return
        blocks.append("<p>" + "<br />".join(md_inline(x) for x in para) + "</p>")
        para = []

    for raw in text.splitlines():
        line = raw.rstrip()
        if not line.strip():
            flush()
            continue
        if line.startswith("## "):
            flush()
            blocks.append(f"<h2>{md_inline(line[3:].strip())}</h2>")
            continue
        if line.startswith("# "):
            flush()
            blocks.append(f"<h1>{md_inline(line[2:].strip())}</h1>")
            continue
        if line.startswith("- "):
            flush()
            items = [line]
            continue
        para.append(line)
    flush()
    return "\n".join(blocks)


def load_photos() -> list[Photo]:
    if not MANIFEST.is_file():
        return []
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    out: list[Photo] = []
    for item in data.get("photos") or []:
        src = item.get("src") or ""
        if not src:
            continue
        out.append(
            Photo(
                id=str(item.get("id") or Path(src).stem),
                src=src,
                title=str(item.get("title") or ""),
                place=str(item.get("place") or ""),
                date=str(item.get("date") or ""),
                alt=str(item.get("alt") or item.get("title") or ""),
                w=int(item.get("w") or 1600),
                h=int(item.get("h") or 1200),
            )
        )
    out.sort(key=lambda p: (p.date, p.id), reverse=True)
    return out


def load_essays() -> list[Essay]:
    essays: list[Essay] = []
    if not ESSAYS.is_dir():
        return essays
    for path in sorted(ESSAYS.glob("*.md")):
        meta, body = parse_front_matter(path.read_text(encoding="utf-8"))
        title = meta.get("title") or path.stem
        lines = body.splitlines()
        if lines and lines[0].startswith("# "):
            body = "\n".join(lines[1:]).lstrip("\n")
        essays.append(
            Essay(
                slug=path.stem,
                date=meta.get("date") or date.today().isoformat(),
                title=title,
                place=meta.get("place") or "",
                body_html=md_to_html(body),
            )
        )
    essays.sort(key=lambda e: (e.date, e.slug), reverse=True)
    return essays


def nav_html(active: str) -> str:
    def cls(name: str) -> str:
        return ' class="is-active"' if active == name else ""

    return f"""<nav class="nav__links" aria-label="primary">
        <a{cls("product")} href="/product/">product</a>
        <a{cls("research")} href="/research/">research</a>
        <div class="nav-book">
          <a class="nav-book__trigger" href="/book/" aria-haspopup="true" aria-expanded="false">book</a>
          <div class="nav-book__panel" role="menu" aria-label="书架">
            <a class="nav-book__all" role="menuitem" href="/book/">全部书架</a>
            <p class="nav-book__group">现代大模型</p>
            <a role="menuitem" href="/book/llm/01-architecture/">第一册 · 现代大模型架构</a>
            <span class="nav-book__soon">第二册 · 训练与推理系统</span>
            <a role="menuitem" href="/book/llm/03-post-training/">第三册 · 后训练与智能体</a>
            <p class="nav-book__group">现代视觉模型</p>
            <a role="menuitem" href="/book/vision/01-perception/">第一册 · 现代视觉算法</a>
            <a role="menuitem" href="/book/vision/02-vlm/">第二册 · 视觉语言建模</a>
            <a role="menuitem" href="/book/vision/03-generation/">第三册 · 视觉生成</a>
          </div>
        </div>
        <a{cls("life")} href="{BASE}/">life</a>
        <a{cls("idea")} href="/idea/">idea</a>
      </nav>"""


def shell(title: str, body: str, active: str = "life") -> str:
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{html.escape(title)}</title>
  <link rel="icon" href="/assets/favicon.png" type="image/png" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@400;500&family=Noto+Serif+SC:wght@400;600&family=ZCOOL+XiaoWei&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="{BASE}/css/life.css" />
</head>
<body>
  <header class="nav">
    <div class="wrap nav__inner">
      <a class="nav__brand" href="{HOME_URL}" aria-label="shippingwang">
        <img class="nav__mark" src="/assets/favicon.png" alt="" width="28" height="28" />
        <span class="nav__brand-text">shippingwang</span>
      </a>
      {nav_html(active)}
    </div>
  </header>
  {body}
  <footer class="foot">
    <div class="wrap foot__inner">
      <span>shippingwang / life</span>
      <a href="{HOME_URL}">home</a>
    </div>
  </footer>
  <script src="{BASE}/js/life.js" defer></script>
</body>
</html>
"""


def render_photos(photos: list[Photo], page: PageCopy) -> str:
    label = html.escape(page.photos_label)
    if not photos:
        return f"""<section class="photos" aria-label="photography">
  <div class="sec-head">
    <h2 class="sec-head__title">{label}</h2>
    <p class="sec-head__lead">图库还空着。把压缩后的照片放进 photos/web，并写入 photos/manifest.json。</p>
  </div>
  <p class="photos__empty">暂无作品</p>
</section>"""

    cells = []
    for p in photos:
        src = html.escape(f"{BASE}/photos/{p.src}", quote=True)
        cells.append(
            f"""<button class="photo" type="button"
  data-src="{src}"
  data-title="{html.escape(p.title, quote=True)}"
  data-place="{html.escape(p.place, quote=True)}"
  data-date="{html.escape(p.date, quote=True)}"
  aria-label="{html.escape(p.title or p.alt or 'photo', quote=True)}">
  <img src="{src}" alt="{html.escape(p.alt)}" width="{p.w}" height="{p.h}" loading="lazy" />
</button>"""
        )
    return f"""<section class="photos" aria-label="photography">
  <div class="sec-head">
    <h2 class="sec-head__title">{label}</h2>
    <p class="sec-head__lead">{len(photos)} frames</p>
  </div>
  <div class="photos__grid">{"".join(cells)}</div>
</section>
<div class="lightbox" hidden>
  <button class="lightbox__close" type="button" aria-label="关闭">×</button>
  <img class="lightbox__img" alt="" />
  <p class="lightbox__cap"></p>
</div>"""


def render_essays(essays: list[Essay], page: PageCopy) -> str:
    label = html.escape(page.essays_label)
    lead = html.escape(page.essays_lead) if page.essays_lead else ""
    lead_html = f'\n    <p class="sec-head__lead">{lead}</p>' if lead else ""
    if not essays:
        return f"""<section class="essays" aria-label="essays">
  <div class="sec-head">
    <h2 class="sec-head__title">{label}</h2>
  </div>
  <p class="essays__empty">还没有文章。</p>
</section>"""

    rows = []
    for e in essays:
        place = html.escape(e.place) if e.place and e.place != "—" else ""
        meta = html.escape(e.date) + (f" · {place}" if place else "")
        rows.append(
            f"""<li class="essay" data-slug="{html.escape(e.slug)}">
  <button class="essay__row" type="button" aria-expanded="false">
    <span class="essay__title">{html.escape(e.title)}</span>
    <span class="essay__meta">{meta}</span>
  </button>
  <div class="essay__panel">
    <article class="essay__body">{e.body_html}</article>
  </div>
</li>"""
        )
    return f"""<section class="essays" aria-label="essays">
  <div class="sec-head">
    <h2 class="sec-head__title">{label}</h2>{lead_html}
  </div>
  <ul class="essays__list">{"".join(rows)}</ul>
</section>"""


def render_index(photos: list[Photo], essays: list[Essay], page: PageCopy) -> str:
    lead = html.escape(page.lead) if page.lead else ""
    lead_html = f'\n      <p class="page-head__lead">{lead}</p>' if lead else ""
    body = f"""
  <main class="page wrap">
    <header class="page-head">
      <h1 class="page-head__title">{html.escape(page.title)}</h1>{lead_html}
    </header>
    {render_photos(photos, page)}
    {render_essays(essays, page)}
  </main>
"""
    return shell(page.title or SITE_TITLE, body)


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def main() -> None:
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir(parents=True)
    if STATIC.is_dir():
        shutil.copytree(STATIC, DIST, dirs_exist_ok=True)

    photos_out = DIST / "photos"
    photos_out.mkdir(parents=True, exist_ok=True)
    if WEB.is_dir():
        for path in WEB.iterdir():
            if path.is_file() and path.name != ".gitkeep":
                shutil.copy2(path, photos_out / path.name)

    page = load_page_copy()
    photos = load_photos()
    essays = load_essays()
    write(DIST / "index.html", render_index(photos, essays, page))
    print(f"built {len(photos)} photos + {len(essays)} essays → {DIST}")


if __name__ == "__main__":
    main()
