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
