# Contributing to AgentHab

Try the demo, then test a handoff with two separate sessions. A useful bug report gives the operating system, Python version, minimal commands, expected state and actual state. Use fictional data. Keep personal notes, real paths, credentials and private code out of public issues.

Run the black-box tests from the repository root with Python 3.9+ and Git:

```sh
python3 -B -m unittest discover -s tests -v
```

Propose one behavior change at a time. Include a regression test, update the relevant English and Russian usage notes, and describe anything that could affect existing task cards. Keep the runtime dependency-free. Discuss changes to the storage format before implementing them.

For a sensitive security concern, use GitHub's private vulnerability reporting option if available. Otherwise open an issue requesting a private contact channel without posting sensitive details.
