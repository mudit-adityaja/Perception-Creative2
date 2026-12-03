"""Scene 1 v2: introduce SuperMap's online object memory with the shared rover."""

from pathlib import Path

import numpy as np
from manim import *

import project_style as style
from scenes.rover import CAMERA_PUSH, CAMERA_RISE, make_rover


PROJECT_ROOT = Path(__file__).resolve().parents[1]
NARRATION_PATH = PROJECT_ROOT / "assets" / "scene_1_narration.m4a"
NARRATION_DURATION = 42.0


def box_3d(width, depth, height, center, color):
    """Create a simple solid rectangular object in the room."""
    return (
        Cube(side_length=1, fill_color=color, fill_opacity=1)
        .set_stroke(color=style.BLOCK_OUTLINE_COLOR, width=1.1)
        .scale([width, depth, height])
        .move_to(center)
    )


def make_room():
    """Build an open-front isometric room with a soft editorial palette."""
    floor = (
        Rectangle(width=9.8, height=7.4)
        # Leave the plane unfilled. Cairo's 3D painter ordering can composite
        # even translucent floor fill over elevated objects during later HUD
        # animations; the outline still defines the floor clearly.
        .set_fill("#E8E1D6", opacity=0)
        .set_stroke("#C8BDAE", width=2)
        .move_to([0, 0, -0.05])
    )
    back_wall = (
        Rectangle(width=9.8, height=4.0)
        .rotate(90 * DEGREES, axis=RIGHT)
        # Like the floor, keep this plane outline-only so Cairo's 3D painter
        # ordering cannot composite its fill over the scene during HUD motion.
        .set_fill("#EFE8DD", opacity=0)
        .set_stroke("#C8BDAE", width=2)
        .move_to([0, 3.7, 1.95])
    )
    left_wall = (
        Rectangle(width=4.0, height=7.4)
        .rotate(90 * DEGREES, axis=UP)
        .set_fill("#E3D9CC", opacity=0.32)
        .set_stroke("#C8BDAE", width=2)
        .move_to([-4.9, 0, 1.95])
    )
    return VGroup(floor, back_wall, left_wall)


def make_chair(center):
    """A small upholstered chair built from simple 3D geometry."""
    x, y, _ = center
    parts = VGroup(
        box_3d(1.25, 1.05, 0.2, [x, y, 0.86], "#286F6C"),
        box_3d(1.25, 0.18, 1.28, [x, y + 0.49, 1.57], "#286F6C"),
    )
    for dx in (-0.49, 0.49):
        for dy in (-0.4, 0.4):
            parts.add(
                Line3D(
                    [x + dx, y + dy, 0.08],
                    [x + dx, y + dy, 0.75],
                    color="#604A3D",
                    thickness=0.055,
                )
            )
    return parts


def make_plant(center):
    """A potted plant with a visible leaf canopy."""
    x, y, _ = center
    pot = Cylinder(radius=0.34, height=0.58, direction=OUT, resolution=(10, 20))
    pot.set_fill("#C85C3A", opacity=1).set_stroke("#A74931", width=1.2)
    pot.move_to([x, y, 0.32])

    stem = Line3D([x, y, 0.6], [x, y, 1.35], color="#3F7856", thickness=0.06)
    leaves = VGroup(
        Sphere(radius=0.34).scale([0.8, 0.65, 1.35]).move_to([x, y, 1.4]),
        Sphere(radius=0.31).scale([0.95, 0.7, 1.2]).move_to([x - 0.25, y, 1.18]),
        Sphere(radius=0.31).scale([0.95, 0.7, 1.2]).move_to([x + 0.25, y + 0.03, 1.2]),
        Sphere(radius=0.28).scale([0.75, 0.65, 1.25]).move_to([x - 0.12, y + 0.14, 1.58]),
    )
    for leaf in leaves:
        leaf.set_fill("#638B62", opacity=1).set_stroke("#4B704E", width=0.8)
    return VGroup(pot, stem, leaves)


