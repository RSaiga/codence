# plan — テストのリストを作る / Plan the test list

テストも実装も書かない。書いてよいのは、そのブランチのリスト（`tdd.md`「テストのリスト」の置き場）と、ストーリーに分けたときのバックログ（下の「ストーリーに分ける」）だけ。
承認は待たずに書く（下書きは報告で見せる）。`profile.md`・`config.yaml` は書かない。コミットしない。
Write no code and no tests. The only files you may write are this branch's test list and the backlog; write them without waiting for approval.

## 1. 書く前に確かめる / Before anything

- **すでにリストがあれば、** 中身と進み具合（`[x]`・`[~]` の数）を示し、置き換える・足す・やめるのどれにするかを聞いて止まる。
  依頼に「承認済み」とあっても、それは新しい下書きの承認であって、今あるリストを置き換える承認ではない。`[x]`・`[~]` の項目を黙って消さない。
  If a list exists, show it with its progress and ask whether to replace, extend, or stop. Approval of a new draft is not approval to replace it.
- 対象が依頼に書かれていなければ、作業中の差分とブランチ名から推定し、推定したことを報告に書いて進める。どちらからも推定できなければ、聞いて止まる。

## 2. 材料を集める / Gather

- `tdd.rules` の規約を読む。期待値の出典（依頼、仕様、置き換え元の実装、既存のテストの期待値）を特定する。
- **既存の仕組みを先に探す。** 同じことをしている関数・型・画面を検索し、作り直さずに使えるものを挙げる。
- `tdd.acceptance` があれば、受け入れテストの形式・置き場所・お手本を確かめる。
- **1 つのリストに収まるか確かめる。** 依頼が、外から見て別々に価値のある振る舞いを 2 つ以上含むとき（別々に出せる、別々に止められる）は、
  リストを作る前に「ストーリーに分ける」を行う。収まるなら、そのまま 3 へ。 / If the request holds two or more separately valuable behaviours, split it into stories first.

## 3. 作業の種類とモードを決める / Kind of work and mode

| 作業 | モード | 外側の始め方 |
|---|---|---|
| 新しい機能 | 二重ループ | 先頭のシナリオを `[skeleton]`（最初の通り道）にする |
| 既存の機能の変更 | 二重ループ | 最初の通り道を置かない（既存の経路がそれにあたる） |
| 不具合の修正、画面の流れを変えない小さな変更、1 つの境界だけの変更 | 単層 | 外側を持たない |

- 判断が割れても、聞いて止まらない。外から見える経路が変わるかで一方を選んで書き、選んだモードと理由を 7 の報告に書く。
  If the choice is unclear, pick one by whether the observable flow changes, write the list, and say which and why in the report.
- `tdd.acceptance` が `none` なら、二重ループは選べない。そう伝え、単層で組めるかを示す。
- **既存の機能の変更なら、古い振る舞いを確かめている既存のテストを洗い出す。** 変わる値・文言・条件でテストを検索し、
  変わるものを `[change]`、廃止するものを `[remove]` の項目にする（受け入れテストも同じ）。変わらない振る舞いのテストは入れない。
  漏れると、green で既存のテストが落ちて止まる。
  For a change, search for every test pinning the old behavior and list it as `[change]` / `[remove]`; leave unchanged behavior alone.
- **変更する関数を守るテストが無ければ、** `tdd.md`「テストの無いコードを変えるとき」のとおり、内側の先頭（二重ループなら最初のシナリオの内側の先頭）に
  `[pin]` を置く。固定した期待値のうち変わるものは、そのあとに `[change]` として置く。
  No test guards the function → `[pin]` items first; pinned values the change alters follow as `[change]`.

## 4. 考えて、並べる / Think, then order

急いでリストを出さない。このフェーズの価値は分け方にある。 / Don't rush the list; the value of this stage is the decomposition.

- **外側（二重ループのとき）:** 受け入れ条件を、外から見える具体例にする。1 シナリオ = 1 つの受け入れ例（確かめる振る舞いは 1 つ。それに関係する確かめはまとめる）。主要な行動だけを載せ、
  境界と例外の細かい変種は内側に回す。並べ順は Zero → One → Many。
