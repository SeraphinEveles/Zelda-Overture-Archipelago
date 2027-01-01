# Zelda: Overture

## What is a check?

- Every item lying in a room, including keys, maps, bombs and rupees.
- Every special item cave and room, the four heart container caves, the Power Bracelet and the 1/2 magic room.
- The first purchase of each different shop item. Shops sell nothing else, and an item leaves every
  shop once it is bought. Turn off `cheap_shop_checks` (up to 255 rupees), `expensive_shop_checks`
  (over 255) or `shop_checks` (all of them) to leave those places empty. The normal shop items are then still in the
  item pool, in place of some rupees and bombs. The potion shop is the exception: it sells ordinary
  potions once its checks are bought, or from the start if they are not checks.

The slash room in Level 1 is optional and gives you the slash as normal. Enemy drops are not checks. The 13 money caves are only checks if you turn on `money_caves`.

## What is the goal?

Collect the required Triforce pieces, defeat Ganon and touch Zelda.

## Good to know

- Sword caves and medal caves keep their heart requirements. Items you receive never need hearts.
- Bomb walls and bombable caves are in logic once you have any sword, because enemies drop bombs.
- Later levels are only in logic once you are strong enough. You can still go in early if you like.

| Level | Hearts | Sword | Ring |
|-------|--------|-------|------|
| 1, 2 | 3 | Any | - |
| 3 | 4 | Any | - |
| 4 | 5 | Any | - |
| 5 | 7 | White or better | - |
| 6 | 8 | White or better | Blue or better |
| 7 | 8 | White or better | - |
| 8 | 10 | Magic or better | Blue or better |
| 9 | 13 | Magic or better | Red or better |

- Candles need magic, so you also need any of the magic rings.
- Bombing around locked doors is in logic. Keys count as enough for a room when you can get there whichever doors you
  spent them on.
- 100 rupees is the most common filler item.
- If Link loses gear he was sent, such as a shield to a Like Like, he gets it back the next time the quest connects.
- Level 9 has no small keys. You need the Magic Key.
- You start able to carry 99 rupees, so shop items that cost more than that need a bigger wallet.
