# Renders

1600 × 1200 JPEG, shown in the Pictures section of the site.

- `case/` closed case: lid, front 3/4, hinge side, latch, underside
- `open/` lid open: empty inserts, with uConsole, lid at 180°
- `tpu/` TPU tray, lid insert, exploded stack
- `vault/` DATA//VAULT with cover on and off
- `handle/` stand handle on the case, alone, as a desk stand (alone and clipped to the case), on a wall peg

Regenerate after `tools/build.sh`:

    tools/render.sh                  # all
    SHOTS=case/top tools/render.sh   # one

The uConsole is the official ClockworkPi 3D model (GPL-3.0), for illustration only.

Concept sources of the stand handle stay in `concepts/stand-handle`; they are not rendered on the site.
