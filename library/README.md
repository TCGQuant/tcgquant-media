# Cutout library

Approved, transparent product cutouts. Reuse these before cutting a product again.

Rule: every new card or sealed cutout that isn't already here gets added as soon as it's approved.

- `sealed/{tcgplayer_product_id}.png` - transparent PNG, already checked.
- `sealed/index.json` - name, game, source photo, date approved.
- `cards/{tcgplayer_product_id}.png` - transparent card cutout at full scan resolution (rounded corners, full border kept, corners checked on black).
- `cards/index.json` - name, set, source, date approved.

Workflow for a new product:
1. Get the cleanest full-product photo (no frame cropping; prefer transparent or non-white backgrounds).
2. Cut with `automation/cutout.py` (cut5: white print kept, pale-art PATCH polygons per image). For boxes with large white artwork panels (e.g. booster bundles), use `automation/hullcut.py`: union of convex hulls of the printed box and each white panel, giving straight edges with no white rim.
3. Check at full size on a dark background against the source photo: no missing corners, no white rims, white print kept.
4. Only then add it here and use it in a post.
