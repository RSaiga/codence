# update — キットを最新にし、設定を合わせる / Update the kit and the settings

書いてよいのは `<根元>/.codence/` の中だけ（`init.md` と同じ）。すでに決めてある値は変えない。
Write only inside `<root>/.codence/`, and never change a value already chosen.

1. **根元を決める**（`discipline.md` の「動く条件」の 1）。
2. **キットを最新にする。** 根元の `README.md` の「Update」に、道具ごとの更新のコマンドと、読み込み直しのしかたがある。
   - 根元の `.claude-plugin/plugin.json` の `version`（走っている版）と、公開されている最新の版
     （`https://raw.githubusercontent.com/RSaiga/codence/main/.claude-plugin/plugin.json` の `version`）を比べる。取れなければ、そう書く。
   - その節の道具のうち、このマシンにコマンドがあるもの（`command -v <コマンド>`）をすべて挙げ、それぞれの更新のコマンドをまとめて示し、ユーザーの了承を得て実行する。
     走っている道具が最新でも、ほかの道具は古いことがあるので、版を比べた結果にかかわらず全部示す。最新の道具では何も変わらない。了承が無ければ走らせずに 3 へ。
   - 走っている版が最新より古かったなら、ここで止まる。走っている手順は古い版のままなので、その節の読み込み直しのあとで update をもう一度呼ぶよう伝える。
     ほかの道具は、次のセッションから新しい版になると伝える。走っている版が最新なら 3 へ。
   Offer the update commands from "Update" in README.md for every tool installed on this machine, whatever the running version, and run them with consent.
   If the running kit was behind, stop: the running procedure is still the old one; ask for a reload and another update. Otherwise go on.
3. **設定があるか確かめる。** `profile.md` も `config.yaml` も無ければ、`init` を案内して止まる。片方だけなら、無いほうは `init.md` の 3 で下書きする。
   With no settings, point to `init` and stop.
4. **雛形と比べて、案を作る。** 根元の `templates/profile.md`（front matter）と `templates/config.yaml` を、`.codence/` のファイルとキーで比べる。
   - **雛形にあってファイルに無いキー:** `init.md` の 3 の決め方で、プロジェクトを読んで値の案を作る（推測で作らない。分からなければ空のまま）。
     動き方を選ぶキー（`on_doubt`・`router` など）は雛形の値にする。それが今の動きと同じ既定の値なので、何も変わらない。
   - **選べるものが増えたキー:** `lenses` と `lints` で、雛形の注記やキットにあって、まだ選んでいないもの（新しい観点など）は、
     `init.md` の 3 の目安で「入れる案／入れない案」と根拠を書く。足すのはユーザーが選んだものだけ。
   - **ファイルにあって雛形に無いキー:** 消えたか名前が変わったものとして一覧にする。移し先が雛形の注記から分かれば案に書く。黙って消さない。
   - **形が変わった値**（雛形は一覧なのに 1 つの値など）: 雛形の形に直す案にする。中身は変えない。
   - **キットから写したファイル:** `lints` を入れていれば、`.codence/lints/` の写しをキットの `lints/` と比べ、違えば写し直す案にする。
   - 残すもの: すでにある値、コメント、`profile.md` の front matter のあとの本文。注記のコメントは雛形の新しいものに替えてよい。
   Draft missing keys as init would; behaviour switches take the template's value (today's default). Newly offered lenses and lints are proposals with evidence. Unknown keys are listed, never dropped silently. Keep every chosen value and the notes.
5. **差分を見せ、了承を得てから書く。** 了承のあとで `lints` を新しく入れるなら、`init.md` の 4 のとおり写す。案に何も無ければ、そう伝えて終える。
   Show the diff; write only after the user agrees.
6. **報告する。** 道具ごとのキットの版（更新のコマンドの出力から）、足したキーと値、空のままのキー、ユーザーが決めること（選ばなかった観点・消えたキー）。
   Report the version, what was added, what is still empty, and what the user still decides.
