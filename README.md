# FooDex Data: the ultimate food dataset

**2,502 foods, 4,417 prepared forms with 17-number flavor profiles, and a score for every one of the 9,752,736 possible pairs.**
Plain CSV, one `pandas.read_csv` away.

FooDex Data tells you what is a food, what it tastes like in each prepared form (raw, roasted, sauteed, dried, as sold), and how well any two of them go together. It also carries origin, cuisines, descriptions, 14 groups of tags (diet, allergens, texture, season...) and recipe co-occurrence statistics.

## What is in the box

| file | rows | one row is |
|---|---:|---|
| `data/foods.csv` | 2,878 (2,502 active) | one base food: names, category, origin, cuisines, tags, macros per 100 g |
| `data/blurbs.csv` | one per food | short and long descriptions (Wikipedia text under CC BY-SA 4.0, see below) |
| `data/variants.csv` | 4,706 (4,417 profiled) | one prepared form of a food, with 17 sensory features, role and USDA lab values |
| `data/pair_scores/pair_scores_part1..4.csv.gz` | 9,752,736 | one pair of profiled variants and its score (-1 to 1) |
| `data/pair_labels.csv` | 24,761 | a pair that was scored directly (hand labels, model labels, tests), with the reason |
| `data/recipe_pairings_by_food.csv` | 76,350 | a pair of foods with recipe co-occurrence stats |
| `data/food_relations.csv` | see file | foods that are a kind of / sibling of each other (not duplicates) |
| `data/tag_vocabulary.csv` | 162 | every allowed tag and its group |
| `changes/` | | row-by-row logs of every cleaning step |

`foods.csv` keeps 376 rows that are not usable foods (`status` is `removed_duplicate` or `removed_not_a_food`) so nothing is lost. **Filter on `status == "active"`.**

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
Active foods by category:

| category | foods |
|---|---:|
| vegetable | 354 |
| fruit | 313 |
| herb_spice | 305 |
| grain_pasta_bread | 240 |
| meat_poultry | 215 |
| seafood | 211 |
| condiment_sauce | 192 |
| dairy_egg | 183 |
| legume_nut_seed | 124 |
| beverage_alcohol | 115 |
| other | 69 |
| sweetener | 57 |
| fat_oil | 50 |
| cocoa_coffee_tea | 44 |
| fungus | 30 |

- `origin_region`: one of 19 regions, with a short reason in `origin_note`. `cuisines`: up to 2 of 35 cuisines.
- `data/blurbs.csv` (joins on `ingredient_id`): `blurb_short` / `blurb_paragraph`, the short descriptions. 2,059 come from Wikipedia (see `blurb_source_url` and `blurb_license`); 422 were written by a model and say so in `blurb_source_name`.
- `tags_<group>`: 14 tag groups (see `tag_vocabulary.csv`). `nutrition_tags` and `derived_allergens` are computed from numbers and other tags. `tags_needs_review` marks 120 foods where the model runs disagreed or were unsure.
- `clean_flags`: things the cleaning step noticed but did not guess at (for example `macros_blanked`: the source macros were impossible, so they were removed).

## The flavor profiles and scores
- Each profiled variant has 17 features from 0 to 1 (`f_sweet`, `f_bitter`, `f_sour`, `f_salty`, `f_umami`, `f_heat`, `f_fat_rich`, `f_pungency_bite`, `f_intensity`, `f_earthy_woody`, `f_smoky_roasted`, `f_bright_citrus`, `f_floral_herbal`, `f_fruity_berry`, `f_creamy_dairy`, `f_marine_briny`, `f_sweet_spice_cocoa`), a `role`, a `culinary_domain` and a `savory_sweet` axis from -1 to 1. Cooking changes the numbers (roasted onion is sweeter and less pungent than raw).
- `final_score` in `pair_scores`: pairs with a label keep that label (24,761 pairs, including 19,465 model-made labels and 4,012 hand-made ones). Every other pair is 0.7 x a model trained on the labels + 0.3 x a culinary-physics formula, plus a small recipe nudge. `physics_score` is the formula alone; `is_labeled` is 1 for labeled pairs.
- Higher means they go better together. Treat scores as a good guide, not as a taste test.

## The data in pictures

Made from this dataset by `scripts/make_pngs.py`. Each picture shows all 2,501 foods and their 3.1 million pair scores.

![Pairing map: foods that go well together sit close](images/01_pairing_map.png)

| Picture | What it shows |
|---|---|
| [Pairing map, partners close](images/01_pairing_map.png) | Foods laid out so natural partners sit near each other |
| [Pairing map, same habits](images/02_pairing_map_habits.png) | Foods laid out by who they pair with, which separates clusters cleanly |
| [Food groups on the map](images/03_food_groups_on_the_map.png) | Where each of the 15 food groups lives |
| [Whole matrix](images/04_whole_matrix.png) | All 3.1 million pair scores in one sorted heatmap |
| [Who pairs with whom](images/05_who_pairs_with_whom.png) | Average score between food groups and between cooking roles |
| [What makes a pair work](images/06_what_makes_a_pair.png) | Which flavor features drive a good pairing |
| [Friendly vs picky foods](images/07_friendly_vs_picky.png) | Which foods go with everything and which clash with half the pantry |
| [Recipes vs the model](images/08_recipes_vs_model.png) | Where what people cook and what the score says disagree |
| [Look-alikes sit together](images/09_look_alikes_sit_together.png) | Close-ups of the habits map: a food's nearest neighbours are the foods you would swap for it |
| [Partners sit together](images/10_partners_sit_together.png) | Close-ups of the partner map: a food's nearest neighbours are the foods that pair best with it |
| [Landscape of look-alikes](images/11_landscape_of_look_alikes.png) | Families of foods that pair alike, found from pairing habits alone (`scripts/make_landscape.py`) |
| [Look-alikes share partners](images/12_same_partners.png) | Beef vs lamb, strawberry vs raspberry and more: two foods that pair alike get along with the same foods |

## Read this before you trust it
- Most profiles and labels were produced by language models (DeepSeek) with USDA, FlavorDB and Wikidata snippets as context, calibrated on hand-made examples. A person has not checked every one. One profile (`oleo__as_is`) was written by hand because the model could not place the word.
- 120 foods are flagged `tags_needs_review`. Cuisines and origins for foods where the model runs disagreed were settled by a three-run majority vote.
- 289 variants have no profile (odd prep states such as "dried" ginger ale) and therefore no pair scores.
- Recipe statistics come from public recipe sites and are counts of co-occurrence, not recipes. No recipe text is included.

## Cleaning history
V1 was the raw build. This version merged 230 duplicate foods, removed 146 non-foods and generic words, fixed categories, names and descriptions, resolved unsure origins, removed foods with no flavor of their own, and gave 73 more foods profiles. Every change is in `changes/`.

## License and sources
See `LICENSE_NOTICE.md` and `SOURCES.md`. In short: this dataset is for **non-commercial use** (CC BY-NC-SA 4.0), because it builds on FooDB, which is non-commercial. Credit the sources listed in `SOURCES.md`. The descriptions in `data/blurbs.csv` are CC BY-SA 4.0 (they contain Wikipedia text).