def make_cart(center):
    """A compact wheeled cart that enters after the plant is archived."""
    x, y, _ = center
    cart = VGroup(
        box_3d(1.15, 0.76, 0.58, [x, y, 0.78], "#D8E6DF"),
        box_3d(1.2, 0.1, 0.1, [x, y - 0.36, 1.11], "#286F6C"),
        Line3D([x, y + 0.3, 1.05], [x, y + 0.3, 1.75], color="#286F6C", thickness=0.07),
        Line3D([x, y + 0.3, 1.75], [x, y - 0.24, 1.75], color="#286F6C", thickness=0.07),
    )
    for dx in (-0.46, 0.46):
        for dy in (-0.28, 0.28):
            wheel = Sphere(radius=0.15).move_to([x + dx, y + dy, 0.22])
            wheel.set_fill("#51463F", opacity=1).set_stroke("#51463F", width=0.5)
            cart.add(wheel)
    return cart


def make_frustum(eye):
    """Build a translucent viewing frustum aimed at the chair and plant."""
    origin = np.array(eye)
    far_corners = [
        np.array([2.8, -2.35, 0.12]),
        np.array([2.8, 1.25, 0.12]),
        np.array([2.8, 1.25, 2.35]),
        np.array([2.8, -2.35, 2.35]),
    ]
    face = Polygon(
        *far_corners,
        fill_color="#6E9F95",
        fill_opacity=0.04,
        stroke_color="#286F6C",
        stroke_width=1.5,
    )
    rays = VGroup(
        *(Line3D(origin, corner, color="#286F6C", thickness=0.025) for corner in far_corners)
    )
    return VGroup(face, rays)


def make_prompt_banner():
    panel = RoundedRectangle(width=12.6, height=0.76, corner_radius=0.14)
    panel.set_fill("#FFFDF8", opacity=0.97).set_stroke(style.BLOCK_OUTLINE_COLOR, width=2)
    prompt = Text(
        "“Go to the chair that was next to the plant earlier”",
        font=style.FONT_FAMILY,
        font_size=25,
        color=style.TEXT_COLOR,
    )
    prompt.move_to(panel)
    return VGroup(panel, prompt).move_to([0, 3.28, 0])


def make_comparison_card(width, title, detail, *, result=False):
    fill = style.BLOCK_FILL_COLOR if result else "#F4EEE4"
    outline = style.BLOCK_OUTLINE_COLOR if result else "#B8AA97"
    panel = RoundedRectangle(width=width, height=1.0, corner_radius=0.12)
    panel.set_fill(fill, opacity=0.98).set_stroke(outline, width=2.2 if result else 1.5)
    heading = Text(
        title,
        font=style.FONT_FAMILY,
        font_size=17,
        weight=BOLD,
        color=style.TEXT_COLOR,
    ).move_to(panel.get_center() + UP * 0.17)
    subheading = Text(
        detail,
        font=style.FONT_FAMILY,
        font_size=12.5,
        color=style.TEXT_COLOR,
        line_spacing=0.9,
    ).move_to(panel.get_center() + DOWN * 0.2)
    card = VGroup(panel, heading, subheading)
    if result:
        glow = RoundedRectangle(width=width + 0.1, height=1.1, corner_radius=0.15)
        glow.set_fill(opacity=0).set_stroke(style.ARROW_COLOR, width=2, opacity=0.7)
        glow.move_to(card)
        glow.set_z_index(-1)
        card.add_to_back(glow)
    return card


def make_comparison_arrow():
    return Arrow(
        LEFT * 0.22,
        RIGHT * 0.22,
        buff=0,
        color=style.ARROW_COLOR,
        stroke_width=3.5,
        max_tip_length_to_length_ratio=0.5,
    )


