# SophiesBakeries specification, version 0.1

**Status: draft.** The $10.0K tier is worked out in [TIER-10K.md](TIER-10K.md). The other four are outlines: enough to show what each tier is, what it must do, and what has to be decided before it can be designed.

Text marked **[proposed]** is a suggestion that is not in the README and needs the owner's yes or no.

## 1. Rules common to every tier

| Rule | Meaning |
|---|---|
| Upfront ceiling | The tier's price. Covers equipment, tools and sales tax. |
| Monthly ceiling | One third of the upfront ceiling. Covers subscriptions, power and gas, ingredients, and equipment acquisition, maintenance and repairs. |
| Demand unit | One family of 8: mother, father, 6 children. |
| Capacity **[proposed]** | Stated in families of 8 per meal, so tiers can be compared. |
| Baking first **[proposed]** | Every tier bakes its own bread daily. It is a bakery that also cooks, not the reverse. |
| Common recipes **[proposed]** | Recipes are written in grams and baker's percentages, so a $10.0K recipe scales to every tier. [Gastronomix](https://github.com/bcroner/Gastronomix) already has code for this. |
| Common robot interface **[proposed]** | The [Grab-a-Bot](https://github.com/bcroner/GrabABot) Private Chef Bot takes the same recipe format in every tier. |

Each tier costs 100 times the one before it.

| Tier | Upfront | Monthly | Site | Capacity **[proposed]** |
|---|---|---|---|---|
| 1 | $10.0K | $3,333 | Bedroom, motel room, small regional jet galley | 1 family, 3 meals a day |
| 2 | $1.00M | $333,333 | Home kitchen, top-end transoceanic jet galley | 1 family daily, 5 families (40 people) for an event |
| 3 | $100M | $33.3M | Mall or strip-mall restaurant: diner, dive, drive-thru | 15 to 25 families seated per site, plus drive-thru |
| 4 | $10.0B | $3.33B | Standalone restaurant: Mastro's, Fleming's, Burrata, Houston's | 25 to 40 families seated per site |
| 5 | $1.00T | $333B | Landmark: The French Laundry, Noma | 8 to 12 families per service |

## 2. Decision needed: what the three upper prices buy

The $10.0K price matches a real shopping list. The upper three are far above what one restaurant costs:

- A new Texas Roadhouse is expected to average [$8.9M in 2026](https://www.panabee.com/news/texas-roadhouse-earnings-2025-annual). **$100M builds about 11.**
- The French Laundry's four-year renovation cost [$10M](https://www.architecturalrecord.com/articles/13230-the-french-laundry-by-sn%C3%B8hetta-and-envelope-ad). **$1.00T would pay for 100,000 of those.**

The one-third monthly rule has the same problem. Texas Roadhouse restaurants average about [$8.4M a year in sales](https://finance.yahoo.com/news/texas-roadhouse-q4-earnings-call-040842662.html), so 11 of them sell about $94M. The rule would let them spend $400M a year.

Three ways to resolve it:

| Option | Effect |
|---|---|
| **A. Program budget [proposed]** | The price funds many sites plus shared bakeries, farms, training and robot development. Each tier gets a separate cost per site. Keeps the README's prices. |
| B. One site per tier | Prices drop to real single-site costs, roughly $1M to $50M. Loses the 100x steps. |
| C. Spend it all on one site | Keeps the prices, but no known restaurant design could absorb the money. |

Sections 4 to 6 assume A. The monthly rule should also say whether it covers **wages, rent and insurance**. The README does not list them. They do not matter at $10.0K and are among the largest costs from tier 3 up.

## 3. Tier 2: $1.00M, home kitchen and long-range jet galley

- **Purpose:** the best kitchen one household can own, without staff being required.
- **Home:** separate baking room held cool for dough and pastry; deck oven with steam; full-size combi oven; 48 to 60 in induction range; hearth or gas pizza oven; walk-in refrigerator and freezer; spiral mixer and sheeter; blast chiller; pantry and water treatment.
- **Services:** dedicated 240 V circuits, probably a larger electrical service, commercial-grade ventilation with make-up air, backup power, gas optional.
- **Robot:** first tier where a fixed robot arm belongs in the kitchen design.
- **Jet:** a galley insert designed and certified for that aircraft. Most of its cost is engineering and certification, not appliances. It should be a separate budget from the home kitchen.
- **Decide first:** home, jet, or both within the $1.00M? Is construction included?

## 4. Tier 3: $100M, mall and strip-mall restaurants

- **Purpose:** a repeatable small restaurant with a visible bakery counter, open all day.
- **Site:** one standard kitchen that fits an in-line mall unit, an end cap with drive-thru, and a freestanding diner.
- **Kitchen:** deck and rack ovens, combi ovens, griddle, fryers, hood with fire suppression, walk-ins, grease interceptor, pass and drive-thru window.
- **Supply [proposed]:** one central bakery per region makes dough; every site bakes it fresh.
- **Rules:** local health permit, plan review, certified food manager, fire inspection, accessibility, and wage law. All vary by place.
- **Decide first:** cost per site, first city, menu, owned or franchised.

## 5. Tier 4: $10.0B, standalone restaurants

- **Purpose:** an upscale destination in its own building, with full service and a bar.
- **Kitchen:** separate stations for bread, pastry, wood or high-heat grill, raw bar, sauté and garde-manger; dry-aging room; wine storage; private dining kitchen.
- **Staff:** executive chef, head baker, pastry chef, sommelier. Robots stay in prep, dishwashing and hauling, out of guests' sight.
- **Rules:** everything in tier 3, plus liquor licensing and full building design.
- **Decide first:** one concept or several, cost per site, land bought or leased.

## 6. Tier 5: $1.00T, landmark restaurant

- **Purpose:** a place people cross the world to visit, and the research lab for the other four tiers.
- **Site:** restaurant, test kitchen, fermentation lab, mill, bakery, farm and gardens, guest rooms, school.
- **Capacity:** deliberately small. The money goes into people, land, ingredients and research, not seats.
- **Output:** every recipe developed here is published in the common format and tested down to tier 1.
- **Decide first:** location, founding chef and baker, and how the endowment is split between the landmark and the program it supports.

## 7. Names

French Laundry, Noma, Mastro's and the rest are reference points for quality and scale. The designs should be original, and none of these businesses is connected with the project.

## 8. Road to version 0.2

1. Settle section 2 and the open items in [TIER-10K.md](TIER-10K.md).
2. Build the $10.0K kitchen, or a mock-up, and time the two test days.
3. Write the common recipe format with one bread, one pizza and one stew.
4. Flesh out the $1.00M tier.
