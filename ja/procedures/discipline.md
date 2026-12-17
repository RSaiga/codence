# discipline — 共通の規律

どの入口からも最初に読む。ここに書いた条件を満たさないときは、先に進まずに止まる。

**互いに依存しない読み込みとコマンドは、1 回の往復でまとめて行う。** 往復のたびに、それまでの文脈をすべて読み直すことになる。
キットのファイル（手順・観点・見本）は Read で読む。複数あれば、同じ往復で Read を並べる。シェルの `cat` でまとめない（プロジェクトの外にあるので、許可を求められて止まる）。

**読む量を絞る。** 場所を探すときは、まず検索（grep の類い）で絞り、要るファイルだけを開く。周りを確かめるときは、前後の行を付けた検索で足りることが多い。
ファイルを開くと、そのフォルダを対象にしたプロジェクトの規約がまとめて読み込まれることがある。一度読んだ規約や手順は、読み直さない。

**ユーザーが読む文は、すべて profile の `language` で書く**。道具の呼び出しの合間に書く短い文（分かったこと、次にすること）、問い、報告のどれも、地の文まで含めて（`ja` なら日本語）。このキットや観点の答え、道具の出力が英語でも変わらない。合間の文も例外ではなく、前の文を別の言語で書いてしまっても、それに続けない。決まった形の行（見出し、`Problem:` などの項目名、最後の行）は、手順が書いたとおりの英語のままにする。そこに埋める中身と、その周りの文は、すべて profile の `language` で書く。

**報告の文では、記号や内部の名前を説明なしに使わない。** シナリオの `A<n>`、判断の `D<n>`、項目の印、手順やファイルの名前を文で初めて出すときは、
何のことかを短く添える（例: 「A2（日付を送らずに読み終えた本を数えるシナリオ）」）。手順が決めた報告の形（コードの塊の行、「Done:」などの行）は、
省かず、形も変えずに書き、説明はその外の文に書く。

## 動く条件

1. **プロジェクトの根元を決める。** `git rev-parse --show-toplevel` の結果。Git の管理外なら現在のディレクトリ。
   サブディレクトリで呼ばれても、根元のものを使う。worktree では、その worktree の根元を使う。
2. **`<根元>/.codence/profile.md` を読む。** 無ければ「このプロジェクトはまだ設定されていない。`init` で設定できる」と伝えて止まる。
3. **`<根元>/.codence/config.yaml` を読む。** 無ければ 2 と同じく止まる。
4. **必須の項目を確かめる。** 欠けている・値が読めない項目があれば、**どのファイルのどの項目か**を示して止まる。推測で補わない。

| ファイル | 必須の項目 | 値 | 要る入口 |
|---|---|---|---|
| `profile.md`（先頭の YAML） | `language` | 報告に使う言語（例 `ja`, `en`） | すべて |
| | `diff_base` | 差分の基準にするブランチ | すべて |
| | `code` | 実装のファイルとみなすパターンの一覧 | すべて |
| | `lenses.<観点>.catalog` | `config.yaml` の `lenses` に挙げた観点ごとの、判定の基準のファイル（根元からの相対パス）。**この表でこの行だけは任意:** `profile.md` に項目が無い観点、値が空の観点は、読む基準のファイルが無いだけである（汎用の項目は観点のファイルにある）。それを理由に止まらない。`acceptance` は要らない（基準はシナリオの出典） | すべて |
| | `tdd.suites` | テストのスイートの一覧（`tdd.md` の「プロジェクトの情報」） | TDD の入口、`refactor` |
| `config.yaml` | `runner` | `inline`・`subagent`・`command`（`review-more.md`「別の文脈で動かす」。`subagent` は任意で `runner_mode`（`parallel`・`combined`、既定は `parallel`）と `runner_model`、`command` は必須の `runner_command`（引数の配列）と任意の `runner_mode`） | すべて |
| | `lenses` | 使う観点の一覧（`structure`・`acceptance`・`security`・`concurrency`・`isolation`・`alerting`・`logging`・`datamodel`）。`[]` なら観点を使わない（`review` は観点が無いと伝えて止まる）。`acceptance` は常に新しい文脈で動かす（`runner` に関わらない） | すべて |
| | `commit` | `never` / `on-request` / `on-green` | すべて |
| | `commit_language` | コミットメッセージの言語（例 `ja`, `en`） | TDD の入口 |

任意の項目: `profile.md` の `examples`（言語パックの名前か、その一覧。`typescript`・`rust`・`go`・`python`・`java`・`php`・`ruby`・`csharp`・`none`）、`config.yaml` の `backlog`（`file`・`none`。既定は `none`。`plan.md`「ストーリーに分ける」）、`router`（`none`・`inert`。既定は `none`。`review-more.md`「観点を選ぶ」）、`commit_style`（`conventional`・`history`。既定は `conventional`。`commit.md`）、`second_opinion_commands`（引数の配列の一覧。`--second` で使う別の AI の候補。`second-opinion.md`）、`lints`（入れた lint の一覧。キットの `comments`・`fixed-wait`・`conditional-assert`・`test-env` と、プロジェクト自身の規則を `.codence/lints/project/` に置く `project`。既定は空。中身は `.codence/lints/` にあり、`tdd.checks` から足した行だけに走る。`init.md`、`lint.md`）、`on_doubt`（`stop`・`log`。既定は `stop`。`tdd-cycle` だけが使う。その回の依頼が「止まらずに」「朝まで」のように止まらずに回すことを明示すれば `log`、「迷ったら止まって」なら `stop`（優先順位の 1）。`unattended.md`）、`diagram`（`off`・`on`。既定は `off`。`tdd-plan` と `review` だけが使う。**図が要る**のは、呼び出しに `--diagram` があるとき、依頼が図を求めているとき、この項目が `on` のとき。依頼が「図なしで」のように描かないことを明示すれば、項目が何でも要らない（優先順位の 1））。言語パック（キットの `examples/`）は、無ければ `none`。

`profile.md` の YAML の後ろの本文は、このプロジェクトについての自由なメモ。手順が参照を指示したときに読む。

## 規律の優先順位

1. ユーザーのその場の指示
3. プロジェクトのルール（`profile.md` が指すもの）
4. このキットの規律

## 観点の約束

- **読むだけ。** 観点を実行しているあいだは、ファイルを書かない。Git の状態（ブランチ、index、コミット、stash）を変えない。書き込みをするコマンドを実行しない。
- **基準のファイルが自動で読み込まれるなら、自分で開かない。** `lenses.<観点>.catalog_auto_loaded: true` のときは、
  先に対象の変更したファイルを 1 つ開く（どのみち読むもので、開いたときにカタログが読み込まれる）。そのあとも文脈に無ければ、そのときだけ開く。
- **返し方を固定する。** 観点の手順が決めた見出しの形で指摘を書き、最後の行を `## LENS CLEAN`（指摘 0 件）か `## LENS FINDINGS <count>` にする。
  `acceptance` はこれに `## LENS UNVERIFIED <count>` と `## LENS STOPPED` が加わる（`lenses/acceptance.md`）。
- 報告は `profile.md` の `language` で書く。
