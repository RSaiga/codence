#!/usr/bin/env bash
# lints/fixed-wait, lints/conditional-assert and lints/test-env report a fixed sleep, an assertion inside an if and a process-wide environment change
# in test code only,
# leave the same calls in production code alone, and keep the ways out (a zero-length yield, a wait inside a polling loop, a duration that is not a number
# such as a fake's configured slowness, a fail-fast branch, Go's own if-assertion idiom).
set -euo pipefail
kit="$(cd "$(dirname "$0")/../.." && pwd)"
read -r -a sg <<< "${AST_GREP:-$(command -v ast-grep >/dev/null && echo ast-grep || echo "npx -y -p @ast-grep/cli@0.51.3 ast-grep")}"
tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
fail() { echo "FAIL: $*" >&2; exit 1; }
cd "$tmp"
mkdir -p rules src tests e2e pkg app/tests
cp "$kit"/lints/fixed-wait/*.yml rules/
for f in "$kit"/lints/conditional-assert/*.yml; do cp "$f" "rules/ca-$(basename "$f")"; done
for f in "$kit"/lints/test-env/*.yml; do cp "$f" "rules/te-$(basename "$f")"; done
printf 'ruleDirs: [rules]\n' > sgconfig.yml

cat > src/retry.ts <<'TS'
export const backoff = () => new Promise((r) => setTimeout(r, 100))
export const check = (x: number) => { if (x > 0) { assert(x) } }
TS
cat > src/cart.test.ts <<'TS'
test('adds an item', async () => {
  await new Promise((r) => setTimeout(r, 500))
  await sleep(200)
  if (result.ok) {
    expect(result.value).toBe(1)
  }
  if (!result.ok) expect.fail('no result')
  expect(result.ok).toBe(true)
  await new Promise((r) => setTimeout(r, 0))
  for (let i = 0; i < 50; i++) { if (done()) break; await sleep(20) }
})
TS
cat > e2e/checkout.steps.ts <<'TS'
When('the order is paid', async ({ page }) => {
  await page.waitForTimeout(1000)
  cy.wait(300)
  cy.wait('@pay')
})
TS
cat > src/list.test.tsx <<'TSX'
it('renders', () => {
  if (rows.length) expect(rows[0]).toBeVisible()
})
TSX
cat > src/lib.rs <<'RS'
pub fn poll() { std::thread::sleep(Duration::from_millis(10)); }
pub fn guard(x: i32) { if x > 0 { assert!(x < 9); } }
#[cfg(test)]
mod tests {
    #[test]
    fn waits() {
        std::thread::sleep(Duration::from_millis(10));
        if let Some(v) = found { assert_eq!(v, 1); }
        if missing { panic!("fail fast"); }
    }
}
RS
cat > app/tests/api.rs <<'RS'
#[tokio::test]
async fn waits() {
    tokio::time::sleep(Duration::from_secs(1)).await;
    if ok { assert!(body.is_empty()); }
    while !ready().await { tokio::time::sleep(Duration::from_millis(20)).await; }
    tokio::time::sleep(slow.duration).await;
}
RS
cat > pkg/store_test.go <<'GO'
package pkg

func TestStore(t *testing.T) {
	time.Sleep(time.Second)
	if got != want {
		t.Errorf("got %v", got)
	}
	if ok {
		assert.Equal(t, 1, got)
	}
	if err != nil {
		require.FailNow(t, "fail fast")
	}
	for !ready() {
		time.Sleep(10 * time.Millisecond)
	}
}
GO
printf 'package pkg\n\nfunc Wait() { time.Sleep(time.Second) }\n' > pkg/store.go
cat > tests/test_shop.py <<'PY'
def test_shop():
    time.sleep(1)
    asyncio.sleep(0)
    if cart:
        assert cart.total == 3
    if other:
        self.assertEqual(other, 1)
    if not cart:
        pytest.fail("fail fast")
    while not ready():
        time.sleep(0.1)
PY
printf 'def wait():\n    time.sleep(1)\n' > src/worker.py
cat > tests/ShopTest.php <<'PHP'
<?php
class ShopTest extends TestCase {
    public function testShop(): void {
        sleep(1);
        if ($cart) {
            $this->assertSame(3, $cart->total);
        }
        if (!$cart) {
            $this->fail('fail fast');
        }
    }
}
PHP
printf '<?php\nfunction wait(): void { usleep(100); }\n' > src/worker.php

cat > tests/env.test.ts <<'TS'
test('reads the flag', () => {
  process.env.FLAG = 'on'
  delete process.env.OTHER
  vi.stubEnv('FLAG', 'on')
  const flag = process.env.FLAG
})
TS
printf 'export const setup = () => { process.env.MODE = "prod" }\n' > src/boot.ts
cat > app/tests/env.rs <<'RS'
#[test]
fn reads_secret() {
    unsafe { std::env::set_var("SECRET", "x") };
    let v = std::env::var("SECRET");
}
RS
cat > pkg/env_test.go <<'GO'
package pkg

func TestEnv(t *testing.T) {
	os.Setenv("FLAG", "on")
	t.Setenv("FLAG", "on")
}
GO
cat > tests/test_env.py <<'PY'
def test_env(monkeypatch):
    os.environ["FLAG"] = "on"
    monkeypatch.setenv("FLAG", "on")
    flag = os.environ["FLAG"]
PY
printf '<?php\nclass EnvTest extends TestCase {\n    public function testEnv(): void {\n        putenv("FLAG=on");\n        $_ENV["FLAG"] = "on";\n    }\n}\n' > tests/EnvTest.php

got="$({ "${sg[@]}" scan --json=compact . 2>/dev/null || true; } | python3 -c '
import json, sys
print(" ".join(sorted("%s:%d:%s" % (m["file"], m["range"]["start"]["line"] + 1, m["ruleId"].split("-")[0]) for m in json.load(sys.stdin))))')"
want="app/tests/api.rs:3:fixed app/tests/api.rs:4:conditional app/tests/env.rs:3:test e2e/checkout.steps.ts:2:fixed e2e/checkout.steps.ts:3:fixed pkg/env_test.go:4:test pkg/store_test.go:4:fixed pkg/store_test.go:9:conditional src/cart.test.ts:2:fixed src/cart.test.ts:3:fixed src/cart.test.ts:5:conditional src/lib.rs:7:fixed src/lib.rs:8:conditional src/list.test.tsx:2:conditional tests/EnvTest.php:4:test tests/EnvTest.php:5:test tests/ShopTest.php:4:fixed tests/ShopTest.php:6:conditional tests/env.test.ts:2:test tests/env.test.ts:3:test tests/test_env.py:2:test tests/test_shop.py:2:fixed tests/test_shop.py:5:conditional tests/test_shop.py:7:conditional"
[ "$got" = "$want" ] || fail "findings:
got  $got
want $want"
echo "test-lints: fixed waits, assertions inside an if and environment changes are reported in test code only"
