# update — Update the kit and the settings

You may write only inside `<root>/.codence/` (as in `init.md`). Never change a value already decided.

1. **Find the root** (`discipline.md` "Activation" 1).
2. **Bring the kit up to date.** "Update" in the root's `README.md` has each tool's update command and how to reload.
   - Compare the `version` in the root's `.claude-plugin/plugin.json` (the running version) with the latest published version
     (the `version` in `https://raw.githubusercontent.com/RSaiga/codence/main/.claude-plugin/plugin.json`). If you cannot get it, say so.
   - List every tool in that section whose command exists on this machine (`command -v <command>`), show the update command for each together, and run them with the user's consent.
     Even if the running tool is up to date, other tools may be old, so show them all whatever the version comparison says. Nothing changes for a tool that is up to date. Without consent, do not run them; go to 3.
   - If the running version was older than the latest, stop here. The running procedure is still the old version, so tell the user to reload as that section says and then call update again.
     Tell them the other tools will be on the new version from the next session. If the running version is the latest, go to 3.
3. **Check that the settings exist.** If neither `profile.md` nor `config.yaml` exists, point to `init` and stop. If only one exists, draft the missing one as `init.md` 3 says.
4. **Compare with the templates and draft a proposal.** Compare the root's `templates/profile.md` (front matter) and `templates/config.yaml` with the files in `.codence/`, key by key.
   - **Keys in the template but not in the file:** draft a value by reading the project, the way `init.md` 3 decides it (never by guessing; if you cannot tell, leave it empty).
     Keys that choose how things behave (`on_doubt`, `router` and so on) take the template's value. That is the default, the same as today's behaviour, so nothing changes.
   - **Keys with more choices than before:** in `lenses` and `lints`, for what the template's notes or the kit offer that has not been chosen yet (a new lens and the like),
     write a proposal to add it or not, with the evidence, by `init.md` 3's guidelines. Add only what the user chooses.
   - **Keys in the file but not in the template:** list them as removed or renamed. If the template's notes show where they moved, write that in the proposal. Never drop them silently.
   - **Values whose shape changed** (the template has a list but the file has a single value, and the like): propose putting them in the template's shape. Do not change the contents.
   - **Files copied from the kit:** if `lints` are installed, compare the copies in `.codence/lints/` with the kit's `lints/`, and if they differ, propose copying them again.
     `.codence/lints/project/` holds the project's own rules (`lint.md`): never compare, copy over or remove it, and keep `project` in `ruleDirs` and `lints`.
   - What to keep: existing values, comments, and the text after `profile.md`'s front matter. Note comments may be replaced with the template's new ones.
5. **Show the diff and write only after the user agrees.** If `lints` are newly installed after the agreement, copy them as `init.md` 4 says. If the proposal is empty, say so and finish.
6. **Report:** the kit's version per tool (from the update commands' output), the keys and values added, the keys still empty, and what the user decides (lenses not chosen, removed keys).
