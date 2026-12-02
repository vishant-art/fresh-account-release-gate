# fresh-account-release-gate

Before a release, take a new account through every screen of the exact build, show a contact sheet, then deploy safely and say what changes for whom.

A Claude Code skill. It is part of [cosmisk-skills](https://github.com/vishant-art/cosmisk-skills), a set of skills for running Meta ads for D2C brands. The lessons come from Smashed, our performance marketing agency. Published by [Cosmisk](https://cosmisk.com).

## Install

```bash
git clone https://github.com/vishant-art/fresh-account-release-gate ~/.claude/skills/fresh-account-release-gate
```

Start a new Claude Code session and the skill loads. To use it in one project only, clone it into that project's `.claude/skills/` folder.

## Needs

- Python 3 (standard library only) for the contact sheet.
- Google Chrome or Chromium only if you want the `--pdf` copy.
- A scriptable browser for the journey itself: Playwright, Puppeteer or similar.
- A way to make a brand-new account each run, such as a test inbox with plus-addresses.

## First run

Put two screenshots in a folder, one with FAIL in its name, then build the sheet:

```bash
cd ~/.claude/skills/fresh-account-release-gate
python3 scripts/contact_sheet.py ~/shots --title "Release test, fresh account"
```

With `01-signup.png` and `02-setup-FAIL.png` in `~/shots`, it prints the path of `contact-sheet.html` and "(2 screens, 1 FAIL)", and exits with code 1. Open the HTML: the FAIL screen has a red outline. In Claude Code, ask "run the fresh-account release gate on this build".

## Inside

- `SKILL.md`: the method and the rules, with the reason for each.
- `scripts/`: helper scripts. Run any of them with `--help` first.

## Use with care

Read the rules in SKILL.md and check what Claude produces before you use it. Example numbers are labelled as examples. Nothing here promises a result.

## Licence

MIT. See [LICENSE](LICENSE).
