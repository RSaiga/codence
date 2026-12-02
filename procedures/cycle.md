# cycle — リストが尽きるまで回す / Run the loop until the list is done

`accept.md`・`red.md`・`green.md`・`refactor.md`・`commit.md` を、決まった順に実行する。段階の境界は越えるが、各段階の規律は緩めない。
単層のリストなら内側のループだけ、二重ループのリストならシナリオごとに外側と内側を回す。
Runs the stage procedures in order. Crosses stage boundaries only; every stage keeps its rules.

**コミット:** `config.yaml` の `commit` が `on-request` なら、この入口を呼んだことがコミットの依頼にあたる。`never` なら、コミットの段階では
コミットせず、ステージするファイルとメッセージの案を報告に残して**先へ進む**（止まらない）。
With `commit: never`, commit steps record a proposal in the report and the loop continues.

**判断に迷ったら止まる方を選ぶ。** 回しきることは目的ではない。 / When in doubt, stop.
ただし `on_doubt` が `log` の回は、`unattended.md` に従う（戻せないものでは止まり、ほかは決めて進むか保留して次へ進み、判断の記録に残す）。
With `on_doubt: log`, follow `unattended.md` instead.

## 始める前 / Before the loop

最初の往復で、`discipline.md`・`tdd.md`・この手順・各段階の手順と設定をまとめて読む（`discipline.md` の「まとめて行う」）。
次の往復で、リストと `tdd.rules` の規約（`on_doubt` が `log` なら `unattended.md` と判断の記録も）を読み、`git status` と `git log --format='%h %s' <diff_base>..HEAD` を見る。どれもループの中で読み直さない。

1. **リストを確かめる**（`tdd.md`「テストのリスト」）。無い・書けない → 止まる。全部終わっている → 緑を確かめて「完了」と伝えて止まる。
2. **最初が緑であることを確かめる。** リストが触る範囲の `fast` のスイートを全体で走らせる。`tdd.known_failures` に名前のある失敗だけを除き、
   それ以外が落ちていれば、何が落ちているかを報告して**止まる**（直すのはこのループの仕事ではない）。
   作業と関係のない差分が作業ツリーにあれば、それも報告して止まる。
   `speed` の無いスイートもここで全体を走らせ、かかった時間で決める（1 分以内なら `fast`）。決めた値は 3 の宣言に書き、`profile.md` は書き換えない。
   Start green: run the fast suites; anything failing that is not a named known failure means stop.
   A suite without `speed` runs here too; its time decides it (within a minute is fast), stated in the declaration, not written to the profile.
3. **走らせ方を 1 行で宣言する**（どのスイートを毎回全体で、どれを絞って走らせるか。二重ループなら、外側はスタックを動かしたまま 1 本ずつ）。
   ループの中ではそれに従い、測り直さない。

## 内側のループ / The inner loop

項目ごとに、未着手が無くなるまで（二重ループでは、進行中のシナリオの内側が尽きるまで）:

1. **red** — `red.md`。
2. **green** — `green.md`。「足すだけでは通せない」で止まったら、止まらずに `refactor.md` の type 2 を行う（テスト 1 本を消し、構造だけを直し、項目は `[~]` のまま）。
   緑を確かめたら、消したテストを同じ中身のまま戻し、構造のファイルだけを add した `refactor` のコミットと、戻したテストを走らせて落ちるのを見ることを、1 回のコマンドで続けて行う。
   red からはやり直さず、そのまま green に戻る。同じ項目で 2 度目の type 2 に当たったら止まる。
   When green stops for type 2, run refactor type 2; once green, put the test back verbatim, then commit the structural files and watch the test fail in one command, and return to green. A second type 2 on the same item stops.
3. **コミット（振る舞い）** — `commit.md`。`feat` か `fix`。直前の green の結果を緑の確かめに使い、`slow` の全体はループのあとで 1 回にする。
4. **refactor** — `refactor.md`。直すものが無ければ何もしない。
5. **コミット（リファクタ）** — 4 で変えたときだけ。`refactor`。空のコミットを作らない。
6. **次の項目へ。** 前の項目の気づきを持ち越さない。

