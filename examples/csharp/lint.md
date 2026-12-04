# C# — Lint examples

How to write it when you stop a repeated fix with lint configuration alone. `cycle.md` "Lint candidates" reads this only when there is a candidate.

**Choose the tool:** if the project references `Microsoft.CodeAnalysis.BannedApiAnalyzers`, `BannedSymbols.txt` (rule RS0030).
If it does not, a package has to be added, so write that (configuration alone is not enough).

```text
# BannedSymbols.txt (<AdditionalFiles Include="BannedSymbols.txt" /> in the .csproj) — take the time from IClock
P:System.DateTime.Now;Use IClock.Now
P:System.DateTime.UtcNow;Use IClock.UtcNow
T:System.Net.WebClient;Use HttpClient
M:System.Console.WriteLine(System.String);Use ILogger
```

- The leading characters name the kind (`T:` type, `M:` method, `P:` property, `F:` field).
- Exempt the replacement itself with `#pragma warning disable RS0030`, or by lowering the severity for its path in `.editorconfig`.
