# structure — 構造の観点 / Structure lens

変更を、下の汎用の項目と、プロジェクトのリファクタリングのカタログ（`profile.md` の `lenses.structure.catalog`。無くてよい）に照らして読み、
構造の問題（code smell）を**名前つき**で指摘し、取るべき手当て（move）を示す。挙動の問題（バグ）はこの観点では扱わない。
Read the change against the generic items below and the project's refactoring catalog (optional), name each smell, and propose the move. Bugs are out of scope.

## 基準 / The rubric

- **判定の基準は、下の項目とプロジェクトのカタログだけ。** 記憶にある smell の一覧は使わない。カタログの定義と、そこが指す根拠（各 smell の置き場所）を使う。
  The rubric is the items below plus the project's catalog; never rely on a list kept in memory.
- **カタログを先に疑う。** 順番はカタログの並び順（優先度が書いてあればその順）。そのあとで、下の項目のうちカタログに無いものを疑う。
  Suspect the catalog first, in its order; then the items below that the catalog lacks.
- **カタログが勝つ。** 同じ名前の smell がカタログにあれば、カタログの定義を使う。名前が違っても同じ匂いを指していれば、カタログの名前で指摘する。
  The catalog wins: same name → its definition; same smell under another name → its name.

## 項目 / Items

カタログが無くても、この 17 個は疑う。「手」は Fowler の手の名前。「放置」に当たれば指摘しない。 / Always suspect these seventeen.
**行き先は、規則を持つ型。** 関数の切り出しや移動は途中の手。規則が型の中に収まり、正しくない値を作れなくなったところで終える。
データだけの型と外の検証の関数の組は、まだ途中。型は言語の形でよい（クラス、型と作る関数を置いたモジュール、構造体と `impl`）。
The destination is a type that owns the rule; a data-only type plus an outside validator is still halfway.

型が足りない・痩せている / Missing or anemic types:

| smell | 疑うところ | 手 | 放置 |
|---|---|---|---|
| Primitive Obsession | 意味と規則を持つ値が素の文字列や数値のまま | Replace Primitive with Object（作るときに確かめる型にし、規則の関数を型へ） | 規則も意味も無い値 |
| Data Clumps | いつも一緒に渡される値の組 | Introduce Parameter Object、組を使う規則は Move Function で型へ | まとめると不要な依存が増える |
| Data Class | データだけの型で、その規則はほかに散っている | Move Function で規則を型へ。Encapsulate Record で外から書き換えさせない | 境界を渡るだけの形（応答・行） |
| Feature Envy | ほかのモジュールのデータばかり読む関数 | Move Function でデータを持つ型へ（一部なら Extract Function してから） | 意図して差し替えている |
| Message Chains | `a.b().c()` とほかの型の中をたどる | Hide Delegate、たどった先の計算はその型へ | 中継だけの型が増える |
| Wrong Direction | 内側（規則・型）が外側（画面・API・保存・外のサービス）を import する | Move Function / Move Field で内側に置き、外から内を呼ぶ | — |

兆し（下に足りない型があることが多い。持つべき型を先に決める） / Indicators — decide the owning type first:

| smell | 疑うところ | 手 | 放置 |
|---|---|---|---|
| Duplicated Code | 同じ規則や計算が 2 か所 | 持つべき型に 1 つ置き、両方から呼ぶ | 形は同じでも変わる理由が違う |
| Shotgun Surgery | 1 つの変更で、多くの場所を少しずつ直すことになる（差分そのものがそうなっている） | Move Function / Move Field で 1 つの型に集める（無ければ Extract Class） | 層をまたぐ機能を各層に 1 か所ずつ足す |
| Divergent Change | 1 つのモジュールが関係のない理由で何度も変わる | Extract Class / Split Phase で理由ごとに分ける | 理由が実際は 1 つ |
| Long Function | いくつものことを順にする関数、大きすぎるモジュール | 段ごとに Extract Function し、扱うデータの型へ Move Function | 1 つのことだけをする長い関数 |
| Mysterious Name | 目的を語らない名前 | Rename。名前が付かなければ切り方を疑う | 慣例の短い名前 |

