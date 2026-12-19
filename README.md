# Scuff textures

Paper and wear textures for the Scuff Figma plugin. They are the author's own images.

Each texture has its own git tag, so one jsDelivr package stays under the 50 MB limit:

    https://cdn.jsdelivr.net/gh/su2pre3me/scuff-textures@tN-v1/tN/{1k,2k,4k,8k,thumb}.jpg

Files are grayscale, seamless JPEG. Black = ink, white = paper. `stats.json` lists sizes and tone statistics.
`tools/prepare.py` rebuilds the tiers from the 8K originals.

To change a texture, commit it on its branch `tN` and tag it `tN-v2` (tags on jsDelivr are cached for good).