`[pin]` の項目は、red のあと 2〜5 を飛ばし、`test` の 1 コミットにする（`commit.md` がコミットを許すとき）。

単層のリストは、これをリストが尽きるまで回して「抜けたら」へ進む。

## 二重ループ / The double loop

シナリオを**1 本ずつ**、上から順に回す。シナリオをまとめて処理しない。

1. **外側を書いて落とす** — `accept.md` の A。シナリオを進行中のタグ付きで書き、振る舞いで落ちるのを見て `[~]` にする。
   書いたシナリオ（と step・補助）を `test` の 1 コミットにする（進行中のタグは既定の実行から外れるので、全体は緑のまま）。
2. **最初の通り道なら** — `green.md` の最初の通り道。外側の 1 本だけで全部の層を最も薄くつなぐ。内側のテストは書かない。
   緑になったら `feat` の 1 コミット。直すものがあれば `refactor.md` で直して `refactor` の 1 コミット。3 へ。
   **それ以外なら** — 内側のループを、このシナリオの内側が尽きるまで回す。3 へ。
3. **外側を走らせる** — `accept.md` の B。
   - 赤: 最初の通り道なら、まだつながっていない層を直しに 2 へ戻る。それ以外なら、失敗が示す足りない振る舞いを内側に 1 件だけ足して、内側のループへ戻る。
   - 緑: 受け入れの観点をかける（`accept.md`。`FINDINGS` なら、足した 1 件を持って内側のループへ戻る）。
     `CLEAN`・`UNVERIFIED` なら、進行中のタグを外し、既定の実行で選ばれて通ることを確かめ、`[x]` にする。続けて `refactor.md` の外側の棚卸しを行う。
     タグを外した変更と、棚卸しで消したテストを `test` の 1 コミットにする。
4. **次のシナリオへ**（1 に戻る）。シナリオが尽きたら `accept.md` の C を行い、開き直したシナリオがあれば、その内側のループへ戻る。

## 止まる条件 / When to stop

どれかに当たったら、その場でループを抜けて報告する。避けて進めない。
- リストを書けない。最初が緑でない。作業と関係のない差分がある。
- 受け入れの観点: 起動できない、`STOPPED`、3 回目でも `FINDINGS`。
- 外側: 直しても振る舞いで落ちない（step や準備の問題が解けない）。スタックが用意できない。ポートが他のプロセスに使われている。走らせ方が 0 件を選ぶ。
  失敗が、どのシナリオにも無い振る舞いを求めている。同じシナリオで同じ失敗が続いて進まない。
- red: 出典が無い・読めない・実際と食い違う。直しても意図した理由で落ちない（前の項目や共通の仕組みですでに成り立っていると示せる場合を除く。`red.md` の 6）。
- green: テストが間違っていると判断した。同じ項目で 2 度目の「足すだけでは通せない」。1 つの責務に収まらない（最初の通り道を除く）。**既存のテストが落ち、リストに載っていない。**
- refactor: 振る舞いや期待値を変えないと直せない。バグを見つけた。
- コミット: 赤のまま。フックが落ちる。触っていないファイルを切り分けられない。
- 同じ項目で 2 周しても進まない。
- 観点の読み直し（`final-review.md`）: 観点が `STOPPED`、3 周目のあとも直すものが残る、同じ指摘が 2 回直しても残る、設計の判断が要る（`on_doubt` が `stop` のとき）。

## 抜けたら / After the loop

理由を問わず（回しきった・止まった のどちらでも）、順に行う。
1. **自分が起動したスタックを止める**（`tdd.md`「スタック」）。止めたことを報告に書く。
2. **触った範囲のスイートを（`slow` も）全体で走らせる。**
3. **二重ループなら、触った受け入れテストを、データを空にした状態から走らせ直す**（`tdd.stack` の `reset` のあとに起動し直し、`run_default`。終わったら止める）。
   進行中のタグが残っているシナリオは対象にしない。動かしたままのスタックでデータの残りに助けられていた取りこぼしを、ここで拾う。

