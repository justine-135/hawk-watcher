# 08: README + write-up

**What to build:** Complete README.md — one-command run instructions, `ANTHROPIC_API_KEY` setup note, data explanation, answer key, trap messages documented, and the required half-page write-up.

**Blocked by:** 07 (demo script)

**Status:** ready-for-agent

- [ ] `python demo.py` is the documented run command; prerequisites (Python 3.11+, `pip install -r requirements.txt`, `ANTHROPIC_API_KEY`) are listed
- [ ] Data explanation section covers: why each field was chosen, what was left out on purpose
- [ ] Answer key table shows the expected value of each item (`iphone_access`, `android_access`) after each message ID
- [ ] Trap messages section identifies which messages are traps and states exactly how the code handles each one
- [ ] Half-page write-up covers: what the AI step does, what the code does, what to build next, one question the author would ask the manager before building for real
- [ ] AI step section explains the mock and describes the production swap (one-function change, `claude-sonnet-4-6`, system prompt with block item definitions, `ANTHROPIC_API_KEY`)
- [ ] All names, links, and logins in the dataset are fictional
- [ ] README fits in a single screen scroll for the overview; details in clearly labelled sections below
