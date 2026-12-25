# FooDex Data: the ultimate food dataset

**2,450 foods, 4,093 prepared forms with 17-number flavor profiles, and a score for every one of the 8,374,278 possible pairs.**
Plain CSV, one `pandas.read_csv` away.

FooDex Data tells you what is a food, what it tastes like in each prepared form (raw, roasted, sauteed, dried, as sold), and how well any two of them go together. It also carries origin, cuisines, descriptions, 14 groups of tags (diet, allergens, texture, season...) and recipe co-occurrence statistics.

## What is in the box

| file | rows | one row is |
|---|---:|---|
| `data/foods.csv` | 3,088 (2,450 active) | one base food: names, group, subgroup, parent food, origin, cuisines, tags, macros per 100 g |
| `data/blurbs.csv` | 2,450 | short and long description of one food |
| `data/variants.csv` | 4,182 (4,093 profiled) | one prepared form of a food, with 17 sensory features, role and USDA lab values |
| `data/pair_scores/pair_scores_part1..4.csv.gz` | 8,374,278 | one pair of profiled variants and its score (-1 to 1) |
| `data/pair_labels.csv` | 34,586 | a pair that was scored directly (hand labels, model labels, tests, review) |
| `data/recipe_pairings_by_food.csv` | 72,191 | a pair of foods with recipe co-occurrence stats |
| `data/food_relations.csv` | 1,730 | foods that are a kind of or sibling of each other |
| `data/food_kitchen_notes.csv` | 2,450 | cooking methods, common mistakes, prep, buying tips, plain-words taste, other names, US season (**model-written**) |
| `data/food_substitutes.csv` | 4,567 | what to swap in and what changes (**model-written**) |
| `data/food_nutrition_per_100g.csv` | 1,800 | calories and nutrients per 100 g (USDA SR Legacy) |
| `data/food_portions.csv` | 4,442 | cup, spoon and piece weights in grams (USDA SR Legacy) |
| `data/tag_vocabulary.csv` | 162 | every allowed tag and its group |
| `docs/food_tree.md` | | every food arranged as group, subgroup, food, kinds |
| `changes/` | | row-by-row logs of the cleaning steps |

`foods.csv` keeps 638 rows that are not used (`status` is `removed_duplicate` or `removed_not_a_food`) so nothing is lost. **Filter on `status == "active"`.**

## Quick start

```python
import pandas as pd, glob

foods = pd.read_csv("data/foods.csv")
foods = foods[foods.status == "active"]
variants = pd.read_csv("data/variants.csv")
variants = variants[(variants.profiled) & (variants.shown_in_ui)]       # the forms people can use

# the pair table is split in 4 gzip parts
pairs = pd.concat(pd.read_csv(f) for f in sorted(glob.glob("data/pair_scores/*.csv.gz")))

# best partners of raw basil
v = pd.read_csv("data/variants.csv").set_index("variant_id")
i = v.loc["basil__raw", "matrix_idx"]
m = pairs[(pairs.idx_1 == i) | (pairs.idx_2 == i)].sort_values("final_score", ascending=False)
```

## How the files connect
- `variants.ingredient_id` = `foods.ingredient_id`; a food has one or more variants (`basil__raw`, `basil__dried`...).
- `pair_scores.idx_1 / idx_2` = `variants.matrix_idx` (idx_1 < idx_2; scores are symmetric). Only profiled variants have a `matrix_idx`.
- `pair_labels.variant_1 / variant_2` = `variants.variant_id`.
- `recipe_pairings_by_food.ingredient_1 / 2` = `foods.ingredient_id`.

## The foods
Each food sits in a group (`culinary_category`), a `subgroup` (115 of them) and, where it makes sense, under a parent food (`parent_id`). `parent_link` says how: `kind` (Granny Smith is a kind of apple), `made_from`, `cut_or_part` or `dried`. Browse it all in [docs/food_tree.md](docs/food_tree.md).

| category | foods |
|---|---:|
| vegetable | 313 |
| grain_pasta_bread | 291 |
| fruit | 290 |
| herb_spice | 277 |
| meat_poultry | 220 |
| condiment_sauce | 217 |
| seafood | 207 |
| dairy_egg | 153 |
| beverage_alcohol | 147 |
| legume_nut_seed | 116 |
| sweetener | 53 |
| fat_oil | 49 |
| cocoa_coffee_tea | 48 |
| other | 40 |
| fungus | 29 |

- `origin_region`: one of 19 regions, with a short reason in `origin_note`. `cuisines`: up to 2 of 35 cuisines.
- `data/blurbs.csv` (joins on `ingredient_id`): `blurb_short` / `blurb_paragraph`, the short descriptions. 1,354 come from Wikipedia (see `blurb_source_url` and `blurb_license`); most of the rest were written by a model and say so in `blurb_source_name` (`model-written` or `model knowledge`).
- `tags_<group>`: 14 tag groups (see `tag_vocabulary.csv`). `nutrition_tags` and `derived_allergens` are computed from numbers and other tags. `tags_needs_review` marks 99 foods where the model runs disagreed or were unsure.
- `clean_flags`: things the cleaning step noticed but did not guess at (for example `macros_blanked`: the source macros were impossible, so they were removed).

## Kitchen notes and nutrition

