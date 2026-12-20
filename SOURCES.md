# Sources and credits

FooDex Data combines several public sources with model-generated content. Check each source's own terms before using the data commercially.

| what | source |
|---|---|
| Food list, links between foods | FooDB, FlavorDB, Wikidata, FlavorGraph |
| Nutrition lab values per variant (`usda_*` columns) | USDA FoodData Central (public domain) |
| Aroma compounds and taste hits | FlavorDB |
| Recipe co-occurrence and recipe counts | Yummly and Epicurious recipe collections |
| Descriptions (`blurb_*`) | Wikipedia (CC BY-SA 4.0, URL in `blurb_source_url`), a few from CooksInfo, Sporked and Healthline (paraphrased, see `blurb_match`), and model-written text |
| Tags, origins, cuisines, flavor profiles, pair labels | generated with DeepSeek models, plus 4,012 hand-made pair labels |

Wikipedia text is licensed CC BY-SA 4.0: https://creativecommons.org/licenses/by-sa/4.0/
