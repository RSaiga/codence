# acceptance-writing — How acceptance tests are written

`accept` reads this when it writes scenarios and steps. These rules add to `tdd.md` "How tests are written"; where the project's rules decide otherwise, follow the rules.

## Scenarios

1. **One scenario is one fixed path.** Put the difference in the step's wording; never branch inside a step or helper (changing what it does by an argument, switching on a string or flag).
   The only branching allowed is to assert and fail fast. A different behaviour gets a separate step or a separate helper function.
   ```
   Bad:  Given a book "Kokoro" exists   … inside the step, if the title is "Kokoro", also mark it finished (hidden setup)
   Good: Given a book "Kokoro" exists
         And "Kokoro" has been marked finished
   ```
2. **Write steps in the user's language.** A scenario holds the business rules and what the user does and sees. Never write widgets, URLs or how to locate elements in it.
   Keep one level of detail within a scenario (do not mix "save it" with "press #save").
3. **One scenario checks one behaviour.** Bundle the related assertions into one scenario (setup is expensive, so do not split per assertion). Do not cram the whole journey into one.
4. **Share a common precondition only when every scenario starts the same way** (Gherkin's `Background` and the like). If the role or whether the user is logged in differs, write it in each scenario.
5. **Name files and scenarios by capability.** Never by phase number or the order they were built in. If a file for the existing capability exists, add to it.

## Steps and helpers

6. **Set up without going through the UI.** Log in and prepare data through an API or a test-only route. Operate the UI only for the action the scenario checks.
   Setup steps never touch the UI, and action steps never rewrite data directly (never hit the database directly). If the project has a place for setup steps, put them there.
7. **Every step checks before moving on.** A Given checks that the setup took (the response status, what was created); a When checks that the action was accepted;
   if not, fail right there. Never let a setup failure show up as a later Then failure.
8. **Make the failure message say what happened.** Give each assertion a description in business words, in a form that shows both the expected and the actual value.
   A Then never stops at "it was shown" or "200 came back"; it checks the business value. When you look at related assertions together, use a form that reports all of them instead of stopping at the first failure (soft assertions and the like).
9. **Locate UI elements by cues the user can see.** Role, label and text first, then test attributes. Never rely on CSS classes, DOM structure, ids or names.
   Locate by text only when it is fine for the test to fail if that text changes. If the project's rules set an order, follow it.
10. **Use assertions that retry automatically.** Never read a value on the spot and then compare it (it fails on the value at that moment). When waiting for network traffic, wait for that response by name, not for a time.
11. **Keep each screen's operations in one place.** If the project has a form for it (Page Objects and the like), follow it. If not, group the operations per screen and name them after user actions (not after DOM operations).

## Data and the outside

12. **Make each scenario pass when run alone and when run beside the others.** Never rely on the order of scenarios, and never use what another scenario created.
    Create the data a scenario needs inside it, and give every name and key it creates (accounts, email addresses, tenants, titles) a value unique to that run, so two scenarios never touch the same rows.
    Never empty shared data at the start of a scenario: it deletes what a scenario running beside it is using. Emptying the whole store belongs to the start of a run (`tdd.stack`'s `reset`).
13. **Never put cleanup at the end.** Set up before the scenario. Do not add steps that delete data or log out after it finishes (`After` and the like). The state of a failed scenario stays as material for investigation.
14. **Never call outside services you do not own.** Use an emulator or a stubbed response. Check outgoing effects (email and the like) through a test inbox or an API.
15. **Never add machinery to production code just for tests.** When you need it, use a test-only route (one enabled only in the test stack) or the test tool's own features.
16. **Check permissions per layer.** Acceptance tests check what the UI hides and the refusal it shows. That a direct API call is refused is checked by the API surface's tests.

## Flaky tests

17. **A rerun that goes green does not count as a pass.** If the result changes on the same code, report it as flaky (which scenario, how many failures out of how many runs, what the records showed).
    Never hide it by lengthening waits, adding retries or waiting a fixed time. If the cause is not your change, check whether it also fails on the state before your change, and write that down.
