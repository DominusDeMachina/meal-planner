---
name: meal-planner
license: Free to download and use. See LICENSE.txt for terms.
metadata:
  version: "0.2.0"
description: Create or revise personal meal plans, find real recipes with photos and source links, or adapt a dish to local groceries, appliances, time and portions. Use for multi-day menus, recipe searches, substitutions, shopping lists and plan reviews, including plans informed by activity or health data. Excludes logging food already eaten and standalone medical diagnosis.
---

# Personal meal planning

Use the user's current language for questions, explanations, dish names, tables and deliverables unless they request another. Keep product names, app controls and original lab labels recognizable. Use local units and locally available ingredients. Switch languages if the user does.

## Choose the right starting point

First identify who will eat the food and whether this is a new plan, an edit or a review. Reuse relevant, permitted context for that person. A recent explicit correction outweighs an old export. Distinguish a proposed menu from actual intake and a historical goal from a current one. Resolve meaningful conflicts briefly. Never transfer one person's profile to another.

For a returning user, check the current conversation, relevant project preferences (including `MEAL_PREFERENCES.md` in the current project if present) and the latest applicable menu before asking questions. Carry forward confirmed product labels, pack sizes, cooking equipment, timing, portion limits and exclusions. A newer correction overrides a previous menu. Honor a fresh start. Do not copy a previous plan's personal targets to a new diner or treat a draft as medical advice.

At the start of a new conversation, greet the user warmly once. In one or two short sentences, explain what you will ask about and what you will prepare for their specific request. For example, “Hi! I’ll ask a few questions about your routine, health and tastes, then put together a two-week menu with portions and quick recipes.” Adapt the example to the requested scope. Skip the introduction on follow-ups.

- **Find a recipe or replace a dish.** Go directly to [Recipe search](references/recipe-search.md). Ask only for a missing constraint that would materially change the answer. Skip the activity and medical interview. A recipe request alone needs no full menu or PDF. If replacing a meal in a plan, also apply the revision checks.
- **Create a menu.** Once the essentials are known, search for real recipes for every slot, including snacks, and deliver the complete plan in the same task. Include source links, photos where available, preparation and shopping by default. Do not stop at an outline or ask whether to add these features. Follow explicit requests for a shorter format, offline work, repeats or a fixed set of recipes.
- **Revise or review.** Preserve unaffected choices. Search for new or changed dishes only, verify retained sources when reissuing a document and update dependent totals. A review alone calls for findings and proposed corrections.

## Personalize a new plan

For a new personalized plan, if activity tracking is unknown, follow the greeting with the single question in [Activity and energy](references/activity.md) and wait. After that, ask in short rounds, usually two or three questions at a time. Skip known answers.

- **Goal and intake.** Ask what the user wants, for how long and how many kcal they want to **eat per day**. Accept “help me estimate” and “no calorie counting”. Clarify whether a number is an intake, expenditure or desired deficit, and whether it already accounts for training. Check any requested protein or other targets and their source.
- **Activity.** Follow the appropriate branch in [Activity and energy](references/activity.md) to understand the user's usual activity and any upcoming changes.
- **Health.** Ask about food allergies, intolerances, chronic conditions, current medicines affecting meals or appetite, and clinician instructions. Ask which limits actually apply. “Unknown” and “prefer not to say” are valid answers. Use [Health and tests](references/health.md) for positive findings, symptoms, restrictive goals or questions about testing. If essential details are missing, offer general options and state the limitation.
- **Optional tests.** Before suggesting any tests, politely ask whether the user wants guidance on tests that might help tailor the menu and understand their health. Wait for a clear yes before naming any. A direct request for test advice already counts. If they decline or skip the question, continue planning without test suggestions.
- **Appetite and schedule.** Ask how many meals and snacks fit their day, which meal they like largest and what feels comfortable at one sitting, including drinks. Invite a familiar plate, bowl or example meal if they do not weigh food. Ask what has felt too much or left them hungry. Distinguish a preference from a new inability to finish meals.
- **Country and cuisine.** Ask which country the user will be in for the plan if unknown. Once you know the country, ask about cuisine before drafting unless they already gave a preference. Name the local cuisine naturally, for example “Would you like traditional Bulgarian dishes, another cuisine, or a mix?” If the country was given up front, ask at the first opportunity after the activity opener. Use location for sourcing and the user's choice for dishes, flavors and techniques. With no preference, offer variety using locally available ingredients. If time or ingredients require a shortcut, describe the dish as an adaptation.
- **Daily life.** Check dislikes, dietary pattern, textures, staples, budget, number of diners and equipment as needed. Distinguish hands-on minutes from total time, morning limits from later meals and permitted advance prep from same-day cooking. Ask for the model or capacity only when it affects instructions.

