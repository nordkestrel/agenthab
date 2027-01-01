# A reviewer catches a second case

A fictional example for a CSV exporter. The project already has a test suite. AgentHab only records the notes below. In real work the participants must run the tests themselves.

| Session | Observation | Action |
| --- | --- | --- |
| planner | Numeric conversion drops leading zeros. | Ask for an exact string round trip. |
| builder-1 | The parser casts all digit strings to integers. | Pause with a failing example. |
| builder-2 | A string column preserves the example. | Submit for verification. |
| reviewer | Empty cells now contain a literal null marker. | Return for another pass. |
| builder-2 | Empty cells export as empty strings again. | Resubmit. |
| reviewer | Both exported values round-trip correctly. | Approve. |

Run in a fresh test directory after installation:

```sh
agenthab init
agenthab add planner "CSV postal codes" "Preserve 00701 on export."
agenthab claim 1 builder-1
agenthab pause 1 builder-1 "Parser coerces digits. Next: write a failing round-trip test."
agenthab brief 1
agenthab claim 1 builder-2
agenthab submit 1 builder-2 "Preserved strings. Leading-zero test passes."
agenthab return 1 reviewer "Blank cell became a null marker. Add a blank-cell test."
agenthab claim 1 builder-2
agenthab submit 1 builder-2 "Preserved blanks. Both cases pass."
agenthab approve 1 reviewer "Reimported both rows and checked exact values."
agenthab list
```

Expected final line:

```text
1 · CSV postal codes  [done]
```

Inspect `.agenthab/1.md` to see the two submissions and the intervening review.
