# PHP — Lint examples

How to write it when you stop a repeated fix with lint configuration alone. `cycle.md` "Lint candidates" reads this only when there is a candidate.

**Choose the tool:** PHP_CodeSniffer if there is a `phpcs.xml(.dist)`. If PHPStan has `spaze/phpstan-disallowed-calls` installed, you can also write it in that configuration.

```xml
<!-- phpcs.xml — take the time from Clock -->
<rule ref="Generic.PHP.ForbiddenFunctions">
  <properties>
    <property name="forbiddenFunctions" type="array">
      <element key="date" value="null"/>
      <element key="var_dump" value="null"/>
    </property>
  </properties>
  <!-- Exempt the replacement itself -->
  <exclude-pattern>src/Clock\.php</exclude-pattern>
</rule>
```

- `value` is the name of the function to use instead (`null` if there is none). Only function calls can be stopped this way; methods and classes cannot.

```neon
# phpstan.neon (when spaze/phpstan-disallowed-calls is installed)
parameters:
  disallowedStaticCalls:
    - method: 'Carbon\Carbon::now()'
      message: 'Use Clock'
      allowIn:
        - src/Clock.php
```
