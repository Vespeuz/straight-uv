<!-- markdownlint-disable MD032 MD033 -->
# 📐 **Straight UV**

<p align="center">
  <a href="https://github.com/Vespeuz/straight-uv/releases/latest">
    <img width="100%" src="assets/banner.svg" alt="Straight UV — selected faces laid out in one straight UV strip">
  </a>
</p>

<p align="center">
  <a href="https://github.com/Vespeuz/straight-uv/releases/latest"><img src="https://img.shields.io/badge/VERSION-1.0.1-FF5A1C?style=for-the-badge" alt="Version 1.0.1"></a>
  <img src="https://img.shields.io/badge/BLENDER-4.2%2B%20%7C%20TESTED%205.2-F5792A?style=for-the-badge&logo=blender&logoColor=white" alt="Blender 4.2+, tested on 5.2">
  <img src="https://img.shields.io/badge/SINGLE%20FILE-NO%20DEPENDENCIES-2F81F7?style=for-the-badge&logo=python&logoColor=white" alt="Single file, no dependencies">
  <img src="https://img.shields.io/badge/MULTI--OBJECT-ONE%20STRIP-2EA043?style=for-the-badge" alt="Multi-object, one strip">
</p>

---

## 🤔 **What is this add-on all about?**

**Straight UV** projects every selected face along its own normal and lays them all out in **one straight UV strip** — in a single click.

* **One click, one strip** — each selected face becomes its own UV island, lined up in order. No manual unwrapping, no packing.
* **True-to-shape projection** — every face is flattened onto its own plane, so rectangles stay rectangles and proportions stay honest.
* **Order under your control** — faces you click-picked come first, then the rest in mesh order. Flip the lot with **Reverse Order**.
* **Multi-object Edit Mode ready** — select faces across several meshes and they all share one strip.
* **One readable script** — no dependencies, no external files, no bloat.

---

## ⚡ **Installation**

1. **[Download `straight_uv.zip`](https://github.com/Vespeuz/straight-uv/releases/latest/download/straight_uv.zip)**
2. Open **Edit → Preferences → Add-ons**
3. Click **Install from Disk...** and pick the zip
4. Enable **Straight UV**

> 💡 _Prefer doing it by hand? Zip the `straight_uv/` folder yourself and install that instead._

---

## 🚀 **Quick start**

1. Select a mesh and enter **Edit Mode**
2. Select the faces you want to straighten — pick them in order if you care about order
3. Press **N** in the 3D Viewport and open the **Straight UV** tab
4. Hit **Straight Unwrap**

**What you get:**

* a separate UV island for every selected face
* all of them in one straight strip — left → right by default, top → bottom if you switch Direction
* your active UV layer, updated in place (a `UVMap` layer is created if there's none)
* unselected faces and loops left completely untouched

> ⚠️ _Runs in Edit Mode only. Faces that flatten to zero area are skipped, and Blender tells you how many._

---

## ⚙️ **Options**

All settings live in the **Straight UV** sidebar tab, right under the button.

| Setting | Options | What it does |
|:--|:--|:--|
| **Direction** | Horizontal / Vertical | Lay the strip out left → right, or top → bottom |
| **Spacing** | number (UV units) | Gap between consecutive faces; `0` = continuous strip |
| **Alignment** | Bottom / Center / Top | Line faces up on the low edge, the strip axis, or the high edge (left / center / right when Vertical) |
| **Rotation** | Automatic / Automatic + 90° / Keep Upright (World Up) | Automatic runs the longest side along the strip; + 90° turns it across; Keep Upright keeps world Z pointing up in UV (world Y for flat faces), so connected walls stay consistent |
| **Scale Mode** | Preserve Texel Density / Uniform Height | Preserve Texel Density: 1 world unit = 1 UV unit. Uniform Height: every face gets the same strip thickness, width follows its aspect |
| **Normalize to 0-1 UV Space** | On / Off | On: uniformly scales the finished strip to fit (and fill) the 0–1 tile. Off: raw scale — the strip can spill outside 0–1 |
| **Reverse Order** | On / Off | Flip the face order along the strip |

_Defaults: Horizontal · Spacing 0 · Bottom · Automatic · Preserve Texel Density · Normalize On · Reverse Off._

---

## 📝 **Good to know**

* **Face order:** click-picked faces come first, in pick order; the rest follow in mesh order. **Reverse Order** flips the whole list.
* **Across objects:** in multi-object Edit Mode, selected faces from every selected mesh join one strip (objects are taken in name order).
* **Your other UVs stay put:** only loops of selected faces in the active UV layer are written. Unselected faces and other UV layers are left as they were.
* **Normalize scales both ways:** with it on, the strip is scaled up or down to fit the 0–1 tile — a single face fills it just as neatly as a hundred.
* **Spacing too big?** With Normalize on, if `Spacing × (faces − 1)` leaves no room for the faces, the run cancels with an error instead of producing broken UVs.
* **Undo works:** **Ctrl+Z** puts your old UVs back.
* **Keyboard fans:** **F3** → search **Straight Unwrap** runs it without touching the sidebar.
* **Settings are per scene:** they're stored on the scene, so each scene can keep its own strip setup.

---

## 📦 **Repo**

```text
straight-uv
├── assets
│   └── banner.svg          the banner up top
├── straight_uv
│   └── __init__.py         the whole add-on
├── .gitignore
└── README.md
```

---

## 🐛 **Found a bug? Got an idea?**

Open an issue → **[github.com/Vespeuz/straight-uv/issues](https://github.com/Vespeuz/straight-uv/issues)**

**Version 1.0.1** · Made with ❤️ by **[Vespeuz](https://github.com/Vespeuz)**
