# Perception-Creative2

A Manim Community Edition project for class visuals. The shared scene style is defined in [`project_style.py`](project_style.py).

## Requirements

- Python 3.13
- Manim Community Edition and its Python dependencies, pinned in `requirements.txt`
- MiKTeX for LaTeX formula rendering (install separately from Python)

## Setup in Windows Command Prompt

Install MiKTeX once on a machine if it is not already installed:

```cmd
winget install --id MiKTeX.MiKTeX --exact --source winget
```

Open a new Command Prompt after installing MiKTeX so its tools are available on `PATH`. Then, from the project directory, create and activate the virtual environment and install the pinned Python packages:

```cmd
py -3.13 -m venv .venv
.venv\Scripts\activate.bat
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

MiKTeX may offer to install extra TeX packages the first time a formula is rendered; allow it to do so. Manim 0.22.1 uses PyAV, so a separate FFmpeg installation is not required.

## Render scenes

Scene 1 starter file:

```cmd
python -m manim -pql scenes\scene_1.py Scene1
```

Preview the starter scene at low quality:

```cmd
python -m manim -pql test_scene.py FormulaFactorization
```

Render at 1080p, 60 fps:

```cmd
python -m manim -qh test_scene.py FormulaFactorization
```

Videos are written under `media\videos\<scene-file>\<quality>\`. Use `-p` to open the rendered video after Manim finishes.

## Shared visual style

Use `project_style.py` for the project's fonts, colors, dimensions, and reusable `make_box` and `make_arrow` helpers. Import it in each scene and apply `style.apply_scene_style(self)` before adding objects.

The selected **Editorial Math** direction uses:

- **Font:** Georgia. Each teammate needs Georgia installed; otherwise Manim will substitute another font and text may look different.
- **Background:** warm paper (`#F7F2E9`)
- **Blocks:** pale sage fill (`#D8E6DF`) with deep teal outlines (`#286F6C`)
- **Text:** charcoal (`#1F2933`)
- **Arrows and highlights:** terracotta (`#C85C3A`)
- **Proportions:** boxes use the golden ratio by default.

Keep the palette restrained, preserve strong text/background contrast, and prefer consistent spacing, line weights, and font sizes. Change shared defaults in `project_style.py` rather than defining new scene-specific colors or fonts.
