# review — 観点で変更を読む

`discipline.md` の「観点の約束」のとおり、読むだけで進める。直すことはしない（直すのは refactor の手順の仕事）。

`config.yaml` の `lenses` が空（`[]`）なら、使う観点が無いと伝えて止まる。

## 1. 対象を決める

呼び出しに対象の指定（ブランチ名・コミットの範囲・プルリクエストの URL・ファイルかディレクトリ）があれば、`review-more.md` の「対象の指定」に従う。
With a target given (branch, range, pull request URL, files), follow "対象の指定" in `review-more.md`.

- 指定がなければ、作業中の変更を対象にする。
  設定を読んだ次の往復で、次の 3 つを**まとめて**行う（`router: inert` のときは 3 つ目のコマンドだけを先に実行し、観点のファイルと基準のファイルは
  2 で選んだ観点の分だけ、そのあとでまとめて読む。読んでから飛ばしても節約にならない）:
  - `config.yaml` の観点ごとに `lenses/<観点>.md` を読む。
  - 観点ごとの基準のファイル（`profile.md` の `lenses.<観点>.catalog`）を読む。`catalog_auto_loaded: true` の観点は除く。
    `profile.md` の `examples` が `none` 以外なら、挙げた言語パックごとに、キットの `examples/<言語>/<観点>.md` を読む（直し方の見本。要件ではない）。
    見本があるのは `security`・`concurrency`・`isolation`・`alerting` だけ。ほかの観点の見本は探さない（探す 1 回が無駄になる）。
    言語パックが複数あるときは、対象のファイルの言語に合うものだけを読む（変更が TypeScript だけなら `typescript` だけ）。
  - 次の 1 つのコマンドを、**このとおりに**実行する（最後の `---` のあとが作業ツリーの指紋。追跡外のファイルも含む）。
    形を変えない。波括弧・`xargs`・リダイレクトを足すと、実行の前に許可を確かめられず止められることがある。
  ```
  git diff --name-only <diff_base>...HEAD; echo ---; git diff --name-only; echo ---; git diff --name-only --cached; echo ---; git ls-files --others --exclude-standard; echo ---; git diff <diff_base>; echo ---; git diff HEAD | git hash-object --stdin; git ls-files --others --exclude-standard | git hash-object --stdin-paths
  ```
- **プロジェクトの検査を、変えた行についてだけ報告する。** `profile.md` の `tdd.checks` が `none` でなく、作業ツリーが対象の先頭にある
  （指定なし、または指定したブランチを checkout している）なら、上のコマンドと同じ往復で、`tdd.checks` のコマンドを書いてあるとおりに別に実行する。
  キットを使わずに書かれた変更では、この検査がまだ一度も走っていないことがある。`final-review.md` から呼ばれたときは走らせない（緑の確認で走っている）。
  結果のうち、差分で足した・変えた行（差分の `@@ … +<行>,<数> @@` から分かる）を指すものだけを、要約の「Checks」に書く。ほかの行を指すものは件数だけ書く。
  観点はこの結果を指摘として繰り返さない。プルリクエストの URL のように作業ツリーが対象と違うときは走らせず、要約にそう書く。
- `profile.md` の `code` に当てはまるファイルだけを残す。追跡外の新しいファイルも対象（中身は差分ではなくファイルとして読む）。
  `datamodel` を使うときは、スキーマのファイル（マイグレーション、`.sql`、スキーマの定義）を `code` に当てはまらなくても残し、`datamodel` だけに渡す。
- **変更した行を中心に見る。** 周りの文脈は読んでよいが、変更と関係のない既存のコードは指摘しない。
- 対象が 0 件なら、そう報告して `## LENS CLEAN` で終える。
- 呼び出しに `--second` があれば、`second-opinion.md` の「review で」に従い、別の AI にも同じ対象を読ませて突き合わせる。

## この変更

返事は、4 の結果の 1 行のすぐ後をこの節で始める。何を見ているのかが、指摘より先に読む人に要る。
`final-review.md` から呼ばれたとき、対象がファイルかディレクトリのとき（説明する変更が無い）、対象が 0 件のときは書かない。

- 1 のコマンドと同じターンで、次も走らせる（範囲やプルリクエストを指定されたときは、`<diff_base>..HEAD` の代わりにその範囲）:
  ```
  git branch --show-current; ls .codence/lists; git log --format='%h %s%n%b' <diff_base>..HEAD
  ```
  `ls` にそのブランチのリスト（`.codence/lists/<branch>.md`。ブランチ名の `/` は `-` にする）が出ていれば、次のターンで、そこで読むほかのものと一緒に読む。この節のために読むのはこれだけ。
