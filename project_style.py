"""Shared visual style and reusable shapes for Perception-Creative2 scenes."""

from manim import Arrow, BOLD, MathTex, Rectangle, SurroundingRectangle, Text, VGroup


# Editorial Math palette: warm paper, deep teal, sage, terracotta, and charcoal.
FONT_FAMILY = "Georgia"
BACKGROUND_COLOR = "#F7F2E9"
BLOCK_FILL_COLOR = "#D8E6DF"
BLOCK_OUTLINE_COLOR = "#286F6C"
TEXT_COLOR = "#1F2933"
ARROW_COLOR = "#C85C3A"

# Shared layout and weight defaults.
GOLDEN_RATIO = (1 + 5**0.5) / 2
BLOCK_WIDTH = 2.6
BLOCK_HEIGHT = BLOCK_WIDTH / GOLDEN_RATIO
BLOCK_FILL_OPACITY = 0.9
BLOCK_STROKE_WIDTH = 4
LABEL_FONT_SIZE = 34
ARROW_STROKE_WIDTH = 5
ARROW_BUFF = 0.12
FORMULA_FONT_SIZE = 34
FORMULA_OPERATOR_FONT_SIZE = 38
FORMULA_BOX_BUFF = 0.16
FORMULA_LABEL_FONT_SIZE = 17
EMPHASIS_SCALE_FACTOR = 1.015
EMPHASIS_RUN_TIME = 0.8
INPUT_EMPHASIS_RUN_TIME = 2.8


def apply_scene_style(scene):
    """Apply the project background to a Manim scene."""
    scene.camera.background_color = BACKGROUND_COLOR


def make_box(label, center, width=BLOCK_WIDTH):
    """Create a styled, golden-ratio box with a centered label."""
    rectangle = Rectangle(
        width=width,
        height=width / GOLDEN_RATIO,
        stroke_color=BLOCK_OUTLINE_COLOR,
        stroke_width=BLOCK_STROKE_WIDTH,
        fill_color=BLOCK_FILL_COLOR,
        fill_opacity=BLOCK_FILL_OPACITY,
    ).move_to(center)
    text = Text(
        label,
        font=FONT_FAMILY,
        font_size=LABEL_FONT_SIZE,
        weight=BOLD,
        color=TEXT_COLOR,
    ).move_to(rectangle)
    return VGroup(rectangle, text)


def make_arrow(start, end):
    """Create a project-style connector between two points."""
    return Arrow(
        start,
        end,
        buff=ARROW_BUFF,
        color=ARROW_COLOR,
        stroke_width=ARROW_STROKE_WIDTH,
        max_tip_length_to_length_ratio=0.22,
    )


def make_formula_box(expression):
    """Create a LaTeX formula term in the shared sage-and-teal box style."""
    formula = MathTex(expression, font_size=FORMULA_FONT_SIZE, color=TEXT_COLOR)
    frame = SurroundingRectangle(
        formula,
        buff=FORMULA_BOX_BUFF,
        color=BLOCK_OUTLINE_COLOR,
        stroke_width=BLOCK_STROKE_WIDTH,
        fill_color=BLOCK_FILL_COLOR,
        fill_opacity=BLOCK_FILL_OPACITY,
    )
    frame.set_z_index(0)
    formula.set_z_index(1)
    return VGroup(frame, formula)


def make_formula_label(label):
    """Create a caption for a boxed formula term."""
    return Text(
        label,
        font=FONT_FAMILY,
        font_size=FORMULA_LABEL_FONT_SIZE,
        color=TEXT_COLOR,
    )


def make_formula_operator(operator):
    """Create an unboxed equation operator in the project accent color."""
    return MathTex(
        rf"\boldsymbol{{{operator}}}",
        font_size=FORMULA_OPERATOR_FONT_SIZE,
        color=ARROW_COLOR,
    )
