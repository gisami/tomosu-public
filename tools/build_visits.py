#!/usr/bin/env python3
"""w-7k3m9q/data/visits.json から「視察・類似」ページ(visits.html と visit-*.html)を作る。
使い方: python3 tools/build_visits.py   (リポジトリの直下で)
評価は仮のもの。視察で見たことは、見た日付つきで json に足す。人名・連絡先・トークンは入れない(tools/check_public.py が検査)。"""
import json, html, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build_channels import page, ROOT  # noqa: E402
E = html.escape


def stars(n):
    return '<span class="stars" aria-label="参考度 %d/5">%s<s>%s</s></span>' % (n, "★" * n, "★" * (5 - n))


def chips(s):
    hot = s["status"] in ("視察の候補", "視察予定", "視察済み")
    return ('<div class="chips"><span>%s</span><span class="%s">%s</span><span>%s</span></div>'
            % (E(s["kind"]), "hot" if hot else "", E(s["status"]), E(s["area"])))


def detail(s, i, sites, upd):
    rows = [("規模", "scale"), ("料金", "price"), ("運営の形", "model"), ("強み", "strength"),
            ("弱み", "weak"), ("学べる点", "learn"), ("うちとの違い", "diff")]
    ev = "".join(f'<div class="ev"><b>{k}</b><p>{E(s[f])}</p></div>' for k, f in rows)
    prev = sites[i - 1] if i > 0 else None
    nxt = sites[i + 1] if i + 1 < len(sites) else None
    pn = (f'<a href="visit-{prev["slug"]}.html">← {E(prev["name"])}</a>' if prev else '<a href="visits.html">← 一覧</a>')
    pn += (f'<a href="visit-{nxt["slug"]}.html">{E(nxt["name"])} →</a>' if nxt else '<a href="visits.html">一覧 →</a>')
    b = [f'<p class="k">VISIT · {E(s["kind"])}</p><p class="hero">{E(s["name"])}</p>',
         chips(s),
         f'<div class="card"><p style="color:var(--ink);font-size:15px">{E(s["summary"])}</p>'
         f'<p style="margin-top:8px">参考度 {stars(s["stars"])} <span class="un">{E(s["basis"])}</span></p></div>',
         '<p class="k">評価</p><div class="card">' + ev + '</div>',
         f'<p class="k">次の一手</p><div class="say">{E(s["next"])}</div>',
         f'<p class="note">根拠: {E(s["src"])}</p>',
         f'<div class="pn">{pn}</div>']
    return page(s["name"], "visits", "\n".join(b), upd)


def index(d):
    upd = d["updated"]
    b = ['<p class="k">VISITS &amp; PEERS</p><p class="hero">視察先と、似た事業を、<br>評価しながら残す。</p>',
         f'<p class="note">{E(d["note"])} 「参考度」は、TOMOSUがどれだけ学べるか(★5が最大)。</p>',
         '<p class="k">評価の7つの観点</p><div class="axes">' + "".join(
             f'<div><b>{E(a["k"])}</b>{E(a["q"])}</div>' for a in d["axes"]) + "</div>",
         '<p class="k">一覧(参考度の高い順)</p>']
    for s in sorted(d["sites"], key=lambda x: -x["stars"]):
        b.append(f'<a class="card vcard" href="visit-{s["slug"]}.html"><h3>{E(s["name"])}</h3>{chips(s)}'
                 f'<p style="margin-top:6px">{E(s["summary"])}</p>'
                 f'<p class="last" style="margin-top:8px;padding-top:8px;border-top:1px solid var(--line)">参考度 {stars(s["stars"])} <span class="un">{E(s["basis"])}</span></p></a>')
    if d.get("plans"):
        b.append('<p class="k">見学・視察の予定</p><div class="card">' + "".join(
            f'<div class="item"><span>{E(p["text"])}</span><i>{E(p["date"])}</i></div>' for p in d["plans"]) + "</div>")
    b.append('<p class="k">視察で見るポイント</p><div class="card"><ul class="plain">' + "".join(
        f"<li>{E(x)}</li>" for x in d["look"]) + "</ul></div>")
    b.append('<p class="note">足しかた: tools/README.md。視察したら、見た日付と気づきを、その先のページに書き足します。</p>')
    b.append('<div class="pn"><a href="channels.html">← チャンネル</a><a href="tasks.html">タスク →</a></div>')
    return page("視察・類似", "visits", "\n".join(b), upd)


def main():
    d = json.load(open(os.path.join(ROOT, "data", "visits.json"), encoding="utf-8"))
    sites = d["sites"]
    open(os.path.join(ROOT, "visits.html"), "w", encoding="utf-8").write(index(d))
    for i, s in enumerate(sites):
        open(os.path.join(ROOT, f'visit-{s["slug"]}.html'), "w", encoding="utf-8").write(detail(s, i, sites, d["updated"]))
    print("built", len(sites), "visit pages")


if __name__ == "__main__":
    main()
