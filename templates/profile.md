---
language: en
diff_base: main
code: ["*.ts", "*.tsx"]
examples: [typescript]  # language packs under the kit's examples/, one or more: typescript, rust, go, python, java, php, ruby, csharp; or none
lenses:
  structure:
    catalog: docs/refactoring.md
    catalog_auto_loaded: false
tdd:
  suites:
    - name: unit
      all: npm test
      one: npx vitest run <path> -t "<name>"
      speed: fast
  checks: none
  tests:
    - kind: http api          # through the entry point an outsider sees
      surface: true           # true: tests go through a surface (API response, screen, outgoing call)
      path: tests/api/**/*.test.ts
      example: tests/api/example.test.ts
    - kind: library           # code with no surface of its own (no entry point reaches it from outside)
      surface: false          # false: tests call the function directly
      path: tests/unit/**/*.test.ts
      example: tests/unit/example.test.ts
  known_failures: none
  hooks: none
  rules: none
  acceptance: none
---

# Project notes

Free-form notes about this project for the procedures to read when they point here.
