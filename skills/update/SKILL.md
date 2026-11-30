---
name: update
description: Bring codence up to date: update the kit, then bring .codence/ in line with the new templates, keeping the values already chosen.
disable-model-invocation: true
---

プラグインの根元 / Plugin root: `${CLAUDE_PLUGIN_ROOT}`（置き換わっていなければ、この SKILL.md の 2 つ上のディレクトリ / if not substituted, two directories above this SKILL.md）。以下のパスはすべてここからの相対パス。 / All paths below are relative to it.

`procedures/update.md` を実行する。`procedures/discipline.md` の「動く条件」は確かめない（設定が無いときの扱いは手順が決める）。
Run `procedures/update.md`. Skip the activation check in `procedures/discipline.md`; the procedure handles missing settings.
