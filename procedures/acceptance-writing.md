# acceptance-writing — 受け入れテストの書き方 / How acceptance tests are written

`accept` がシナリオと step を書くときに読む。`tdd.md`「テストの書き方」に足す決まりで、プロジェクトの規約が別のことを決めていれば、規約に従う。
Read by `accept` when it writes scenarios and steps. Adds to `tdd.md` "How tests are written"; the project's rules win where they differ.

## シナリオ / Scenarios

1. **1 本のシナリオは、固定の 1 つの道。** 違いは step の言葉に出し、step や補助の中で分岐しない（引数で何をするかを変える、文字列や旗で場合分けする）。
   分岐してよいのは、確かめて早く落とすためだけ。違う振る舞いは、別の step か別の補助の関数にする。
   One scenario is one fixed path: state the difference in the step's wording, never branch inside steps or helpers (except to assert and fail fast).
   ```
   悪い: Given 本 "こころ" がある   … step の中で、題名が "こころ" なら読み終えた印も付ける（隠れた準備）
   良い: Given 本 "こころ" がある
         And "こころ" に読み終えた印を付けてある
   ```
2. **step は利用者の言葉で書く。** シナリオに書くのは業務の規則と、利用者がすること・見えること。画面の部品や URL、要素の探し方は書かない。
   1 本のシナリオの中で、言葉の細かさをそろえる（「保存する」と「#save を押す」を混ぜない）。
   Steps speak the user's language; no widgets, URLs or selectors in scenarios, and one level of detail per scenario.
3. **1 本で確かめるのは、1 つの振る舞い。** 関係する確かめは 1 本にまとめる（準備が高いので、確かめごとに分けない）。全部の工程を 1 本に詰めない。
   One behaviour per scenario; bundle the assertions that belong to it, but don't chain the whole journey into one.
4. **共通の前提は、すべてのシナリオが同じ始まり方のときだけまとめる**（Gherkin の `Background` など）。役割や、ログインの有無が違えば、シナリオごとに書く。
   Share a precondition only when every scenario starts the same way.
5. **ファイルとシナリオの名前は、機能で付ける。** 段階の番号や、作った順番では付けない。既存の機能のファイルがあれば、そこに足す。
   Name files and scenarios by capability, never by phase or build order.

## step と補助 / Steps and helpers

6. **準備は画面を通さない。** ログインとデータの準備は、API かテスト専用の口でする。画面で操作するのは、そのシナリオが確かめる操作だけ。
   準備の step は画面に触らず、操作の step はデータを直接書き換えない（データベースを直接たたかない）。プロジェクトに準備の step の置き場があれば、そこに置く。
   Set up login and data through an API or a test-only route, not the UI; setup steps never touch the UI, action steps never write data directly.
7. **どの step も、確かめてから進む。** Given は準備ができたこと（応答の状態、作られたもの）を、When は操作が受け付けられたことを確かめ、
   できていなければその場で落とす。準備の失敗が、あとの Then の失敗に見えないようにする。
   Every step checks before moving on: Given checks the setup took, When checks the action was accepted, so a setup failure never shows up as a Then failure.
8. **失敗の文言で、何が起きたかが分かるようにする。** 確かめには業務の言葉の説明を付け、期待した値と実際の値の両方が出る形にする。
   Then は「表示された」「200 が返った」だけで済ませず、業務の値まで確かめる。関係する確かめをまとめて見るなら、最初の失敗で止まらずに全部を報告する形（soft assertion など）を使う。
   Failure messages say in domain words what went wrong and show expected and actual; Then checks the domain value, not just visibility or status.
9. **画面の要素は、利用者に見える手がかりで探す。** 役割・ラベル・文言を先に、次にテスト用の属性。CSS のクラス、DOM の構造、id や name には頼らない。
   文言で探すのは、その文言が変わったら落ちてよいときだけ。プロジェクトの規約に順番があれば、その順番に従う。
   Locate by what the user sees (role, label, text), then test attributes; never CSS classes or DOM structure. The project's order wins.
10. **自動で待ち直す確かめを使う。** 値をその場で読んでから比べない（その時点の値で落ちる）。通信を待つなら、時間ではなく、その応答を名指しで待つ。
    Use assertions that retry until they hold; never read a value once and compare it. Wait for a named response, not for time.
11. **画面の操作は、画面ごとに 1 か所にまとめる。** プロジェクトに形（Page Object など）があれば従う。無ければ、画面ごとに操作をまとめ、名前は利用者の操作にする（DOM の操作の名前にしない）。
    Keep each screen's operations in one place, named after user actions; follow the project's form if it has one.

## データと外のもの / Data and the outside

12. **1 本だけ走らせても通るようにする。** シナリオの順番に頼らず、データは毎回新しく作る（ほかのシナリオが作ったものを使わない）。プロジェクトに空にする仕組みがあれば、それを使う。
    Each scenario passes on its own: no reliance on order, fresh data every time; use the project's reset if it has one.
13. **片付けを後ろに置かない。** 準備はシナリオの前にする。終わったあとに消す・ログアウトする処理（`After` など）は足さない。失敗した状態が、調べる材料として残る。
    No cleanup after a scenario; set up before it. A failed scenario's state stays for inspection.
14. **自分が持たない外のサービスは呼ばない。** エミュレータか応答の差し替えを使う。外への作用（メールなど）は、テスト用の受け口か API で確かめる。
    Don't call services you don't own; stub or emulate them, and check outgoing effects through a test inbox or API.
15. **テストのためだけの仕掛けを、本番のコードに足さない。** 要るときは、テスト専用の口（テストのスタックだけで有効になるもの）か、テストの道具の仕組みを使う。
    No production code just for tests; use a test-only route enabled by the test stack, or the test tool's own features.
16. **権限は層ごとに確かめる。** 受け入れテストは、画面で隠れていること・断りの表示を確かめる。API を直接呼んだときに断られることは、API の面のテストで確かめる。
    Permissions per layer: acceptance checks what the UI hides or refuses; the API surface's tests check direct calls are refused.

## 不安定なテスト / Flaky tests

17. **走らせ直して緑になっても、通ったとはみなさない。** 同じコードで結果が変わるなら、不安定だと報告する（どのシナリオが、何回中何回落ちたか、記録で見えたこと）。
    待ち時間を伸ばす・再試行を足す・固定の時間だけ待つ、で隠さない。原因が自分の変更でなければ、変更の前の状態でも落ちるかを確かめて書く。
    A green rerun is not a pass: report the flakiness with counts and what the records showed; never hide it with longer waits or retries.
