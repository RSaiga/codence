# retro — 振り返りを 1 件残す

書いてよいのは `<根元>/.codence/findings.md` だけ。無ければ作る。追記だけで、既存の行は変えない。

呼び出しに `track` が付いていたら、下の「対策を追う」だけを行う。

1. この会話でしたことから、次の 3 つを短く書く。分からないものは「unknown」と書く（推測で埋めない）。
   - **Intent**（意図）: 何をしようとしていたか
   - **Result**（結果）: 何が起きたか（テストや観点の結果は、実際の出力から）
   - **Where it stopped**（止まった箇所）: どこで、なぜ止まったか。止まらなかったなら「none」
   次の 2 つは、決まっているときだけ書く（決まっていなければ行ごと書かない）。
   - **Countermeasure**（対策）: 何を変えたか、変えるか（キットの手順・設定・プロジェクトの規約）
   - **How to check**（確かめ方）: どの結果を見れば効いたと言えるか（例: 次の 3 回の `tdd-cycle` で同じ理由で止まらない）
2. この形で末尾に足す（番号 `F<n>` は、ファイルの中で最大の番号 + 1）:
   ```
   ## F<n> <YYYY-MM-DD> <one-line title>
   - Intent: …
   - Result: …
   - Where it stopped: …
   - Countermeasure: … (if any)
   - How to check: … (if any)
   ```
3. 足した内容をそのまま報告する。

## 対策を追う

1. `findings.md` を読み、`Countermeasure` と `How to check` のある記録のうち、まだ「Tracking」の記録が無いもの（または前の判定が「undetermined」のもの）を選ぶ。
2. それぞれについて、`How to check` が指す結果を見る。証拠は、その記録より**後**の記録と、`How to check` が名指しするファイル（テストや bench の出力）だけ。
   推測で埋めない。
   - **worked**（効いた）: 確かめ方の条件を満たし、同じ理由で止まった記録が後に無い。
   - **recurred**（再発した）: 後の記録に、同じ理由で止まった（同じ問題が起きた）ものがある。どの記録かを書く。
   - **undetermined**（未判定）: 証拠が足りない（後の記録が確かめ方の回数に届かない、ファイルが無い）。何が足りないかを書く。
3. 判定ごとに末尾に足す（元の記録は書き換えない）:
   ```
   ## <YYYY-MM-DD> Tracking F<n>
   - Verdict: worked / recurred / undetermined
   - Basis: <which record or file, and what in it>
   ```
4. 足した内容をそのまま報告する。対策のある記録が無ければ、そう伝えて何も足さない。