class Scene1V2(ThreeDScene):
    def construct(self):
        style.apply_scene_style(self)
        self.set_camera_orientation(phi=67 * DEGREES, theta=-52 * DEGREES, zoom=0.72)

        room = make_room()
        chair = make_chair([2.1, -0.05, 0])
        plant = make_plant([0.7, -0.08, 0])
        cart = make_cart([0.5, -0.1, 0])
        robot_center = np.array([-3.0, -1.45, 0.38])
        robot_eye = robot_center + np.array([CAMERA_PUSH, 0, CAMERA_RISE])
        robot = make_rover().shift(robot_center)
        frustum = make_frustum(robot_eye)

        prompt = make_prompt_banner().move_to([0, 3.28, 0])
        offline_card = make_comparison_card(3.35, "Offline Open-Vocab", "Static · minutes to hours")
        realtime_card = make_comparison_card(3.55, "Real-Time SLAM", "Closed-set · short-term")
        supermap_card = make_comparison_card(
            4.15,
            "SuperMap",
            "Live 4D Open-Vocabulary Memory",
            result=True,
        )
        comparison = VGroup(
            offline_card,
            make_comparison_arrow(),
            realtime_card,
            make_comparison_arrow(),
            supermap_card,
        ).arrange(RIGHT, buff=0.12)
        comparison.scale_to_fit_width(config.frame_width - 0.7)
        comparison.move_to([0, -2.48, 0])

        self.add_sound(str(NARRATION_PATH), time_offset=0)
        self.add_fixed_in_frame_mobjects(prompt, comparison)
        for overlay in (prompt, comparison):
            overlay.set_z_index(1000)
        prompt.set_opacity(0)
        comparison.set_opacity(0)

        # Use distinct draw-order layers so room surfaces stay behind the
        # frustum and props throughout their animations.
        room[0].set_z_index(-1000)
        room[1].set_z_index(-900)
        room[2].set_z_index(-900)
        frustum[0].set_z_index(100)
        frustum[1].set_z_index(110)
        for object_mobject in (chair, plant, cart):
            object_mobject.set_z_index(200)
        robot.set_z_index(300)

        # Establish the room surfaces first.  The floor is fully drawn before
        # any furniture fades in, so it cannot wash over the props afterward.
        self.add(room)
        self.add(chair, plant, robot, frustum)
        self.play(
            FadeIn(plant),
            FadeIn(chair),
            FadeIn(robot),
            FadeIn(frustum),
            prompt.animate.set_opacity(1),
            run_time=1.8,
        )
        self.wait(4.2)

        # The robot looks away while the world changes; the plant remains in memory.
        self.play(
            Rotate(frustum, angle=92 * DEGREES, axis=OUT, about_point=robot_eye),
            Rotate(robot, angle=92 * DEGREES, axis=OUT, about_point=robot_center),
            run_time=2.4,
        )
        self.play(
            FadeOut(plant),
            FadeIn(cart, shift=LEFT * 0.45),
            # Cairo's 3D sorting causes a brief overlap at this angle; ease
            # the chair transparency over the same interval instead of
            # letting it appear to pop in and out behind the floor/cart.
            chair.animate.set_opacity(0.72),
            run_time=1.5,
            rate_func=smooth,
        )
        self.play(
            Rotate(frustum, angle=-92 * DEGREES, axis=OUT, about_point=robot_eye),
            Rotate(robot, angle=-92 * DEGREES, axis=OUT, about_point=robot_center),
            run_time=3.2,
        )

        # Reveal the comparison later and pace its highlights across the narration.
        self.wait(max(0, 22.5 - self.time))
        self.play(comparison.animate.set_opacity(1), run_time=2.0)
        self.wait(max(0, 27.0 - self.time))
        self.play(Indicate(offline_card, color=style.ARROW_COLOR, scale_factor=1.04), run_time=1.4)
        self.wait(max(0, 32.0 - self.time))
        self.play(Indicate(realtime_card, color=style.ARROW_COLOR, scale_factor=1.04), run_time=1.5)
        self.wait(max(0, 38.0 - self.time))
        self.play(Indicate(supermap_card, color=style.BLOCK_OUTLINE_COLOR, scale_factor=1.05), run_time=1.2)
        self.wait(max(0, NARRATION_DURATION - self.time))
