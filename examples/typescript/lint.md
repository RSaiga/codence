# TypeScript / JavaScript — Lint examples

How to write it when you stop a repeated fix with lint configuration alone. `cycle.md` "Lint candidates" reads this only when there is a candidate.

**Pick the tool:** if the root has `eslint.config.*` (flat config), ESLint; if `.eslintrc*`, ESLint in the old format; if `biome.json(c)`, Biome.
The syntax differs by version. Check the version in the lockfile, and if you are not confident about the syntax, say so.

## ESLint — Bans you can write with configuration alone

| Rule | What it stops |
|---|---|
| `no-restricted-syntax` | A shape of syntax (an AST selector): a specific call, `new`, or way of writing |
| `no-restricted-imports` | Importing a module (by name or pattern) |
| `no-restricted-properties` | References to `object.property` (such as `process.env`) |
| `no-restricted-globals` | Global names |

```js
// eslint.config.js — take the time from today() in src/clock.ts
export default [
  {
    rules: {
      'no-restricted-syntax': ['error', {
        selector: "NewExpression[callee.name='Date']",
        message: "Take today's date from today() in src/clock.ts",
      }],
      'no-restricted-imports': ['error', {
        paths: [{ name: 'moment', message: 'Use date-fns' }],
        patterns: [{ group: ['**/server/**'], message: 'Do not import server code from the UI' }],
      }],
    },
  },
  // Exempt the replacement itself
  { files: ['src/clock.ts'], rules: { 'no-restricted-syntax': 'off' } },
]
```

- When a later config entry names the same rule, the earlier options are **replaced** (not added to). If the project already has `no-restricted-syntax`, write yours as additions to that array.

## Biome

```json
{ "linter": { "rules": { "style": {
  "noRestrictedImports": { "level": "error", "options": { "paths": { "moment": "Use date-fns" } } },
  "noRestrictedGlobals": { "level": "error", "options": { "deniedGlobals": { "$": "Use the DOM APIs" } } }
} } } }
```
Biome cannot ban arbitrary shapes of syntax. If you want to stop a shape of call, say that it cannot be written with configuration alone.
