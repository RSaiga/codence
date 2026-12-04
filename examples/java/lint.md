# Java / Kotlin — Lint examples

How to write it when you stop a repeated fix with lint configuration alone. `cycle.md` "Lint candidates" reads this only when there is a candidate.

**Choose the tool:** `checkstyle.xml` (Checkstyle). For Kotlin, detekt (`ForbiddenMethodCall` and `ForbiddenImport` in `detekt.yml`).

| Module | What it stops |
|---|---|
| `IllegalImport` | Imports of packages or classes |
| `IllegalType` | Uses of a type |
| `RegexpSinglelineJava` | A character pattern on one line (the shape of a call, as a regular expression) |

```xml
<!-- Inside TreeWalker in checkstyle.xml — take the time from a Clock that is passed in -->
<module name="IllegalImport">
  <property name="illegalPkgs" value="org.joda.time"/>
</module>
<module name="RegexpSinglelineJava">
  <property name="format" value="LocalDate\.now\(\)"/>
  <property name="message" value="Take a Clock and use LocalDate.now(clock)"/>
  <property name="ignoreComments" value="true"/>
</module>
```

```yaml
# detekt.yml (Kotlin)
style:
  ForbiddenMethodCall:
    active: true
    methods:
      - value: 'java.time.LocalDate.now'
        reason: 'Pass a Clock'
```

- Exempt the replacement itself with `suppressions.xml` for Checkstyle, or `excludes` for detekt.
- Dependencies that cross layers (the direction of packages) are usually stopped with ArchUnit tests, but those are test code, so write that it cannot be done with configuration alone.
