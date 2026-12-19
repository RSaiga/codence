# 貢献のしかた

[English](CONTRIBUTING.md) · **日本語**

Issue とプルリクエストを歓迎します。日本語でも英語でも構いません。

## Issue

- **不具合**: どの入口を呼び、何を期待し、何が起きたか。使ったツール（Claude Code / Codex）と版、`profile.md`・`config.yaml` の該当する部分。
- **提案**: 何に困っているか（実際に起きたこと）を先に書く。直し方の案はそのあとで。

## プルリクエスト

1. 1 つのプルリクエストに 1 つの目的。手順（`procedures/`）・観点（`lenses/`）を変えるなら、何がなぜ変わるかを書く。
2. `bench/tests/*.sh` が通ること（GitHub Actions でも走る）。
   ```
   bench/tests/flow.sh          # run.sh の通し（偽の CLI）
   bench/tests/figure.sh        # 図のスクリプト（桁揃え・矢印・ラベル・断り・ランダムな図）
   bench/tests/tdd-order.sh     # TDD の順番の採点
   bench/tests/outer-order.sh   # 外側のループの順番の採点
   bench/tests/subagent-must.sh # 新しい文脈で読んだ担当の返事の採点
   bench/tests/readme-sync.sh   # 英語と日本語の README の節・入口・観点がそろうか
   bench/tests/test-lints.sh    # キットのテストの lint が、テストのコードの決まった時間の待ち・if の中のアサート・環境変数の書き換えだけを止めるか
   bench/tests/refactor-rules.sh  # refactor-rules が、過去の作業を外す範囲と、規約の塊を失う書き換えを断るか。やり直しから未来の履歴が見えないか
   bench/tests/examples-list.sh # review.md が見本ありとする観点と、言語パックのファイルがそろうか
   bench/tests/ja-sync.sh       # 手順と観点の日本語の訳が、英語とファイル・見出しでそろうか
   bench/codex-stream.py        # Codex の出力を採点が読む形にする（bench の版を Codex で走らせるとき）
   bench/summary.py             # 課題と版ごとに、費用（平均・中央値・最小・最大）と 4 種類のトークン数を並べる
   bench/tests/evidence.sh      # 確かめたことの記録係が終了コードと出力を残し、ファイルが同じ間だけ実行を数えること
   bench/tests/summary.sh       # 集計が回をまとめ、トークン数を出すこと
   bench/fixtures/              # 外側の段階を確かめる練習用のプロジェクト
   ```
3. 手順や観点の振る舞いを変えるなら、bench の結果を添える。採用の基準は `bench/criteria.ja.md`（結果が落ちず、費用が下がるか、同じ費用でより単純になるなら採用）。
   測っていない変更は、測っていないと書く。
4. 本文（`procedures/`・`lenses/`・`examples/`・`templates/`・入口の本文）にツールの名前やローカルのパスを書かない。
   例は架空の題材で書き、実在の組織・製品・人の名前を出さない。
5. 本文（手順・観点・入口・見本）は英語で書く。キットが読むのは英語だけ。手順と観点には人が読む日本語の訳を `ja/` に置き、英語を直す変更で一緒に直す（`bench/tests/ja-sync.sh` が、ファイルの有無と見出しの食い違いを止める）。
   README は英語の `README.md` と日本語の `README.ja.md` に、このガイドは `CONTRIBUTING.md` と `CONTRIBUTING.ja.md` に、計画書は `PLAN.md` と `PLAN.ja.md` に、採用の基準は `bench/criteria.md` と `bench/criteria.ja.md` に分け、両方を同じ変更で直す（README の節・入口・観点の食い違いは `bench/tests/readme-sync.sh` が止める）。

## 版

手順・観点・入口を変えたら、`.claude-plugin/plugin.json`・`.claude-plugin/marketplace.json`・`.codex-plugin/plugin.json` の `version` を上げる。
