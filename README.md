# Personal Meal Planner

A free [Agent Skill](https://agentskills.io/) that builds a menu around how much you want to eat at once, what you can buy locally and how much time you have to cook. The instructions are in English. The conversation, recipes and shopping list follow your language.

[Download the latest skill ZIP](https://github.com/DominusDeMachina/meal-planner/releases/latest/download/meal-planner.zip) · [View on skills.sh](https://www.skills.sh/dominusdemachina/meal-planner/meal-planner) · [Read the instructions](skills/meal-planner/SKILL.md) · [Free use terms](LICENSE)

## Try it

> Plan seven days of meals for one person. I like small breakfasts, want a larger lunch and have 20 minutes per dinner. Use groceries I can buy locally. I don't have a fitness tracker.

The planner asks short follow-up questions. You can skip wearable data, calorie counting or the discussion of lab tests.

- Get meals with ingredient amounts, short cooking instructions and estimated finished portions. Tell the planner about sauces, sides and drinks you have together.
- Choose a cuisine independently of your shopping location. Ask for local ingredient names or alternatives.
- Request estimated calories, protein, fat and carbohydrates by meal and day. Ask for a shopping list grouped by week.
- Replace a dish and ask for the portions, nutrient estimates and shopping list to be updated together.

## Install

You need an assistant that supports Agent Skills. This repository provides the skill free of charge. Your assistant or model provider may have its own fees or usage limits. The optional file readers use Python 3.9+ and the standard library.

### Download and install manually

1. Download [meal-planner.zip](https://github.com/DominusDeMachina/meal-planner/releases/latest/download/meal-planner.zip) and unzip it. Use the folder that directly contains `SKILL.md`.
2. In [Codex](https://developers.openai.com/codex/skills/), put that folder at `~/.agents/skills/meal-planner/` for your account or at `.agents/skills/meal-planner/` inside a project. For other assistants, use their documented skills directory.
3. Start a new conversation and ask for a menu. In Codex you can invoke `$meal-planner` explicitly. If a folder with that name already exists, review it before replacing it.

### Install directly from this GitHub repository

If you use Node.js and the [skills CLI](https://skills.sh/docs/cli), choose one of the following options in your project. Both install the same skill directly from GitHub without requiring a directory search.

**Standard installation.** The CLI normally sends an [installation event](https://www.skills.sh/privacy) to skills.sh. This helps the directory discover and rank skills.

```sh
npx skills add DominusDeMachina/meal-planner --skill meal-planner
```

**Without CLI telemetry.** In a POSIX shell, run the following command instead. The CLI also skips its [online security audit requests](https://github.com/vercel-labs/skills/blob/main/docs/troubleshooting.md#telemetry) in this mode.

```sh
DISABLE_TELEMETRY=1 npx skills add DominusDeMachina/meal-planner --skill meal-planner
```

Choose your assistant when prompted. The manual ZIP installation requires no CLI.

## Optional activity data and privacy

A typical day's activity or a weekly summary is enough to get started. The skill has no live connection to a watch or account. Two optional local tools read a trusted Apple Health XML or ZIP export, or a CSV with one summary per day. See the [activity guide](skills/meal-planner/references/activity.md) for commands, supported units and limitations.

The Python tools print JSON and make no network requests. Your assistant may process the text, tool output and files it receives according to its own data settings. Prefer a brief summary and keep any raw exports outside the repository. Never post health records or personal details in public issues.

## Scope and limitations

This is an early release for meal planning. Nutrition, cooking times, energy use and cooked weights are estimates. Check ingredients and labels, especially for allergies. Discuss medical diets and testing with a qualified clinician. The planner should ask permission before offering suggestions about tests.

The assistant creates the menu. The package does not include a standalone menu optimizer, a food database or a PDF generator. Output format and calculation tools depend on your assistant.

## Verify the readers

From the repository root, run the tests using synthetic examples.

```sh
python3 -B -m unittest discover -s tests -v
```

## Sharing

Anyone can download and use the skill for free. Please share the [official repository](https://github.com/DominusDeMachina/meal-planner) or its [release link](https://github.com/DominusDeMachina/meal-planner/releases/latest). The [license](LICENSE) grants no additional redistribution rights. You can share your generated meal plans and shopping lists.