赤なら、コミットを取り消さず、どの変更が原因かを報告して止まる（直すのは次の red の仕事）。

緑なら、続けて:
4. **文書のずれを直す。** テストもビルドも読まない文書（README、エージェントのルール、ツールの説明など）は、ずれても何も落ちない。
   このブランチで変えた・消した名前（関数・コマンド・パス・環境変数・設定の項目・ポートなど）を、リポジトリ全体で 1 回の検索で探す（言語で絞らない）。
   - 直すのは**古い事実**だけ（消えた名前、動いたパス、そのままでは失敗するコマンド）。直したら `docs` の 1 コミットにする（`commit.md`）。
   - 文書の規範（〜する・〜しない）とコードが食い違うものは、文書が古いのではなくコードの側の問題。書き換えずに報告する。
   Grep the whole repo for names this branch changed or removed; fix only stale facts in docs (one `docs` commit), and report — never rewrite — rules the code contradicts.
5. **観点で読み直して直す。** `final-review.md` を読み、そのとおりに行う（ブランチの変更の全体を、新しい文脈で、`acceptance` を除くすべての観点で読み、
   指摘を確信度に関わらず直すか退ける。直すものが無くなるまで、3 周まで）。止まった理由が「リストが尽きた」ときだけ行う。
   Then follow `final-review.md`: read the whole branch with every lens in a fresh context and fix or dismiss every finding, up to three rounds. Only when the list ran out.

## lint にできる候補 / Lint candidates

抜けたら（回しきった・止まった のどちらでも）、同じ直しを繰り返していないかを見る。繰り返した直しは、手順や規約の文ではなく構造・型・lint のルールにすると、次からは読まなくても止まる。
After the loop, look for a fix made more than once; a repeated fix belongs in the structure, a type or a lint rule, which stop it without being read.

1. **材料は 2 つだけで、どちらも文脈にある。** この実行で refactor と受け入れの観点が直したものと、「始める前」に見た件名のうち `refactor` のコミット。
   **数える:** 始める前に見た `refactor` のコミットの件数 + この実行で直した件数。**2 に満たなければ、ここで終わる。** 2 以上なら、始める前のコミットを `git show` で読んで、同じ形の直しかを確かめる
   （始める前のコミットだけで 2 件ある場合も、この実行で直していなくても確かめる）。
2. **候補にするのは、同じ形の直しが 2 回以上あるものだけ**（同じ呼び出し・import・型・書き方を、同じ置き換え先に直した）。
   「長い関数」「名前が意図を語らない」のような、判断の要るものは候補にしない。
   **塞ぐ段は、上から順に考え、届く一番上の段で書く。**
   - 構造: 誤りを書けない形にする（置き換え先を通らないと値を作れない、呼ぶ側でしていたことを呼ばれる関数の中でする）。
   - 型: 置き換え先を通した値しか受け取らない型にする（例: 確かめ済みの値の型を、保存する関数の引数の型にする）。
   - lint: 字句や構文の形で見つけられる（特定の関数の呼び出し、モジュールの import、型の使用）なら、設定だけのルールにする（3〜5）。
   構造か型の段の候補は、変える場所（足す型か関数と、引数や中身を変える関数の名前）と、過去の誤りがどこで型の不一致や書けない形になるかを書く。
   コードは書かない（入れると決まったら refactor で回す）。上の段で塞げても、すぐ入れられる lint の段があれば並べてよい。
   **候補が無ければ、報告にも何も書かない**（「候補なし」とも書かない。候補をひねり出さない）。
3. **lint の段の候補があるときだけ、言語に合わせて書き方を決める。** 根元の lint の設定ファイルで道具を決め、キットの `examples/<言語>/lint.md` を読んで
   （`profile.md` の `examples` に関わらず、その言語のものを読む）、その道具の設定だけで書けるルールにする。
   置き換え先そのもの（時刻を取る関数の中など）は除外として書く。設定だけで書けなければ、そう書く。lint の道具が無ければ、道具が無いことを書く。
