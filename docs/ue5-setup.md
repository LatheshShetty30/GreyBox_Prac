# UE5 setup (one time)

Installed engines found on this machine: **UE 5.6** and **UE 5.7**. Either works; pick one and stick to it for the whole project.

## 1. Create the project

- Epic Launcher → Unreal Engine → Launch 5.x → **Games → First Person** template
  (Blueprint; Starter Content is optional). First person gives you the right camera height for judging sightlines.
- Location: `D:\Valorant maps greybox\Unreal`
- Name: `GreyboxLab` (no spaces)

## 2. Enable Python

Edit → Plugins → search **Python Editor Script Plugin** → enable → restart the editor.

## 3. Match the run speed

Open the template character (`BP_FirstPersonCharacter`) → **Character Movement** component → set **Max Walk Speed = 675**. With this set, PIE timings match the validator's predictions.

## 4. One level per map

File → New Level → **Basic** (includes sky and light) → save as `/Game/Maps/L_<map_id>`, for example `L_00_metrics_gym`.

## 5. Run the builder

Open the Output Log (Window → Output Log). In the dropdown next to the input box, select **Cmd**, then paste:

```
py "D:/Valorant maps greybox/tools/greybox/build_greybox.py" "D:/Valorant maps greybox/maps/00_metrics_gym/spec.json"
```

Or use **Tools → Execute Python Script…**, pick `build_greybox.py`, and it will build the spec named in `tools/greybox/active_map.txt`.

What it does:
- Deletes the actors from a previous build of **this map id** (tagged `gb:<id>`) and nothing else
- Spawns cubes for blocks, TriggerBoxes for zones, TextRenderActors for labels, and a PlayerStart if `player_start` is set
- Organises everything in the Outliner under `Greybox/<map_id>/<type>`
- Creates colour material instances once, in `/Game/Greybox/Materials`
- Wraps the whole build in one transaction, so **Ctrl+Z undoes the entire build**

Then press **Play (PIE)** to walk the map.

## 6. Calibrate with the Metrics Gym (do this first)

Build `maps/00_metrics_gym/spec.json` and check:

- [ ] The **+X** and **+Y** marker columns are where `renders/preview.png` shows them (viewed from the Top viewport). If they're mirrored, tell Claude and the convention will be fixed.
- [ ] All 4 ramps along X **rise toward +X**, and the Y ramp rises toward +Y.
- [ ] The 50 m run track takes about **7.4 s** in PIE. If it doesn't, check Max Walk Speed.
- [ ] Cover row (50/100/130/160/200/250): note which heights you can see over when standing or crouched, and which you can jump onto.
- [ ] Gap row (100…600): note which gaps feel like a door, a corridor, or a choke.
- [ ] Ramps (15/25/35/45°): note which are walkable.
- [ ] The tunnel (300 ceiling) doesn't block jumping in an annoying way.
- [ ] Block colours appear. If everything is white, the material colour parameter didn't apply; tell Claude what the Output Log said.

Write the results into `maps/00_metrics_gym/process-log.md` and update `docs/design-rules.md` with the real numbers.

## 7. Screenshots

- Top-down: Top viewport, Lit, press **F11** for immersive mode, or use **High Resolution Screenshot** (viewport ▼ menu). Saved to `Unreal/GreyboxLab/Saved/Screenshots/`; copy the keepers into `maps/<id>/renders/`.
- Perspective: pilot the camera or use PIE + `HighResShot 2` in the console.

## Troubleshooting

- `py` command not recognised: the Python plugin isn't enabled, or the Output Log dropdown isn't set to Cmd.
- `ModuleNotFoundError: unreal`: you ran `build_greybox.py` outside UE. Only the validator and preview tools run in normal Python.
- Paths containing spaces must be in double quotes and use forward slashes.
