#!/usr/bin/env python3
"""二人用ページ(w-7k3m9q/*.html)の「昨日からの変更」を記録し、更新履歴ページ(history.html)を作る。

しくみ
  1. 各ページから「読める文字」だけを取り出し(見出しの日付・タブ行は除く)、
     data/snapshots/<ページ>.txt に保存してある前回の状態と比べる
  2. 変わった行(増えた/なくなった)を data/history.json に、日付ごと・ページごとに足す
  3. history.html を作り直す(スマホ・印刷で読める形)
  変更がない日は何も足さない(「記録のない日=変更なし」)。

使い方(リポジトリの直下で)
  python3 tools/update_history.py                # 毎朝の自動実行(GitHub Actions)や「今すぐ更新」から
  python3 tools/update_history.py --date 2026-12-17
  python3 tools/update_history.py --init         # 比べる元(snapshots)だけ作る。履歴には足さない
  python3 tools/update_history.py --render-only  # history.json から history.html だけ作り直す
"""
import argparse, difflib, glob, html, json, os, re, sys
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build_channels import page, ROOT  # noqa: E402

E = html.escape
SNAP = os.path.join(ROOT, "data", "snapshots")
HIST = os.path.join(ROOT, "data", "history.json")
SKIP = {"history.html"}          # 履歴ページ自身は比べない
MAXLINE, MAXN = 90, 6            # 1行の長さ・1ページ1日あたり載せる行数


def visible_lines(path):
    s = open(path, encoding="utf-8").read()
    title = re.search(r"<title>(.*?)</title>", s, re.S)
    title = re.sub(r"\s*\|.*$", "", html.unescape(title.group(1))).strip() if title else os.path.basename(path)
    s = re.sub(r"<head>.*?</head>", "", s, flags=re.S)
    s = re.sub(r"<(script|style)\b.*?</\1>", "", s, flags=re.S)
    s = re.sub(r"<header>.*?</header>", "", s, flags=re.S)                 # 見出しの「最終更新」は毎回変わるので除く
    s = re.sub(r'<div class="tabbar">.*?</div></div>', "", s, flags=re.S)  # タブ行は増減のたびに全ページが変わるので除く
    s = re.sub(r"</?(p|div|li|h[1-6]|ul|tr|section|a|span|small|b|i|em|br)\b[^>]*>", "\n", s)
    s = re.sub(r"<[^>]+>", "", s)
    lines = [re.sub(r"\s+", " ", html.unescape(x)).strip() for x in s.split("\n")]
    return title, [x for x in lines if x]


def clip(x):
    return x if len(x) <= MAXLINE else x[:MAXLINE - 1] + "…"


def diff(old, new):
    add, rem = [], []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes():
        if tag in ("replace", "delete"):
            rem += old[i1:i2]
        if tag in ("replace", "insert"):
            add += new[j1:j2]
    return add, rem


def today_jst():
    return datetime.now(timezone(timedelta(hours=9))).strftime("%Y-%m-%d")


def load_hist():
    if os.path.exists(HIST):
        return json.load(open(HIST, encoding="utf-8"))
    return {"note": "二人用ページの変更履歴。tools/update_history.py が自動で足します。", "days": []}


def collect(date):
    os.makedirs(SNAP, exist_ok=True)
    changes, seen = [], set()
    for p in sorted(glob.glob(os.path.join(ROOT, "*.html"))):
        name = os.path.basename(p)
        if name in SKIP:
            continue
        seen.add(name)
        title, new = visible_lines(p)
        sp = os.path.join(SNAP, name + ".txt")
        if not os.path.exists(sp):
            changes.append({"page": name, "title": title, "status": "new", "added": [],
                            "more_added": len(new), "removed": [], "more_removed": 0})
        else:
            old = open(sp, encoding="utf-8").read().split("\n")
            old = [x for x in old if x]
            if old != new:
                add, rem = diff(old, new)
                changes.append({"page": name, "title": title, "status": "changed",
                                "added": [clip(x) for x in add[:MAXN]], "more_added": max(0, len(add) - MAXN),
                                "removed": [clip(x) for x in rem[:MAXN]], "more_removed": max(0, len(rem) - MAXN)})
        open(sp, "w", encoding="utf-8").write("\n".join(new) + "\n")
    for sp in glob.glob(os.path.join(SNAP, "*.html.txt")):
        name = os.path.basename(sp)[:-4]
        if name not in seen:
            title = name
            changes.append({"page": name, "title": title, "status": "removed", "added": [], "removed": [], "more_added": 0, "more_removed": 0})
            os.remove(sp)
    return changes