4. **今ある違反を数える。** そのパターンを 1 回の検索で数え、件数と場所を添える（多ければ先頭の数件と件数）。
5. **提案したルールを、過去の実際の誤りに当てて確かめる。** 止まるのを見たことのないルールは、何も守っていないかもしれない。
   設定ファイルは書き換えず、道具のコマンドの引数でルールを渡し（ESLint なら `--rule`）、直す前のコミットのファイル（`git show <直す前>:<パス>` を標準入力で渡す）と、
   除外した置き換え先に走らせる。直す前のファイルで違反が出て、置き換え先で出ないことを、1 回の往復で確かめる。
   道具が入っていない・引数でルールを渡せないなら、走らせずにそう書く。止まらなかったら、ルールを直してから載せる（直せなければ載せない）。
6. **書き換えない。** lint の設定もリストも変えない。入れるかどうかはユーザーが決める（`tdd.md`「項目を勝手に足さない」）。
   入れると決まったら、ルールの追加も同じ規律で回せる: 今の違反で lint が通るのを見る → ルールを足して止まるのを見る → 違反を直す。
Use only what is already in context (this run's fixes and the refactor subjects seen before the loop); with fewer than two fixes, stop here and write nothing.
Candidates need a fix repeated at least twice. Choose the highest level that rules it out: structure (the mistake cannot be written),
then a type (only the replacement's output is accepted), then lint (a syntactic pattern); for structure or type, name what changes and
where the past mistake would fail, writing no code. For a lint candidate, pick the tool from the root lint config,
read the kit's `examples/<language>/lint.md`, write a configuration-only rule with the replacement exempted, count today's violations,
run the rule (passed as an argument, config untouched) on the file as it was before a past fix and on the exempted replacement,
and change nothing: the user decides.

## 報告 / Report

冒頭に走らせ方の宣言を 1 行。二重ループならシナリオごと、内側は項目ごとに 1 行に詰める:
```
[A<n>] <シナリオ名>（最初の通り道ならそう書く）
  外側 red:  FAIL（<落ちた箇所>） / commit: <hash> <件名>
  [<i>/<m>] <振る舞い>
    red:      <テスト名> → FAIL（<理由>） / 出典: <どこから>
    green:    <触ったファイル> → PASS
    commit:   <hash> <件名>
    refactor: <直した構造 or「直すものなし」>（commit があれば hash）
  外側:      FAIL → 足した項目: <…> / PASS → タグを外し、棚卸し: <消したテスト or なし>
  commit:    <hash> <件名>
```
単層なら `[A<n>]` の行を省き、項目のブロックだけを並べる。最後に必ず:
```
完了: シナリオ <n> 本・内側 <m> 件 / 残り: シナリオ <n'> 本・内側 <m'> 件（止まった項目が [~] のままか [ ] に戻したか）
コミット: <hash と件名>（commit: never なら、コミットの案）
全体の実行: <抜けたあとの全体の実行と、空のデータからの受け入れテストのコマンドと結果>
文書:      <直した古い事実と commit、報告だけのもの。無ければ「ずれなし」>
スタック: 停止済み
止まった理由: <止まる条件のどれか。回しきったなら「リストが尽きた」>
```
観点で読み直した回は、`final-review.md` の「読み直し:」「退けた:」の行を足す。
`on_doubt` が `log` の回は、`unattended.md` の「判断:」の行を足す。
lint にできる候補があるときだけ、最後に足す（無ければ何も書かない）:
```
lint にできる候補:
- <直しの形>（2 回: <どの項目・どのコミット>）
  道具: <ESLint など>（<設定ファイル>）
  提案: <設定の断片。除外を含む>
  今の違反: <件数>（<場所>）
  確かめ:   <走らせたコマンド> → 直す前の <コミット>:<パス> で <出た違反>、置き換え先で 0 件（走らせられなければ、その理由）
- <直しの形>（2 回: <どの項目・どのコミット>）  段: <構造 | 型>
  提案: <足す型か関数、引数や中身を変える関数>
  塞がる理由: <過去の誤りが、どこで型の不一致や書けない形になるか>
```
lint の段の候補には上の 5 行を、構造か型の段の候補には下の 3 行を使う。
