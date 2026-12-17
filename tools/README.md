# チャンネル別ページの更新のしかた

二人用ページの「チャンネル」タブは、`w-7k3m9q/data/<slug>.json` から自動で作られます(手で HTML を直さない)。

## 流れ
1. 毎朝のバックアップ後、定期実行のClaudeが、前回より新しいログがあるチャンネルだけ `data/<slug>.json` を書き直す
2. `python3 tools/build_channels.py` でページを作り直す
3. `python3 tools/check_public.py` で人名・連絡先・トークンの検査(通らなければ公開しない)
4. 新しいブランチに載せて、`main` へ Pull Request(または直接コミット)。GitHub Actions(`public-guard`)も同じ検査をする

## データの書き方(1チャンネル1ファイル)
`slug` `name`(Slackの部屋名) `role` `updated`(YYYY-MM-DD) `tone`(動きあり/静か)
`now`(いまの様子、短い文の配列) `decisions`(date, text) `open`(due, text, urgent) `log`(date, title, text。古い順。記録Botの参加だけの行は "bot": true を付ける)

- 要約しすぎない。後から読んで、「何が話されて、どう決まったか」がわかる粒度にする
- 日付は、投稿の日付。わからないことは「未確認」と書く。ログにないことは書かない
- **載せない**: 人の名前(参加者・投稿者・第三者)。「もう一人」「知人」などに言い換える。連絡先、トークン、SlackのID、SlackのURL
- 「Bot」や「Slackbot」は人数に数えない。参加通知だけの日は、1行で済ませる

## 定期実行に足す手順(仕事4)
> 仕事3のあとに実行する。`gisami/tomosu-public` を取得し、`w-7k3m9q/data/<slug>.json` の `updated` より新しい実質の投稿があるチャンネルだけ、上の書き方で書き直す。変更がなければ何もしない。`python3 tools/build_channels.py` と `python3 tools/check_public.py` を実行し、通ったときだけ、`claude/` で始まる新しいブランチにコミットして Pull Request を出す(マージは元気さんの確認後)。人名が1つでも疑われるときは、ページを作らず、元気さんに報告する。

## 名前の禁止リスト(任意・おすすめ)
GitHub の Settings > Secrets and variables > Actions に `NAME_BLOCKLIST`(カンマ区切りの名前)を登録すると、その名前が入った変更は検査で止まります。名前はリポジトリには書きません。


## 更新履歴ページ(毎朝の自動記録)
- `python3 tools/update_history.py` が、二人用ページ全体を前日の状態(`w-7k3m9q/data/snapshots/`)と見比べ、`data/history.json` と `history.html` に足す
- GitHub Actions の `daily-history` が、毎朝4:50(日本時間)に自動で動く。変更がなければ何もしない
- 手で動かすとき: `python3 tools/update_history.py`(今日の日付で記録)。今すぐ反映したいときは、Actionsタブの `daily-history` を「Run workflow」
- 履歴ページ自身と、見出しの「最終更新」、タブ行は、比べる対象から外している

## 視察・類似事業ページの足しかた
- `w-7k3m9q/data/visits.json` の `sites` に1件足し、`python3 tools/build_visits.py` で `visits.html` と `visit-<slug>.html` を作る(手でHTMLを直さない)
- 評価の観点は7つ(規模・料金・運営の形・強み・弱み・学べる点・うちとの違い)。`stars` は「参考度」(TOMOSUが学べる度)で1〜5
- わからないことは「未確認」。視察で見たことは、見た日付をつけて書き足す。人の名前・連絡先は書かない(事業者名・施設名はよい)
- 作ったら `python3 tools/check_public.py`

## 「今すぐ更新して」のとき(Claudeの手順)
1. `gisami/sharehouse-slack-backup` の `daily-fetch` を `workflow_dispatch` で動かす(Slack取得→全文をドライブへ。数分)
2. 朝の定期実行と同じ手順(仕事4)で、チャンネルの json を書き直す
3. `build_channels.py` → `build_visits.py` → `update_history.py` → `check_public.py`
4. `claude/` ブランチで Pull Request を出し、元気さんにボタンで確認(公開内容が変わるため。マージするまで公開は変わらない)