def merge(h, date, changes):
    if not changes:
        return False
    day = next((d for d in h["days"] if d["date"] == date), None)
    if not day:
        day = {"date": date, "pages": []}
        h["days"].append(day)
        h["days"].sort(key=lambda d: d["date"])
    for c in changes:
        cur = next((x for x in day["pages"] if x["page"] == c["page"]), None)
        if not cur:
            day["pages"].append(c)
            continue
        for k in ("added", "removed"):                       # 同じ日に2回動いたときは足す
            cur[k] = (cur[k] + [x for x in c[k] if x not in cur[k]])[:MAXN]
            cur["more_" + k] += c["more_" + k]
        if c["status"] == "new":
            cur["status"] = "new"
    return True


def md(d):
    return f"{int(d[5:7])}/{int(d[8:10])}"


def render(h):
    days = sorted(h["days"], key=lambda d: d["date"], reverse=True)
    last = days[0]["date"] if days else today_jst()
    b = ['<p class="k">CHANGE LOG</p><p class="hero">昨日から、<br>どこが変わったか。</p>',
         '<p class="note">二人用ページの全ページを、毎朝、前日の状態と見比べて自動で記録します。日付ごと・ページごとに「増えた文」と「なくなった文」を載せています。変更のない日は記録しません。</p>']
    if days:
        t = days[0]
        b.append(f'<div class="row"><div class="num"><b>{md(t["date"])}</b><span>いちばん新しい更新日</span></div>'
                 f'<div class="num"><b>{len(t["pages"])}ページ</b><span>その日に変わったページ</span></div></div>')
    for d in days:
        b.append(f'<p class="k">{E(d["date"])}</p>')
        for c in d["pages"]:
            chip = {"new": "新規", "changed": "更新", "removed": "削除"}[c["status"]]
            cls = "chip on" if c["status"] == "new" else "chip"
            link = E(c["title"]) if c["status"] == "removed" else f'<a href="{E(c["page"])}">{E(c["title"])}</a>'
            body = ""
            if c["status"] == "new":
                body = f'<p style="margin-top:6px">新しいページが加わりました({c["more_added"]}行)。</p>'
            elif c["status"] == "removed":
                body = '<p style="margin-top:6px">ページがなくなりました。</p>'
            if c["added"]:
                body += '<ul class="df add">' + "".join(f"<li>{E(x)}</li>" for x in c["added"]) + (
                    f'<li class="more">ほか {c["more_added"]} 行</li>' if c["more_added"] else "") + "</ul>"
            if c["removed"]:
                body += '<ul class="df del">' + "".join(f"<li>{E(x)}</li>" for x in c["removed"]) + (
                    f'<li class="more">ほか {c["more_removed"]} 行</li>' if c["more_removed"] else "") + "</ul>"
            b.append(f'<div class="card chcard"><span class="{cls}">{chip}</span><h3>{link}</h3>{body}</div>')
    b.append('<p class="note">この記録は 2026-12-17 から始まりました。それより前の変更は記録がありません。しくみ: tools/update_history.py(毎朝4:50に自動実行)。</p>')
    b.append('<div class="pn"><a href="system.html">← しくみ</a><a href="visits.html">視察・類似 →</a></div>')
    open(os.path.join(ROOT, "history.html"), "w", encoding="utf-8").write(page("更新履歴", "history", "\n".join(b), last))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=None)
    ap.add_argument("--init", action="store_true")
    ap.add_argument("--render-only", action="store_true")
    a = ap.parse_args()
    h = load_hist()
    if not a.render_only:
        date = a.date or today_jst()
        changes = collect(date)
        if a.init:
            print("snapshots を作りました(履歴には足していません)")
        elif merge(h, date, changes):
            json.dump(h, open(HIST, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            print(f"{date}: {len(changes)} ページの変更を記録")
        else:
            print(f"{date}: 変更なし")
    render(h)


if __name__ == "__main__":
    main()
