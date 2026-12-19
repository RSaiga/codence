# datamodel — Data model lens

Read the schema in the change (table, column and constraint definitions, migrations, ORM model declarations) against the generic items below and the items the project added
(`profile.md`'s `lenses.datamodel.catalog`; it may be absent), and point out shapes that will breed more update rules later or that leave data integrity to code.
Query style, performance (indexes) and injection are out of scope (injection is `security`'s SEC-6).

## The idea

- **Updates create the most complexity.** A shape that rewrites one row again and again gathers rules like "at this point, only this column", and those rules cannot be read from the schema.
  Record what happened as rows written once and never changed (events); rewrite only what truly holds the current state.
- **Separate resources from events.** What you can put as "to do X" (to order, to pay) is an event, and it holds one time: when it happened.
  What you cannot (a member, a product, a store) is a resource. A future plan (a scheduled billing date) or a validity period (an effective-from date) is not the time meant here.
- **Let the database guard integrity.** Declare references, uniqueness and required values as constraints. Do not assume the code is perfect.

## Items

Use the ids as the basis of a finding. If the project has items, suspect those first.

### Fewer updates

| Id | Item | Where to suspect | How to fix |
|---|---|---|---|
| DM-1 | An event with two or more times | An event table lines up the times of separate happenings (ordered at, confirmed at, shipped at). Some columns are filled in later by UPDATE | Split each time into its own event table, written once and never changed. If the overall current state is needed, let only one table, the one that stands for the long-running happening, hold the state, and give each smaller happening its own table |
| DM-2 | A resource with an updated-at time | A resource table gets an updated-at time (updated-by) | List the situations that rewrite it, and make an event table for each situation (a member's details changed, forced withdrawal, rejoining). Each situation often wants different columns recorded |
| DM-3 | Blanket created-at / updated-at | A rule that puts the same created-at and updated-at on every table, or a setting that fills them in automatically, is added | If you cannot say what they are used for, do not add them. To trace causes, you need a separate table holding the values before the change (an updated-at time tells you only one generation) |
| DM-4 | A deleted flag / deleted-at time | A logical-delete column is added | Make the happening behind the deletion (withdrawal, retraction) an event. Express things whose handling changes with a category column and subtypes (employed, retired). Make values that must not be kept deletable |
| DM-5 | A foreign key filled in later | A relationship where each side can exist without the other is held as a nullable foreign key (the department id of an employee not yet assigned). When the order of registration changes, "insert NULL, update later" appears | Make it an intersection table |
| DM-6 | Not holding the value at the time | The value at the time something happened is left to a reference to the current value (an order line looks up the product's current price) | Copy the value at the time into the event row and hold it there |

### One fact in one place

| Id | Item | Where to suspect | How to fix |
|---|---|---|---|
| DM-7 | A column of delimited values | One column holds several values separated by commas or the like (`tag_ids = '3,7,12'`) | Make it an intersection table |
| DM-8 | Repeated columns of the same kind | Columns with the same meaning are numbered, like `tag1`, `tag2`, `tag3` | Make it a dependent table, one value per row |
| DM-9 | A generic attribute table | A table holding attribute names and values as rows (`attr_name`, `attr_value`). Types, required values and references cannot be declared | Make subtypes (one table, a table per subtype, or a common table plus specific tables). Use a semi-structured column only for what truly has no fixed shape |
| DM-10 | A reference pointed by a type column | A pair of a type column and an id points to one of several tables (`target_type`, `target_id`). No foreign key can be declared | Reverse the reference (each parent points through an intersection table), or make a common parent table and point to it |
| DM-11 | Duplicated tables or columns | Tables or columns are added per year or per store (`orders_2025`, `sales_q1`) | Make one table and hold the year or store as a column. If volume is the problem, use the database's partitioning feature |

### Declare integrity

| Id | Item | Where to suspect | How to fix |
|---|---|---|---|
| DM-12 | A missing or wrong foreign key | A column holding another table's id has no foreign key. Or it has one, but the type differs from the referenced column, it points to a non-unique column, or a composite key's column order differs | Declare the foreign key, and match the type and the referenced column |
| DM-13 | A nullable column | Columns are NOT NULL by default. For a nullable column, can you say what state "absent" stands for? If it is a column filled in later by UPDATE, a happening that has not yet occurred is hiding in it (DM-1, DM-5). Is "absent" expressed with an ordinary value such as 0 or an empty string? | Make it NOT NULL. Split a column filled in later into an event table for that happening. Put an optional item that is added later into a separate table. Allow NULL only for columns where "absent" truly can occur, and do not mix it with ordinary values |
| DM-14 | Money held as floating point | FLOAT or DOUBLE is used for amounts of money or quantities | Use fixed point (NUMERIC, DECIMAL) or an integer of the smallest unit |
| DM-15 | A list of changeable values fixed in the column definition | A list of values that grows and shrinks (statuses, kinds) is set with ENUM or a CHECK enumeration | Make the list of values a table and point to it with a foreign key. Express retired values with a column of that table |

### Keys

| Id | Item | Where to suspect | How to fix |
|---|---|---|---|
| DM-17 | A sequence with an upper limit / a primary key that does not sort | The primary key of an ever-growing table (events especially) is a 32-bit INT sequence. A random UUID (v4) is the primary key. Every table gets a blanket `id` sequence. The primary key is exposed outside as is | Make it BIGINT. Where something can be identified by a number within its parent, use a composite key (guard the number with a unique constraint, and prepare for contention over "max + 1"). If a UUID is the primary key, use one that sorts by time (v7 or the like), not a random v4. A sortable id contains a time or a count, so if it would hurt for the count, the order or the creation time to be read from the id shown outside, hold a separate column for the outward id (with a unique constraint, a random value) apart from the primary key |

### Names

| Id | Item | Where to suspect | How to fix |
|---|---|---|---|
| DM-16 | Names with words that add no meaning | Table or column names carry words the name makes sense without (information, data, management, master, history, record, "-thing"; `_info`, `_data`, `_master`). Tables are split into "master" and "transaction". A reserved word is used as a name | Remove the word. Split by resource or event. Avoid reserved words |

## How to read

- **Read the change itself from the diff.** Cover only what counts as schema (migrations, DDL, ORM model or entity declarations, schema files).
  If the change does not touch the schema, say so and end with `## LENS CLEAN`.
- **For each table, decide first whether it is a resource or an event.** Decide as in "The idea". If you cannot decide, do not raise DM-1 or DM-2 for that table.
- **Check the surroundings with searches.** Look together at the referenced table's types, existing tables of the same shape, and the code that rewrites the column (whether there is an UPDATE), with searches that include the lines around each hit.
  List what you want to confirm first, then send the searches in one turn. At most one more turn for follow-ups.
- **Do not judge without checking.** Before writing "this is UPDATEd later" or "the type differs from the referenced column", look at that place.

## How to judge

- **Flag only the changed lines.** Flag an existing table's shape only when the change extends that same shape (adds a column to that table, creates a new table of the same shape).
- **Confidence high is for shapes that are plainly visible:** DM-7, DM-8, DM-10, DM-12, DM-14; DM-1 (when you confirmed a time column filled in by UPDATE); DM-5 (when you confirmed the code that updates it later);
  DM-6 (when you know the value at the time carries business meaning, as a price does); DM-17's INT sequence (when the table grows without end).
  DM-17's v4 primary key is medium (high on a database whose table body is ordered by the primary key). A blanket `id` and an exposed primary key are low, written as a question.
  When you confirm code that fills a nullable column later by UPDATE, raise it as DM-1 or DM-5 with high, not as DM-13. A nullable column the business cannot do without a value in is DM-13 medium;
  a nullable column with no visible reason is DM-13 low, written as a question. Everything else is medium or lower. DM-3 and DM-16 start at low.
- **An unguessable id is not protection.** Whether guessing an id lets someone read another person's data is a matter of permission checks (`security`'s SEC-1); do not flag it in this lens.
- **When not to flag.** If one of the following applies, do not raise that item.
  - DM-1 to DM-4: another mechanism already holds the audit or history (a table that records every change, an event log), and you have confirmed where.
  - DM-7, DM-9: the values are never split for search or reference (what is received from outside is only stored as is).
  - DM-10: the referenced side is an outside system, and no foreign key can be declared.
  - DM-12: the database does not support foreign keys, or the column points to a table in another database.
  - DM-14: a number that tolerates error, such as a measured value.
  - DM-15: the values are decided outside the database and do not change (days of the week and the like).
- **The project's rules win.** If the catalog or the project's rules set a shape different from this lens's items (an updated-at time on every table, say), follow the rules and do not raise that item.
- **Do not invent requirements without a source.** If the business meaning (whether the value should be fixed at the time it happened) cannot be learned from the diff and the documents, do not assert; write it as a question with medium or low.
- **No false positives.** Put the correctness of findings before their number.

## Finding format

Confidence is written high/medium/low.

```
### [DM-<number> <item>] — <file>:<line>  (confidence: high/medium/low)
- What happens: <in plain words, what data goes wrong and when, because of that line>
- Fix: <concrete, one line. how to split the table, what to declare>
- Checked: <required for high. the places looked at (the referenced type, the code that UPDATEs)>
```

The last line is `## LENS CLEAN` or `## LENS FINDINGS <count>` (`discipline.md` "The lens contract").
