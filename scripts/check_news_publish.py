#!/usr/bin/env python3
"""Проверка сайта перед публикацией Робоновостей.

Запускать из корня репозитория после того, как подготовлены ВСЕ файлы
публикации (страницы статей, articles.js, news/index.html, rss.xml, sitemap.xml),
и до git commit / push:

    python3 scripts/generate_sitemap.py      # обновить sitemap, если нужно
    python3 scripts/check_news_publish.py

Код выхода 0 — можно коммитить одним коммитом. Иначе исправьте строки ERROR.
Строки WARN — только рекомендации, они не роняют SEO-аудит.
"""
from __future__ import annotations

import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://ivanivorontsov-sudo.github.io"
NEWS = ROOT / "news"
ARTICLES = NEWS / "articles"

errors: list[str] = []
warnings: list[str] = []

# Статьи, которые уже до этой проверки отсутствовали в части индексов.
# Для них неполнота выводится как предупреждение; для всех остальных — ошибка.
BASELINE_GAPS = {
    "120hz-ekran-ryvki-chastota-kadrov",
    "chatbot-human-support",
    "eclipse-4-42-rc2-test-before-release",
    "firefox-162-beta-potokovaya-otpravka-i-veb-api",
    "joplin-android-38-security-controls-prerelease",
    "joplin-android-sync-status-buttons-delay-17416",
    "obrashcheniya-klientov-process-metriki",
    "online-podpiska-otkaz-ot-spisaniy-2026",
    "pochemu-polzovateli-otkladyvayut-obnovleniya",
    "rezervnaya-kopiya-ne-garantiya-vosstanovleniya",
    "soveshchaniya-zhurnal-resheniy-malyy-biznes",
    "start",
    "tsifrovizatsiya-malogo-biznesa-metriki",
    "upravlenie-tovarnymi-zapasami-malyy-biznes",
    "zachem-saytu-vash-telefon-izbytochnye-dannye",
}
notes: list[str] = []


def run(label: str, *cmd: str) -> None:
    proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    out = (proc.stdout + proc.stderr).strip()
    if proc.returncode != 0:
        errors.append(f"{label} не прошёл:")
        errors.extend("    " + line for line in out.splitlines() if not line.startswith("WARN:"))
    else:
        notes.append(f"{label}: OK")


def check_news_consistency() -> None:
    if not ARTICLES.is_dir():
        errors.append("нет каталога news/articles")
        return
    dirs = sorted(p.name for p in ARTICLES.iterdir() if (p / "index.html").is_file())
    js = (NEWS / "articles.js").read_text(encoding="utf-8")
    rss = (NEWS / "rss.xml").read_text(encoding="utf-8")
    index = (NEWS / "index.html").read_text(encoding="utf-8")
    sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")

    try:
        ET.fromstring(rss)
    except ET.ParseError as exc:
        errors.append(f"news/rss.xml: некорректный XML: {exc}")

    static = index
    m = re.search(r"<noscript>(.*?)</noscript>", index, re.S)
    if m:
        static = m.group(1)

    js_ids = set(re.findall(r'"id"\s*:\s*"([^"]+)"', js))
    for slug in sorted(js_ids - set(dirs)):
        errors.append(f"news/articles.js: карточка '{slug}' без страницы news/articles/{slug}/index.html")

    for slug in dirs:
        url = f"{SITE}/news/articles/{slug}/"
        page = (ARTICLES / slug / "index.html").read_text(encoding="utf-8")
        robots = " ".join(re.findall(r'<meta\s+name="robots"\s+content="([^"]*)"', page)).lower()
        if "noindex" in robots:
            notes.append(f"{slug}: noindex, в индексах не требуется")
            continue
        where = {
            "news/articles.js": slug in js_ids,
            "news/rss.xml": url in rss,
            "статический список news/index.html (<noscript>)": f"/news/articles/{slug}/" in static,
            "sitemap.xml": url in sitemap,
        }
        missing = [name for name, ok in where.items() if not ok]
        if missing and slug in BASELINE_GAPS:
            warnings.append(f"(старая недоработка, не блокирует) статья {slug} отсутствует в: " + ", ".join(missing))
        elif missing:
            errors.append(f"статья {slug} отсутствует в: " + ", ".join(missing))

    for link in sorted(set(re.findall(r"<link>(%s/news/articles/[^<]+)</link>" % re.escape(SITE), rss))):
        slug = link.rstrip("/").rsplit("/", 1)[-1]
        if slug not in dirs:
            errors.append(f"news/rss.xml: ссылка на несуществующую статью {link}")


def main() -> int:
    run("generate_sitemap.py --check", sys.executable, "scripts/generate_sitemap.py", "--check")
    run("seo_audit.py", sys.executable, "scripts/seo_audit.py")
    check_news_consistency()
    for note in notes:
        print(note)
    for w in warnings:
        print("WARN:", w)
    if errors:
        print(f"Ошибок: {len(errors)}")
        for e in errors:
            print("ERROR:", e)
        print("Не публикуйте, пока есть ERROR. WARN в выводе seo_audit.py — не ошибка.")
        return 1
    print("Проверка перед публикацией пройдена. Коммитьте все файлы публикации одним коммитом.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