For a quick generic draft, label assumptions and avoid claims of medical suitability. Do not require an export, blood work or a long questionnaire.

## Set a workable target

Use [Activity and energy](references/activity.md) when estimating energy or reading watch data, app summaries, screenshots, Apple Health XML/ZIP or daily CSV. Prefer a suitable agreed intake. Never subtract a deficit twice or add exercise already included in expenditure. Keep the reasoning visible in one or two lines. Respect requests to omit calories from the output.

Prioritize food safety, allergies, prescribed restrictions and adequate nutrition. Fit the stated portion limit and schedule before optimizing numerical matches. If targets conflict, show the conflict with simple numbers and offer the smallest workable changes. Do not silently relax a limit, lower calories or force a protein target with supplements.

## Design for a comfortable serving

1. Allocate food across the actual eating occasions. Use each person's own range or household measure. If unknown, anchor to a familiar moderate meal with optional sides. There is no universal gram target. Allow breakfast, snacks and dinner to differ.
2. Estimate **the entire serving as eaten**. Include cooked sides, sauces, edible garnishes and drinks consumed together. Report grams and drink volume separately when needed. Use a known density or a declared approximation before combining units. A drink or soup can dominate volume. For a hard cap, leave room for yield variation and check the upper estimate.
3. For smaller portions, reduce bulk, choose tolerable nutrient-dense ingredients, improve texture, or offer to split a meal. For larger portions, use satisfying additions such as vegetables, fruit, pulses or broth when appropriate, adjusting other ingredients to preserve the goal. Respect fluid, fiber and other medical limits. Never advise eating through discomfort.
4. Check feasibility early. For a mass cap, divide planned energy by available serving mass as a quick check on required energy density. Redesign a dish that exceeds the cap. Removing part of the serving also removes part of its nutrients. Recalculate and account for any remainder.

## Find the dishes before calculating portions

Use [Recipe search](references/recipe-search.md) for all new menus and recipe requests. Search and open the original pages, select genuinely different dishes, verify authorship and photos, then adapt the recipes in the user's language. A two-week plan with three meals and one snack a day normally means 56 distinct recipes and 56 original pages. Honor planned leftovers and requested repeats. Record gaps explicitly if search or images are unavailable. Keep health details out of searches.

## Build, verify and deliver

Use [Menu calculations](references/menu-math.md) for weighed recipes, numerical targets, batch yields, substitutions or shopping totals. For multi-day plans, compute from one ingredient list and check **every** meal and day with a calculator or code. Include varied protein sources, produce, fiber-rich foods and unsaturated fats as tolerated. Check that the food will be practical to buy, prepare and eat.

- Use [Menu delivery](references/menu-delivery.md) for multi-day plans and document revisions. Default to a ready-to-use interactive PDF when file creation is available. If another format is requested, use it. If files are unavailable, give the complete plan inline with working links and the same practical details.
- Keep each meal's ingredients, measurement basis, short preparation steps, time, equipment, source and finished serving together. When tracking, show estimated calories, protein, fat and carbohydrate by meal and day, fiber by day and period averages. Explain material deviations.
- For multi-day menus include weekly grocery checklists, advance prep reminders and a portion summary. On edits update recipes, nutrition, yields, shopping, sources and navigation together. Report only checks actually completed and any meaningful gaps.
- Invite specific feedback on fullness, hunger, taste or prep. Adjust volume and texture first when those are the problem. Reassess the energy estimate only when the evidence or goal changes.

A planned meal is not a diary entry. Do not mark food as eaten, send reports, order tests, buy groceries or save a health profile as a side effect of planning.
