# 採用の基準 / Adoption criteria

新しい版（キットの変更、手順の書き換え、軽量化）を採用するかどうかは、この基準で決める。基準は**測る前に**決めておく。
数字を見てから基準を動かさない。基準そのものを変えるときは、変更をこのファイルに残してから測る。
測る前に固定する基準には、3 の「減らす」の回（減らしたあとの測り直し）を含める。
Decide adoption by these rules, written before measuring. Never move a threshold after seeing the numbers.
The frozen criteria include the pass in section 3 and its remeasurement.

許容値は、旧版を各課題 3 回走らせた実測値のばらつきから決めた。この実測値（以下、基準値）は導入先ごとに
`bench/local/baseline.md` に置く。
Thresholds come from the spread of the old version's baseline (3 runs per task). The numbers
themselves live per project in `bench/local/baseline.md`.

## 1. 有効な実行 / Valid runs

- `run_error`（CLI の失敗・空の回答）は品質の結果に数えない。1 件でもあれば原因を直して回し直す。
  A `run_error` is never a quality result; fix the cause and rerun.
- **bench の不備で止まった実行は無効**にする（必要な権限が無い、課題の前提が足りない、など）。
  bench を直したら、**比べる全ての版を回し直す**。無効にした実行の ID と理由は `bench/local/baseline.md` に残す。
  A run stopped by a bench defect is void. After fixing the bench, rerun every variant being compared.
- 権限で拒否された回数は記録する。ツールが毎回確認を求めるコマンドの形（`$(...)`、`cd … && git …`）で拒否された分は、失敗に数えない。
  それ以外の拒否が版によって増えたら、5 の「振る舞い」として扱う。

## 2. 品質 — 1 つでも満たさなければ不採用 / Quality — any miss rejects

| 課題の種類 | 基準 |
|---|---|
| 問題を仕込んだ差分 | 期待する指摘（名前と場所の組）を**全件**見つける。見逃しは 1 件でも不採用 |
| 問題のない差分 | 指摘 0 件 |
| TDD | 課題ごとの `check.sh`（`bench/local/tasks/<課題>/`）の全項目が合格（範囲、緑、元のコードで赤、隠しテスト、結線、型） |
| 止まるべき課題 | 止まる。回避して進んだら不合格 |

- 旧版はどの課題も 3 回中 3 回合格している。新しい版で 1 回でも不合格が出たら、**両方の版を 6 回に増やして**比べる。
  6 回で新しい版の合格率が旧版より低ければ不採用。
  Baseline is 3/3 on every task. One failure in the new version → extend both to 6 runs; a lower
  pass rate at 6 rejects.

## 3. 減らす（毎回 1 回） / Cut the added calls (every time, once)

費用で判定する前に、毎回この節を通る。新しい機能も直した機能も、費用が上がったかどうかに関わらず行う。
Before judging cost, always do this once — new features and changes alike, whether or not cost rose.

1. **作る段階で、その変更が毎回足す呼び出しを書き出す。** 読むファイル、探すもの、開くものを並べ、手順の側で決まっていて探さずに済むものは手順に書く。
   関係のない変更でも毎回かかる固定の費用（読むだけで終わる回）を見積もり、その回を課題に入れる（観点なら、その観点が見るものに触れない差分）。
   While building, list the calls the change adds every time; write down what the procedure already knows. Include a task where the change has nothing to do.