要らないもの / Dispensables:

| smell | 疑うところ | 手 | 放置 |
|---|---|---|---|
| Dead Code | 使われない変数・引数・関数・分岐。テストからしか呼ばれないものも | Remove Dead Code・Remove Parameter。テストだけが呼ぶものは消す候補として報告 | 公開ライブラリの API |
| Speculative Generality | 今の呼び出し元が使わない抽象・引数・設定（実装 1 つのインターフェース、渡されない引数） | Inline Function / Inline Class / Remove Parameter で要る形まで戻す | 公開ライブラリで使う人がいる |

エージェントが次に読む前提（見つけた道をそのまま使うので、道が増えると誤りも増える） / Agent-reader smells:

| smell | 疑うところ | 手 |
|---|---|---|
| Two Ways | 同じことをする道が 2 つ（関数・経路・設定・名前の違う同じ働きの型） | 1 つに寄せ、もう一方は消すか呼ぶだけにする |
| Leaky Internals | 内部を外から import できる（テストのためだけの export も）、ほかの内部の値を直接読む | 公開をやめ、外から見える入口で確かめる |
| Hand-Synced List | 片方を変えたら手で直す一覧（定数と分岐、一覧と文書） | 一方から導くか、型で漏れを止める |
| Split Ownership | 1 つの規則や状態を 2 つのモジュールが書き換える | 持ち主を 1 つに決め、ほかはそれを呼ぶ |

## 読み方 / How to read

- **変更そのものは差分から読む。** / Read the change itself from the diff.
- **周りを確かめるときは、ファイルを開かずに、前後の行を付けた検索で必要な行だけを見る**（`grep -n -C 3` の類い）。
  ファイルを開くと、そのフォルダを対象にしたプロジェクトの規約がまとめて読み込まれることがある。ファイル全体が要るときだけ開く。
  Check surroundings with a context search, not by opening files — opening one can pull in folder-scoped rules. Open a whole file only when needed.
- **確かめたいことを先に洗い出し、検索は 1 回の往復でまとめて出す。** 差分を読み終えたら、疑っている smell ごとに「どこを見れば決められるか」を挙げ、
  その検索をすべて同じ往復で行う。結果を見て追加で確かめるのは、多くても 1 往復まで。
  List what you need to confirm, then send all those searches in one turn; allow at most one follow-up turn.
- **確かめずに判断しない。** 「別の場所が同じ規則を持っている」「型がすでに持っている」と指摘するなら、その場所を検索で実際に見てから書く。
  Before claiming another place already holds the rule, look at it.

## 判定の心得 / How to judge

- **具体的な手当てが言えない指摘はしない。** 一般論ではなく、**その行がなぜその smell か**を 1〜2 行で示す。
  No finding without a concrete move; say why this line is that smell.
- **「移しただけ」を疑う。** 処理を関数やファイルに移しても、別の型の中身を読み続けているなら、責務は動いていない（Feature Envy が残っている）。
  Suspect "moved, not re-homed": extracted code that still reads another type's internals.
- **同じ知識が 2 か所にないか。** 「〜層でも防御」のようなコメントは、重複の目印になりやすい。
  Look for the same rule in two places; defensive "also checked here" comments often mark it.
- **確信度を付ける**（高 / 中 / 低）。低いものは「観点」として軽く出す。
- **誤検出を出さない。** 指摘の数より、指摘の正しさを優先する。
  Prefer precision over count.

## 指摘の形 / Finding format

指摘ごとに、この形で書く（優先度の高い順）:

```
### [<smell 名>] — <file>:<line>  (確信度: 高/中/低)
- 何が問題か: <その行がなぜその smell か。1〜2 行>
- 提案する move: <手の名前と、規則を持つことになる型。具体的な手当て>
- 根拠: <カタログのファイル、または lenses/structure.md> → "<smell 名>"
```

`<smell 名>` は、カタログの見出しか上の項目の名前をそのまま使う。 / Use the catalog's or the items' own smell names.
