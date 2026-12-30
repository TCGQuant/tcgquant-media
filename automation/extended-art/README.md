# Extended artworks

Turns an official Pokemon card into a 1080x1350 scene: the Pokemon is always the official card art, only the scenery around it is generated.

- `extend.py ref|art|check <name>`: build the grey reference, compose the final artwork, or draw the config on the card. Config fields are listed at the top of the file.
- `lamatext.py`: removes card text from the art with LaMa, masking only the letters.
- `lamafill.py`: fills marked areas with LaMa (removes a generated detail from scenery, or a card icon from the art).
- `detext.py`: older text removal without a model (flat colour only).
- `title.py`, `lightning.py`: cover title and a one-off effect boost.
- `configs/`: one JSON per card. `mewtwo.json` and `zekrom.json` are the best examples.
- `approved/`: Groudon, Zekrom and Mewtwo, approved Dec 30 2026 for use as covers.
- `raw/`: Mewtwo card scan before and after text removal.
- References sent to the image model: `tests/2026-12-30-extended-art/` and `tests/2026-12-30-cover-test/`.