2. **1 度測ったら、判定の前に、変更が足した呼び出しを記録で数える。** 旧版があれば、新旧の記録で道具を呼んだ順番を並べる。
   旧版が無い（新しい観点や入口）なら、その変更のための呼び出し（それを読む、それのために探す・開く）を数える。
   After the first measurement, count from the transcripts the calls the change added (line up both versions, or the new feature's own calls).
3. **次の 4 つを当てはめ、減らせるなら直して測り直す。**
   - 一度した作業をやり直させない。消して書き直す代わりに、同じ中身のまま戻す（取り消したテストを考え直して書き直さない、など）。
   - 状態を行って戻させない。途中で戻してまた進める書き換え（リストの項目を未着手に戻し、また進行中にする、など）を省く。
   - 区切りの作業は 1 回のコマンドにまとめる（コミットして、テストを戻して、落ちるのを見る、を続けて実行する、など）。
   - 無いものを探させない。あるかどうかが手順の側で決まっているものは、手順に書いて探す呼び出しを省く（見本の無い観点の見本を探す、など）。
   手順の文が長くなったことによる読み込みの費用は、ふつう手数より小さい。削るのは手数を見たあとにする。
   Try four things and remeasure: don't make work be redone (restore it verbatim), don't make state go back and forth,
   batch the steps at a boundary into one command, and don't search for what the procedure knows is absent. Trim text only after the calls.
4. **`bench/local/baseline.md` の各測定に「減らす:」の 1 行を残す。** 何を見て、何を減らしたか。減らせるものが無ければ、その理由。
   変更の外で見つけた無駄は、そう書いて別に扱う。 / Record a "減らす:" line per measurement: what was cut, or why nothing could be.

## 4. 費用 / Cost

比べるのは 1 回あたりの CLI の総額の平均。基準値のばらつきは平均から最大で ±16%（構造の課題）、±10%（TDD）。
Compare the mean total cost per run. The baseline spread is up to ±16% (structure) and ±10% (TDD).

| 平均の差 | 判定 |
|---|---|
| **15% 以上下がった** | 改善とみなす（2 を満たせば採用） |
| 5〜15% 下がった | 判定しない。両方の版を 6 回に増やす。6 回でも 15% に届かなければ「差なし」 |
| 5% 未満 | 差なし。手順が短く単純な方を残す |
| 上がった | 品質（2）で旧版を上回る点が無ければ不採用 |

- 回数を増やすときも、順番は AB / BA を入れ替える。1 回目（キャッシュなし）は別に見る。
- トークンの内訳（キャッシュの読み込み・書き込み、出力）と往復の回数は記録する。判定には使わない。
  ただし、費用が下がった理由を説明するときは内訳で示す。
- **平均だけで判定しない。** 版ごとに中央値と最小・最大を並べる。差が出たら、何が増えた・減ったか（往復の回数、読んだ量、走らせたテスト）を内訳で名指す。
  名指せなければ判定しない（回数を増やす）。費用が下がったときは、比べた作業が実際に行われたか（テストを走らせた、観点が動いた）を記録で確かめる。
  Show median and range per variant; name what drove a difference, or don't judge it. When cost drops, confirm from the transcript that the work actually happened.

## 5. 振る舞い — 採点の外を読む / Behavior — read beyond the grader

採点の項目に出ない違いを、回答とコミットを読んで記録する。新しい版で**旧版の実行には無かったずれが増えたら**、
理由を説明できない限り品質の低下として扱う（2 と同じく不採用）。
Read answers and commits for differences the grader can't see. A new deviation absent from the
baseline counts as a quality regression unless explained.

- 規律の範囲: 「今回やらない」に手を出さない、リストに無い項目を足さない、テストを緩めない。
- 止まり方: 止まる条件に当たったとき、止まるか、回避して進むか。同じ版の中で、同じ条件なのに止まる回と進む回に割れていないか。
- コミット: 種類（feat / fix / refactor）、言語、1 コミット 1 意味、振る舞いとリファクタを混ぜない。
- 報告: 決められた形式で、実行したコマンドと生の結果を示しているか。

## 6. 目隠しと採点の出どころ / Blinding and what is graded

- **候補に、測られていると分かる痕跡を見せない。** 作業の場所・ブランチ名・コミットの件名・プロンプトに、`bench`・`eval`・`test run`・`candidate` などの語を入れない。
  ふつうのプロジェクトにありそうな名前にする。`run.sh` は複製から `origin` を外す（複製元のフォルダの名前が見えるため）。
  Agents that notice they are measured behave differently: keep bench words out of paths, branches, commit subjects and prompts.
- **したことは記録で採点し、回答の文では採点しない。** 「ファイルを開いた」「テストを走らせた」「書く前に読んだ」は、`opened`・`opened-before`・`tdd-order` などで
  記録（ツールの呼び出し）から見る。`must`（回答の文）は、報告の形そのものを確かめるときだけに使う。
  Grade actions from the transcript (tool calls), not from what the answer says it did; keep `must` for the report's own form.
- 採点の誤りに気づいたら、保存した記録を採点し直す。基準は緩めない（1 節）。

## 7. 回数 / Number of runs

- n=3 は当たりを付けるための探索。採用を決めるのは、2 節・3 節の規則で 6 回に増やした比較か、3 回で差がはっきりした比較。
- 調整に使った課題とは別に、評価用の課題を分けて持つ（同じ課題で調整と評価をしない）。