- `food_kitchen_notes.csv` and `food_substitutes.csv` were written by Claude models (`written_by` says which) and have only been spot-checked. Do not rely on them for food safety or allergies.
- In `foods.csv`, foods with a USDA match use its protein, fat, carbs and fiber. Foods without one keep older, less reliable values or are blank. `nutrition_tags` cut-offs per 100 g: protein high >=15, low <=2; fat high >=17.5, low <=3; carbs high >=40, low <=5, keto-friendly <=10; fiber high >=6; kcal high >=400, low <=50.
- `food_nutrition_per_100g.csv` and `food_portions.csv` hold USDA numbers. A model picked which USDA entry matches each food, so check `usda_description` before trusting a row. `nutrition_source` / `source` is `usda_match`, or `from_parent:<food>` when the numbers are borrowed from the parent food. 650 foods have no nutrition row.
- Allergen and diet tags depend on brand and recipe. Do not use them for allergy safety. A food without `gluten-free` may still be gluten-free. Coconut carries a tree-nut warning and whiskies a gluten warning, to be on the safe side.

## The flavor profiles and scores
- Each profiled variant has 17 features from 0 to 1 (`f_sweet`, `f_bitter`, `f_sour`, `f_salty`, `f_umami`, `f_heat`, `f_fat_rich`, `f_pungency_bite`, `f_intensity`, `f_earthy_woody`, `f_smoky_roasted`, `f_bright_citrus`, `f_floral_herbal`, `f_fruity_berry`, `f_creamy_dairy`, `f_marine_briny`, `f_sweet_spice_cocoa`), a `role`, a `culinary_domain` and a `savory_sweet` axis from -1 to 1. Cooking changes the numbers (roasted onion is sweeter and less pungent than raw).
- `final_score` in `pair_scores`: pairs with a label keep that label. Every other pair started as 0.7 x a model trained on the labels + 0.3 x a culinary-physics formula, plus a small recipe nudge. `physics_score` is the formula alone; `is_labeled` is 1 for labeled pairs.
- Higher means they go better together. Treat scores as a good guide, not as a taste test.

### The pairing review
The raw scores put many bad pairs near the top and missed some classics, so both were checked.

- Claude models judged about 56,000 pairs, mostly each form's highest-scoring partners.
- A small model trained on those verdicts then lowered about 240,000 similar pairs that nobody read. Treat unlabeled scores with more caution than labeled ones.
- About 4,100 well-known pairings that scored too low (salt and butter, pretzel and milk chocolate) were raised.
- `pair_labels.csv` marks reviewed rows `final_label_source = review_2026_12`. Before and after scores are in `changes/v3_pairing_review.csv`.
- Scores for a whole food averaged over all its forms can still look odd (egg and vanilla average as a clash because of savory egg forms, while raw egg and vanilla scores high). Compare the forms you mean.

## The data in pictures

Made from this dataset by `scripts/make_pngs.py`. Each picture shows all 2,449 foods that have a flavor profile and their 3.0 million food-to-food scores.

![Pairing map: foods that go well together sit close](images/01_pairing_map.png)

| Picture | What it shows |
|---|---|
| [Pairing map, partners close](images/01_pairing_map.png) | Foods laid out so natural partners sit near each other |
| [Pairing map, same habits](images/02_pairing_map_habits.png) | Foods laid out by who they pair with, which separates clusters cleanly |
| [Food groups on the map](images/03_food_groups_on_the_map.png) | Where each of the 15 food groups lives |
| [Whole matrix](images/04_whole_matrix.png) | All 3.0 million food-to-food scores in one sorted heatmap |
| [Who pairs with whom](images/05_who_pairs_with_whom.png) | Average score between food groups and between cooking roles |
| [What makes a pair work](images/06_what_makes_a_pair.png) | Which flavor features drive a good pairing |
| [Friendly vs picky foods](images/07_friendly_vs_picky.png) | Which foods go with everything and which clash with half the pantry |
| [Recipes vs the model](images/08_recipes_vs_model.png) | Where what people cook and what the score says disagree |
| [Look-alikes sit together](images/09_look_alikes_sit_together.png) | Close-ups of the habits map: a food's nearest neighbours are the foods you would swap for it |
| [Partners sit together](images/10_partners_sit_together.png) | Close-ups of the partner map: a food's nearest neighbours are the foods that pair best with it |
| [Landscape of look-alikes](images/11_landscape_of_look_alikes.png) | Families of foods that pair alike, found from pairing habits alone (`scripts/make_landscape.py`) |
| [Look-alikes share partners](images/12_same_partners.png) | Beef vs lamb, strawberry vs raspberry and more: two foods that pair alike get along with the same foods |

## Read this before you trust it
- Most profiles and labels were produced by language models (DeepSeek, then Claude for the review and the newest foods) with USDA, FlavorDB and Wikidata snippets as context, calibrated on hand-made examples. A person has not checked every one.
- 89 variants have no profile and therefore no pair scores.
- Recipe statistics come from public recipe sites and are counts of co-occurrence, not recipes. No recipe text is included.

## Cleaning history
- V1 was the raw build.
- V2 merged duplicates, removed non-foods, fixed categories, names, descriptions and origins.
- V4 added 34 spices, herbs, seasonings and blends. Their pair scores are model predictions; no new pair labels were added.
- V3 added 176 foods, merged 204 more duplicates, removed 30 more non-foods, fixed allergen and diet tags, added the food hierarchy, kitchen notes, substitutes, nutrition and portions, and reviewed the pairing scores. See `changes/v3_food_changes.csv` and `changes/v3_merged_duplicates.csv`.

## License and sources
See `LICENSE_NOTICE.md` and `SOURCES.md`. In short: this dataset is for **non-commercial use** (CC BY-NC-SA 4.0), because it builds on FooDB, which is non-commercial. Credit the sources listed in `SOURCES.md`. The descriptions in `data/blurbs.csv` are CC BY-SA 4.0 (they contain Wikipedia text).
