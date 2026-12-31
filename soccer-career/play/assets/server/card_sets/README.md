# Growth card sets

One file per set: `s<N>.json`. Each set replaces the whole growth card pool for 14 days, starting Monday 00:00 UTC (09:00 KST).

- **Format:** kit schema in `docs/GROWTH-CARD-SETS.md` §1. §1.9 lists the hard bounds and §1.10 what kit 1 cannot express. The schema is the contract. The client parser (`lib/model/growth_kit.dart`) and the Worker validator reject anything else.
- **Schedule:** `from` = `2026-12-07T00:00:00Z` + 14 d × (N − 1). So s1 = 12-07, s2 = 12-21, s3 = 01-04.
- **Layout in a file:** one card per block. The header line carries code, rarity, family, glyph, tag and gates; then `name`, then the effect parts.

## Adding a set

1. Copy the structure rules from §5 / §8 "Set 1 composition":
   - 12 reserves: 3 jobs (fatigue / condition guard / trust guard) × C/R/E/U, with legacy numbers. `reserve`, `repeatable`, `seasons: 1`, no gates. Each job keeps one family across its four rarities.
   - Each position gets C1 R2 E2 U2 L1. Position cards carry the paid position pack, so price them at today's value.
   - Academy C/R/E/U (the youth pack's merit).
   - 4 late-route rares. At least 3 must be unconditional: no `require`, `grants`, `costs` or gamble.
   - 6 cards per stage: youth / growth / prime / veteran.
   - About 20 ungated cards. At least 6 legends in the whole set, and at least 3 legend families with no gate and no `require`, `grants`, `costs` or gamble. A legend round needs 3 valid legend families or it steps down to unique, so these keep it open for a player with no national caps and for one at full caps (all 99, trust 99, condition 100).
2. Write ko + en names first. The other 10 locales come later in a separate pass; the parser rejects the set until all 12 exist.
3. Price each card against the nearest legacy card of the same rarity and trigger frequency. Tier means are in `tool/balance/growth_card_tier_means.json`.
4. Run `flutter test tool/card_set_check_test.dart --dart-define=CARD_SET=server/card_sets/s<N>.json`, then the balance runs in §5.
5. Add the set to `server/src/card_set_manifest.ts` and deploy the Worker. Bump `rev` on every change after the first deploy.

## Naming rules

- Every name is new. Do not reuse any legacy card name (ko or en) or a name from an earlier set. Avoid near-copies of legacy names too.
- ko names in Hangul, at most 10 characters. en names in natural English, at most 22 characters.
- No real competitions, clubs, people or trademarks. Never write 월드컵 / World Cup, 챔피언스리그 / Champions League, or 발롱도르 / Ballon d'Or. The award is "세계 올해의 선수" / "World Player of the Year".
- No emoji. No `summary` / `detail` overrides: text is generated from the kit.
- `family`: camelCase, unique in the set. Exceptions: evolution chains, and the three reserve jobs (one family per job).
- `glyph`: an existing `assets/growth_cards/<glyph>.png`. Within a set, use each glyph on one card only. The reserves are the exception: one glyph per job.

## s1 "세계로 가는 길 / Road to the World" — count by rarity × gate

| Rarity | reserve | position | academy | late route | youth | growth | prime | veteran | ungated | Total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| common | 3 | 5 | 1 | · | 1 | 1 | 1 | 1 | 4 | 17 |
| rare | 3 | 10 | 1 | 4 | 2 | 2 | 1 | 2 | 5 | 30 |
| epic | 3 | 10 | 1 | · | 2 | 2 | 3 | 2 | 5 | 28 |
| unique | 3 | 10 | 1 | · | 1 | 1 | 1 | 1 | 4 | 22 |
| legend | · | 5 | · | · | · | · | · | · | 5 | 10 |
| **Total** | 12 | 40 | 4 | 4 | 6 | 6 | 6 | 6 | 23 | 107 |

## s2 "뜨거운 겨울 / Winter Heat"

Same count by rarity × gate as s1, plus two evolve-only cards (R31, E29) reached from C17. Report: `docs/card-sets/s2.md`.

## s3 "새해 킥오프 / New Year Kickoff"

New Year: resolutions, calendar, lucky money, fireworks, a fresh start (owner 2026-12-26). Same count by rarity × gate as s1 and s2, plus R31 and E29 (from C17), which only come by evolving. Report: `docs/card-sets/s3.md`.

## s4 "쇼타임 / Showtime"

Football as a stage: rehearsal, audition, bit part, lead role, encore, curtain call. First drafted as s3, moved to 2027-01-18 by the owner on 2026-12-26. Same counts, plus three evolve-only cards: R31 and E29 (from C17) and U23 (from E26). Report: `docs/card-sets/s4.md`.
