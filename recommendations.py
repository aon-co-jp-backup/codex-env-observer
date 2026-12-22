"""Turn local diagnostics into reviewable human and agent actions."""
def advise(diagnosis):
    setup=diagnosis.get("codex_local",{}).get("setup_error") or {}
    hints=set(diagnosis.get("codex_local",{}).get("hints",[]))
    code=setup.get("code","")
    message=(setup.get("message") or "").lower()
    items=[]
    def add(key,severity,human,action,tests):
        items.append({"id":key,"severity":severity,"human":human,"agent_action":action,"verification":tests})
    if "access_denied" in hints or "deny-write" in message or "access denied" in message:
        add("sandbox_acl","high","Codexのサンドボックスが必要な書き込み権限を設定できません。","設定対象パスと所有者を読み取り専用で確認し、ACL変更の前に原因を記録する。",["同じ読み取り専用コマンドを1回実行","許可後にworkspace write probeを実行"])
    if "sharing_violation" in hints:
        add("runtime_lock","high","実行ファイルが別プロセスによりロックされている可能性があります。","ログでロック対象を特定し、プロセス終了後に再試行する。",["対象プロセス有無を確認","sandbox起動を再試行"])
    if code and not items:
        add("unknown_setup","medium","Codexのsetup refreshが失敗しましたが、原因を特定できません。","直近sandboxログの該当行を追加収集し、再現時刻と対応づける。",["同じ簡易コマンドを一度だけ再実行","新しいsetup_errorとログを比較"])
    if not items:
        add("healthy","info","既知のサンドボックス障害は検出されませんでした。","変更後の代表的なコマンドを実行し、終了コードを記録する。",["read probe","write probe"])
    return {"audience":["developer","ai-agent"],"recommendations":items}
