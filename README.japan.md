# Open Easy Diag V2

ChatGPT・Codex・Claude・Cursorで共通利用できるローカル診断機能です。Cursor HooksのイベントJSONを付属アダプターで取り込みます。Codexのsetup_error.jsonと直近sandboxログは読み取り専用で調べます。会話本文・メールアドレス・transcriptは保存しません。

## Cursor
.cursor/hooks.jsonに次を追加します。
{"version":1,"hooks":{"stop":[{"command":"py -3 cursor_hook.py"}]}}
Cursorのhook入力をopen-easy-diag/1へ変換してローカルに追記します。

## Codex
py -3 -m codex_env_observer.v2 status
py -3 -m codex_env_observer.v2 failure "setup refresh failed"
py -3 -m codex_env_observer.v2 recovery INCIDENT_ID

観測した事実のみを表示し、将来の復旧時刻は算出不可とします。記録はユーザーのホームディレクトリ内に保存します。

診断と提案テストを連動実行するには py -3 -m codex_env_observer.v2 status --auto-test を実行します。

調査パック生成: py -3 research.py "Rust Axum Poem Cosmo versionless" --out research.json
