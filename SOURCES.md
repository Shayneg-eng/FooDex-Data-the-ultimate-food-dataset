# Sources and credits

FooDex Data combines several public sources with model-generated content. **This dataset is for non-commercial use.** The licenses below are what each source states; "unclear" means we could not find a stated data license, so we treat it as credit-required and non-commercial. This is not legal advice.

| what | source | license we found |
|---|---|---|
| Food list, food groups, links between foods | FooDB (foodb.ca) | CC BY-NC 4.0: commercial use or redistribution needs the authors' permission |
| Food list, aroma compounds, taste hits, categories | FlavorDB (Garg et al., NAR 2018) | no data license found: unclear |
| Food-to-food links, node list | FlavorGraph (Park et al., Sci. Rep. 2021) | no license found: unclear |
| Molecular taste labels | ChemTastesDB (Rojas et al.) | CC BY 4.0 |
| Nutrition lab values per variant (`usda_*` columns) | USDA FoodData Central | public domain, CC0 1.0 (they ask that you list FoodData Central as the source) |
| Food ids and names, links between foods | Wikidata | CC0 |
| Descriptions (`data/blurbs.csv`) | Wikipedia | CC BY-SA 4.0 (URL in `blurb_source_url`) |
| Descriptions, a few | CooksInfo, Sporked, Healthline | paraphrased only (see `blurb_match`); original texts are not licensed to us |
| Descriptions, the rest | model-written | CC BY-SA 4.0 (our own) |
| Recipe co-occurrence and recipe counts | Yummly "What's Cooking" (Kaggle) and Epicurious (Kaggle upload of a site scrape) | unclear: no license stated; only counts, no recipe text |
| Nutrition and portion weights (`food_nutrition_per_100g.csv`, `food_portions.csv`) | USDA FoodData Central, SR Legacy (April 2018) | public domain, CC0 1.0 |
| Kitchen notes, substitutes, other names, season months, and the food-to-USDA matching | generated with Claude models | ours |
| Pairing review, food hierarchy, the 210 newest foods | generated with Claude models | ours |
| Tags, origins, cuisines, flavor profiles, pair labels | generated with DeepSeek models, plus about 3,900 hand-made pair labels | ours |

Credit to give when you use this dataset: FooDex Data, built on FooDB, FlavorDB, FlavorGraph, ChemTastesDB, USDA FoodData Central, Wikidata and Wikipedia.