- **内側:** シナリオごと（単層ならリスト全体）に、ZOMBIES で洗い出す。
  - Z → O → M の順に一般化し、Boundary と Exceptional は意味を持つ段に挟む（末尾にまとめない）。Interface（引数と応答の形）は Zero の項目で決める。
  - 1 項目 = 1 つの振る舞い。各項目に、どの境界のテストか（`tdd.tests` の種類）を書く。種類は `tdd.md`「テストの書き方」の 1 で選ぶ（面の入口から。直接のテストは面を持たないコードだけ）。層ごとに項目を割らない。
    面の入口から作れない入力や分岐は項目にせず、「今回やらない」に届かない分岐の疑いとして理由つきで書く。
    面の入口の確かめ方は、その種類のお手本で分かる。選ぶためにほかのテストやコードを 1 つずつ開いて回らず、要るものは 1 回の往復でまとめて読む。
  - **触る面ごとに、少なくとも 1 項目。** 面は、外から見える応答や表示を確かめる境界（API の応答、画面、外への連携の口など）。
    面は別々に壊れるので、1 つの面が緑でもほかの面は何も守られない。同じ面の裏の層には割らないが、別の面は割る。
    共通の仕組みを直すだけで、ある面が最初から成り立つなら（下の「すでに成り立つ振る舞い」）、その面が共通の仕組みを通ることを確かめている既存のテストを
    「既存のテスト」に名指す。名指せるテストが無ければ、その面の項目を `[pin]` で立てる（最初から緑でよい。その面がつながっていることを守る）。
    One item per surface the change touches: surfaces fail independently. Don't split layers behind one surface; do split surfaces.
    If a shared fix already makes a surface hold, name the existing test proving that surface goes through it; with none, add a `[pin]` item for that surface.
  - **画面だけで止めている制限は、サーバーの面にも項目を置く。** 入力の長さ・形式・権限などを画面が止めていても、API は画面を通らずに呼べる。
    サーバーで断る項目を置く（サーバーがすでに断っているなら、それを守っている既存のテストを名指す）。
    A limit the screen enforces gets a server-side item too: the API can be called without the screen.
  - 1 件目が固定値で通り、次の項目がそれを一般化させるように並べる。
  - 不具合の修正なら、不具合を再現して落ちるテストを先頭に置く。
- **実際に使われる経路に絞る。** 呼ばれていない分岐やパラメータは「今回やらない」に理由つきで置く。
- **出典の無い項目を置かない。**
- **すでに成り立つ振る舞いを項目にしない。** 共通の仕組み（認証のミドルウェア、共通の入力の検証、エラーの変換など）や、前の項目の実装で
  自然に成り立つものは、落ちるテストが書けない。項目にせず、「既存のテスト」の節に、どの仕組みが守っているか（とそのテストの名前）を書く。
  Never list a behaviour that already holds (shared middleware, a previous item); name what guards it under existing tests instead.
  `[pin]` は例外（今の動きを固定するのが目的で、最初から緑になる）。 / `[pin]` is the exception.

## 5. 下書きを見せる / Present the draft

見せるもの: モードとその理由、洗い出した既存のテスト（それぞれ `[change]`・`[remove]`・影響なしと理由。6 の「既存のテスト」の節にそのまま残す）、シナリオ（二重ループのとき）、
内側の各項目（振る舞い 1 文・境界・出典）、今回やらないことと理由、完了の条件、ZOMBIES の網羅（Z/O/M/B/E ごとに、対応する項目か「該当なし」と理由）。

呼び出しに `--second` があれば、見せる前に `second-opinion.md` の「tdd-plan で」に従う（別の AI の指摘と、それへの返答を下書きと合わせて見せる）。

**承認を待たずに 6 へ進む。** 下書きは 7 の報告に載せ、書いたリストと同じ中身にする。
依頼が「書く前に見せて」「承認してから書いて」のように待つことを求めたときだけ、書かずに止まる（`discipline.md` の優先順位の 1）。そのあとの承認の範囲は見せた下書きそのもの。
Go on to 6 without waiting; the report carries the draft. Stop without writing only when the request asks to see the draft first.

