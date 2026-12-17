#!/usr/bin/env python3
"""w-7k3m9q/data/*.json から、チャンネル別ページ(ch-*.html)と一覧(channels.html)を作る。
使い方: python3 tools/build_channels.py   (リポジトリの直下で)
データは、人名・連絡先・トークンを含めない形で書く。出力後に tools/check_public.py で検査する。"""
import json, glob, html, os, re, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "w-7k3m9q")
E = html.escape
TABS = [("index","ねらい"),("scale","事業の姿"),("roadmap","工程"),("meetings","会議の歩み"),
        ("channels","チャンネル"),("visits","視察・類似"),("tasks","タスク"),("roles","役割"),("open","未解決"),("history","更新履歴"),("system","しくみ")]
ORDER = ["all","idea","property","general"]

def tabbar(cur):
    a = "".join('<a href="%s.html"%s>%s</a>' % (k, ' aria-current="page"' if k == cur else "", n) for k, n in TABS)
    return '<div class="tabbar"><div class="tabs">%s</div></div>' % a

def page(title, cur, body, updated):
    return f'''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<title>{E(title)} | TOMOSU 二人用ページ</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<link rel="stylesheet" href="style.css">
</head>
<body>
<header><div><h1><span class="dot"></span>TOMOSU 二人用ページ</h1><p>二人用 ・ 最終更新 {E(updated)} ・ 人の情報とパスワード類は載せていません</p></div></header>
{tabbar(cur)}
<main>
{body}
</main>
</body>
</html>
'''

def load():
    ch = [json.load(open(f, encoding="utf-8")) for f in glob.glob(os.path.join(ROOT, "data", "*.json"))]
    ch = [c for c in ch if "slug" in c]   # visits.json・history.json は別のスクリプトが読む
    ch.sort(key=lambda c: ORDER.index(c["slug"]) if c["slug"] in ORDER else 99)
    return ch

def latest(c):
    real = [e for e in c.get("log", []) if not e.get("bot")]
    return real[-1] if real else None

def build_channel(c, i, ch, today):
    prev = ch[i-1] if i > 0 else None
    nxt = ch[i+1] if i+1 < len(ch) else None
    b = [f'<p class="k">CHANNEL</p><p class="hero">{E(c["name"])}</p>',
         f'<p class="note">{E(c["role"])} ・ ログ反映 {E(c["updated"])}まで</p>',
         '<p class="k">いまの様子</p><div class="card"><ul class="plain">' + "".join(f"<li>{E(x)}</li>" for x in c["now"]) + "</ul></div>"]
    if c.get("decisions"):
        b.append('<p class="k">決まったこと</p><div class="card">' + "".join(
            f'<div class="item"><span>{E(d["text"])}</span><i>{E(d["date"])}</i></div>' for d in c["decisions"]) + "</div>")
    if c.get("open"):
        b.append('<p class="k">これから・未決</p><div class="card">' + "".join(
            f'<div class="item"><span>{E(o["text"])}</span><i>{E(o.get("due",""))}</i></div>' for o in c["open"]) + "</div>")
    b.append('<p class="k">TIMELINE · 経緯(新しい順)</p><div class="tl">' + "".join(
        f'<div><b>{E(e["date"])}</b><h3>{E(e["title"])}</h3><p>{E(e["text"])}</p></div>' for e in reversed(c["log"])) + "</div>")
    pn = (f'<a href="ch-{prev["slug"]}.html">← {E(prev["name"])}</a>' if prev else '<a href="channels.html">← 一覧</a>')
    pn += (f'<a href="ch-{nxt["slug"]}.html">{E(nxt["name"])} →</a>' if nxt else '<a href="channels.html">一覧 →</a>')
    b.append(f'<div class="pn">{pn}</div>')
    return page(c["name"], "channels", "\n".join(b), today)

def build_index(ch, today):
    b = ['<p class="k">CHANNELS</p><p class="hero">Slackの各部屋の、<br>最新の様子。</p>',
         '<p class="note">毎朝の自動処理の内容を、部屋ごとにまとめています。人の名前は載せていません。タップすると、経緯まで読めます。</p>']
    for c in ch:
        l = latest(c)
        cls = "chip on" if c["tone"] == "動きあり" else "chip"
        b.append(f'<a class="card chcard" href="ch-{c["slug"]}.html"><span class="{cls}">{E(c["tone"])}</span>'
                 f'<h3>{E(c["name"])}</h3><p>{E(c["role"])}</p>'
                 f'<p class="last"><b>最新 {E(l["date"])}</b>{E(l["title"])}</p></a>')
    b.append('<p class="note">元データ: Slackのバックアップ(毎朝4:30)。更新のしかたは tools/README.md。</p>')
    return page("チャンネル", "channels", "\n".join(b), today)

def main():
    ch = load()
    today = max(c["updated"] for c in ch)
    for i, c in enumerate(ch):
        open(os.path.join(ROOT, f'ch-{c["slug"]}.html'), "w", encoding="utf-8").write(build_channel(c, i, ch, today))
    open(os.path.join(ROOT, "channels.html"), "w", encoding="utf-8").write(build_index(ch, today))
    # 既存ページのタブ行を最新にそろえる
    for p in glob.glob(os.path.join(ROOT, "*.html")):
        name = os.path.basename(p)[:-5]
        if name.startswith(("ch-", "visit-")) or name == "channels":
            continue
        s = open(p, encoding="utf-8").read()
        s2 = re.sub(r'<div class="tabbar">.*?</div></div>', lambda m: tabbar(name), s, count=1, flags=re.S)
        if s2 != s:
            open(p, "w", encoding="utf-8").write(s2)
    print("built", len(ch), "channels")

if __name__ == "__main__":
    main()