- 次の 3 つを、合わせて 10 行までで書く。どれも、この実行で読んだものだけから書く。見出しと 3 つの項目名も profile の `language` で書く（決まった項目名ではない）。
  - **修正の内容** — 使う人から見て何が変わったか: 足した・変えた入口、断るようになったもの、返すようになったもの。
    外からは何も変わらない変更なら、そう書き、何を並べ直したのかを書く。
  - **目的** — 1 行と、それがどこに書いてあるか: リストが依頼として書いていること。リストが無ければ、コミットのメッセージが書いていること。
    どちらも無ければ、書かれていないと書く。コードから目的を作らない。
  - **構造** — テスト以外の変更されたファイルがあるディレクトリごとに 1 行（3 個以下ならファイルごと）: 今は何を持つか、ファイルをいくつ足した・消したか、ほかのどれを呼ぶか
    （差分の import の行から）。プロジェクトが決めた向きに逆らう import を観点が見つけていれば、それも書く。
- **図が要るとき**（`--diagram`、図を求める依頼、`diagram: on`。`discipline.md`「動く条件」）は、目的と構造のあいだに **設計** と **コードの案内** の 2 つを足し、`figures.md` の図と一覧を置く。10 行には数えない。
  `figures.md` は、`--diagram` があれば最初のターンで、ほかは 1 のコマンドと同じターンで読む。図が要らなければ、描かず、読まない。

## 2. 観点を選ぶ

`config.yaml` の `router` が `inert` のときだけ、`review-more.md` の「観点を選ぶ」に従う（既定の `none` では、すべての観点を実行する）。
With `router: inert`, follow "観点を選ぶ" in `review-more.md`; otherwise run every lens.

## 3. 観点を実行する

`config.yaml` の `runner` に従う。観点が読んでいるあいだ、誰も書かない。

- **`inline`**（既定）: `lenses` の順に、`lenses/<観点>.md` を読んで同じ文脈で実行する。
- **`subagent`・`command`**: `review-more.md` の「別の文脈で動かす」に従う。
- **終わったら、指紋をもう一度とる。** 1 のコマンドの最後の 2 つ（`git diff HEAD | git hash-object --stdin; git ls-files --others --exclude-standard | git hash-object --stdin-paths`）だけを、このとおりに実行して比べる。変わっていたら、結果を捨てて「読んでいるあいだに作業ツリーが変わった」と報告し、`## LENS STOPPED` で終える。
Run per `runner`: `inline` in this context; otherwise follow "別の文脈で動かす" in `review-more.md`.

`lenses` に `acceptance` があれば、`review-more.md` の「acceptance」に従う。

## 4. まとめる

返事はすべて profile の `language` で書く（`ja` なら日本語）。書き出し、指摘の中身、このまとめのすべて。英語のままにするのは、各指摘の見出し行と最後の行だけ。
返事のいちばん最初の行には、書き出しの見出しよりも何よりも上に、見つかった問題の数（無ければ無いこと）と、ユーザーが決めることがあればそれを書く（`discipline.md`「報告は、プログラムもこのプロジェクトも知らない人が読んで分かるように、短く書く」）。

観点の指摘のあとに、次を書く:

- 短い 1 行で、観点ごとの件数（例: 「構造 2、セキュリティ 0」）。このまとめの文は、どれも短く、一つのことだけを言う。
- Checks（1 で走らせたときだけ）: 変えた行を指す結果を 1 行ずつ `<file>:<line> <rule> <message>`、ほかの行を指すものは「N on unchanged lines left out」。
  検査の結果は `## LENS` の合計に数えない。
- 「挙動を変えずに直せるもの」と「設計の判断が要るもの」の区別
- security・concurrency・isolation・alerting の確信度「high」は正しさの問題として、**落ちるテストを書くところから**（`tdd-red`）直すことを勧める。「medium」「low」は報告だけ。
  直すのはこの手順の仕事ではない（読むだけ）。
- 指摘が 0 件なら「構造的な指摘なし」のように**はっきり書く**。無理に絞り出さない。

最後の行は、実行した観点を合わせて 1 つ（飛ばした観点は、その前の行に「skipped: …」と書く）: どれかが `STOPPED` なら `## LENS STOPPED`、指摘があれば `## LENS FINDINGS <total>`、
`UNVERIFIED` だけなら `## LENS UNVERIFIED <total>`、それ以外は `## LENS CLEAN`。