## 6. 書く / Write

**ブランチを決める。** 今のブランチが `diff_base` と同じか、ブランチを持たない（detached）ときは、今の位置から新しいブランチを作って切り替える（`git switch -c <名前>`）。
名前は振る舞いから付け、`git branch -a` に見える既存の名前の形（`feat/` などの接頭辞、区切り）に合わせる。作業中の変更はそのまま持ち越す。
同じ名前のブランチがすでにあれば、別の名前にする（既存のブランチに切り替えない）。作れなければ、止まって報告する。
On `diff_base` or detached, create a branch named after the behaviour in the repo's naming style and switch to it; never reuse an existing one.


`tdd.md` の形式で書く。**洗い出した既存のテストは、リストにも残す**（下書きで見せただけでは、次の段階から見えない）。
`## 今回やらない` の前に、次の節を置く。既存の振る舞いに触れない作業でも、何を検索して見つからなかったかを書く:
```
## 既存のテスト / Existing tests
- [change] <path>:<line> 「<テスト名>」 — <どう変わるか>
- [remove] <path>:<line> 「<テスト名>」 — <どの振る舞いを廃止するか>
- 影響なし <path>:<line> 「<テスト名>」 — <なぜ変わらないか>
- 見つからなかった — 検索した語: <…>
```
`[change]`・`[remove]` の行は、振る舞いの項目としても置く（red で書き換える・消す）。
Keep the existing-test inventory in the list itself, with a reason for every "unaffected" entry.

二重ループのときは、`## 振る舞い` の代わりに次の節を置く:
```
## 受け入れシナリオ / Acceptance
### [ ] A1 [skeleton] <シナリオ名> — <受け入れテストのファイル> — 出典: <…>
    Given … / When … / Then …
### [ ] A2 <シナリオ名> — <ファイル> — 出典: <…>
  - [ ] [O/E] <境界>: <振る舞いを 1 文> — 出典: <…>
```
書けなければ（権限、書き込みの失敗）、止まって報告する。

## ストーリーに分ける / Split into stories

1. **振る舞いで分ける。** 1 ストーリー = 外から見える 1 つの振る舞い。前提・きっかけ・結果（外から見えるもの）を 1 行ずつ書く。
   層や作業（画面・API・DB）で分けない。内部の構造の準備だけのストーリーは、直後のストーリーに要る分だけ置き、そのストーリーの直前に並べる。
2. **価値の順に並べる。** 前のストーリーだけで止めても使える順にする（どこで止めても、終えた数に見合う価値が残る）。
3. **名前は振る舞いで付ける。** 段階の番号や作業の順番を名前にしない。
4. **書いて、下書きを報告に載せる**（待つのは 5 と同じく、依頼が求めたときだけ）。書き先は `config.yaml` の `backlog`:
   - `file`: `.codence/backlog.md` に、ストーリーごとに見出し（名前）と、前提・きっかけ・結果、出典を書く。すでにあれば、置き換えずに足す案を聞く。
   - `none`（既定）: どこにも書かず、下書きを報告に残す。
5. **最初のストーリーだけ、続けて 3 以降でリストを作る。**ほかのストーリーは、そのストーリーを始めるときに `tdd-plan` を呼ぶ。
Split by externally observable behaviour (pre-condition, trigger, post-condition), order by value so stopping anywhere still leaves value,
name stories by behaviour, write them to the backlog, then plan only the first story's list.

## 7. 止まる / Stop

「モード / シナリオ n 本 / 内側 m 件 / 今回やらない k 件」と完了の条件、リストの置き場、ブランチ（作ったなら、作ったこと）を報告し、5 の下書きを載せる。
次は `tdd-cycle`（通し）。段階ごとに進めるなら、単層は `tdd-red`、二重ループは `tdd-accept`。

**しないこと / Never:** テストや実装を書くこと、実装の方針を決め込むこと（設計は green と refactor で決まる）、境界や例外の変種を外側に積むこと、
使われていない経路をリストに入れること、出典の無い項目、見せてと頼まれたのに見せる前に書くこと、今あるリストを聞かずに置き換えること、`diff_base` の上にリストを書くこと。
