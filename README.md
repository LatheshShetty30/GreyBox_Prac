# AI Greybox Lab

Original 5v5 tactical-shooter maps, designed with Claude and blocked out in Unreal Engine 5. The whole process is documented.

The idea is to describe a map in plain language and have Claude produce a geometry spec. Python tools then validate the timings and render a top-down preview, and a UE5 editor script builds the blockout. Every iteration, including every mistake, is logged in each map's `process-log.md`.

## Pipeline

```
brief.md ──► Claude writes spec.json ──► validate_spec.py (timings, metrics)
                       ▲                         │
                       │                   preview_2d.py (top-down PNG)
                       │                         │
                 feedback / log  ◄── build_greybox.py in UE5 ──► playtest in PIE
```

## Quick start

1. Python 3.10+ with `matplotlib` and `numpy` (`pip install matplotlib numpy`).
2. Validate and preview the calibration map:
   ```bash
   python tools/greybox/validate_spec.py maps/00_metrics_gym/spec.json
   python tools/greybox/preview_2d.py   maps/00_metrics_gym/spec.json
   ```
3. Set up UE5 by following [docs/ue5-setup.md](docs/ue5-setup.md), then build the gym in a fresh level.
4. Start a real map by following [docs/workflow.md](docs/workflow.md).

## Maps

| # | Map | Concept | Status |
|---|-----|---------|--------|
| 00 | Metrics Gym | Calibration: cover heights, gap widths, ramp angles, run timing | pipeline test |
| 01–11 | **Original map collection** | 11 static greyscale floor plans, 8 two-site and 3 three-site. See [maps/README.md](maps/README.md) | v1 |

## Docs

- [Design rules & metrics](docs/design-rules.md)
- [Spec format](docs/spec-format.md)
- [Workflow](docs/workflow.md)
- [UE5 setup](docs/ue5-setup.md)
- [Reference study](docs/reference-study/README.md)
