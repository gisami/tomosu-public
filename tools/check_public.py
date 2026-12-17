#!/usr/bin/env python3
"""公開リポジトリに、人名・連絡先・トークンが混ざっていないか検査する。見つかったら失敗(終了コード1)。
- パターン検査: トークン類、SlackのユーザーID/メンション、メール、電話番号、Slackのファイル/会話URL、秘密鍵
- 名前の禁止リスト: 環境変数 NAME_BLOCKLIST(カンマ区切り)。GitHubのSecretsに登録し、リポジトリには書かない
使い方: python3 tools/check_public.py"""
import os, re, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
PATTERNS = {
 "Slackトークン": r"xox[abprs]-[A-Za-z0-9-]{8,}",
 "GitHubトークン": r"(ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}",
 "Googleのカギ": r"AIza[0-9A-Za-z_-]{30,}|-----BEGIN [A-Z ]*PRIVATE KEY-----|\"private_key\"",
 "SlackのユーザーID/メンション": r"<@[UW][0-9A-Z]+>|\b[UW][0-9A-Z]{9,}\b",
 "Slackの会話・ファイルURL": r"https?://[a-z0-9-]+\.slack\.com/\S+",
 "メールアドレス": r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
 "電話番号": r"(?<!\d)0\d{1,4}-\d{1,4}-\d{3,4}(?!\d)",
}
SKIP_DIRS = {".git", "node_modules"}
SKIP_FILES = {"check_public.py"}   # 自分自身(パターン定義を含む)
names = [n.strip() for n in os.environ.get("NAME_BLOCKLIST", "").split(",") if n.strip()]
bad = []
for d, ds, fs in os.walk(ROOT):
    ds[:] = [x for x in ds if x not in SKIP_DIRS]
    for f in fs:
        if f in SKIP_FILES or not f.lower().endswith((".html", ".json", ".md", ".css", ".yml", ".yaml", ".txt", ".py")):
            continue
        p = os.path.join(d, f)
        t = open(p, encoding="utf-8", errors="ignore").read()
        rel = os.path.relpath(p, ROOT)
        for label, pat in PATTERNS.items():
            for m in re.finditer(pat, t):
                bad.append(f"{rel}: {label} → {m.group(0)[:4]}…(伏せ字)")
        for n in names:
            if n in t:
                bad.append(f"{rel}: 禁止リストの名前が含まれています(伏せ字)")
if bad:
    print("公開してはいけない可能性のあるものが見つかりました:")
    print("\n".join(sorted(set(bad))))
    sys.exit(1)
print("OK: 問題は見つかりませんでした" + ("" if names else "(名前の禁止リストは未設定。パターン検査のみ)"))
