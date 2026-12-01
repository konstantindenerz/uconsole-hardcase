# Print: uConsole Hardcase v1.0.0

Full notes, material and fit test: [README, Print](../README.md#print). Pictures and 3D model:
https://konstantin-denerz.com/uconsole-hardcase/

Bed at least 235 × 185 mm, 0.4 mm nozzle, no supports. Plates are laid out for 256 × 256; re-arrange on smaller beds.

## Files

- `uconsole-hardcase_v1.0.0_NN_<plate>.3mf`: one plate each, filament per part set for Bambu Studio and OrcaSlicer
  (black = 1, yellow = 2). Check the object list before slicing.
- `stl/`: every part in print orientation, for any other slicer. Load each `*_black` + `*_yellow` pair as one
  multi-part object.
- One colour: `base_black`, `lid_split_black`, `latch_x2_mono`, `handle_mono`, `vault_cover`.

| Plate | Material |
|---|---|
| 01 fit_test | PLA black + yellow |
| 02 base | PLA black + yellow |
| 03 lid | PLA black + yellow |
| 04 latches_vault | PLA yellow + black |
| 05 tpu_coupons | TPU 95A |
| 06 tpu_tray | TPU 95A |
| 07 tpu_lid | TPU 95A |
| 08 handle (optional): frame, saddle, 2 pins | matte PLA black + yellow |

## Settings

Textured PEI, 0.2 mm layers, first layer 0.2 mm at 15–20 mm/s, 6 walls, 5 top/bottom layers, 15 % gyroid, prime
tower on. Two-colour plates keep X 20–70, Y 4–34 mm free for the tower.

Print plate 01 first: the uConsole should drop into `fit_frame` with about 0.8 mm play, and the latch should snap shut. For the handle,
try `fit_handle`, `fit_saddle` and `fit_pin` on a strap lug of the printed base. Print saddle and pins on their
sides as placed; give the pins a brim if they don't stick.

## Hardware

See [README, Hardware](../README.md#hardware).
