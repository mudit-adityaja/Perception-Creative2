"""Scene 3: SuperOdometry, camera calibration, and a shared 3D map."""

import numpy as np
from manim import (
    BOLD, DEGREES, DOWN, ITALIC, LEFT, ORIGIN, OUT, RIGHT, UP, Circle, Create,
    DashedLine, Dot, FadeIn, FadeOut, GrowArrow, Line,
    ParametricFunction, Polygon, Rectangle, RoundedRectangle,
    Sphere, Text, ThreeDCamera, ThreeDScene, Transform, UpdateFromAlphaFunc, VGroup, smooth,
)

import project_style as style
from scenes.rover import CAMERA_PUSH, CAMERA_RISE, make_rover
from scenes.scene_1 import make_chair, make_comparison_card, make_plant, make_room


TEAL = style.BLOCK_OUTLINE_COLOR
SAGE = style.BLOCK_FILL_COLOR
INK = style.TEXT_COLOR
CLAY = style.ARROW_COLOR
PAPER = "#FFFDF8"
RULE = "#D8CABC"
MUTED = "#576963"

CHAIR = np.array([2.1, -0.05, 0.0])
START = np.array([-3.30, -2.65, 0.38])
END = np.array([-1.50, -2.84, 0.38])
LOOK_AT = np.array([2.1, 0.0, 0.82])

INSET_SCALE = 4.25


def label(value, size=23, *, color=INK, bold=False):
    return Text(
        value, font=style.FONT_FAMILY, font_size=size, color=color,
        weight=BOLD if bold else "NORMAL",
    )


def panel(width, height, center, *, fill=PAPER, stroke=RULE):
    return RoundedRectangle(
        width=width, height=height, corner_radius=0.13,
        fill_color=fill, fill_opacity=1, stroke_color=stroke, stroke_width=1.5,
    ).move_to(center)


def normalize(vector):
    return vector / np.linalg.norm(vector)


def camera_frame(body):
    """The camera has a fixed translation and orientation in the body frame."""
    direction = LOOK_AT - body
    heading = normalize(np.array([direction[0], direction[1], 0.0]))
    eye = body + CAMERA_PUSH * heading + CAMERA_RISE * OUT
    right = normalize(np.cross(heading, OUT))
    return eye, heading, right


def route(alpha):
    # A shallow curve keeps the wheeled chassis close to its direction of travel.
    bend = 4 * alpha * (1 - alpha) * np.array([-0.08, -0.06, 0.0])
    return START + alpha * (END - START) + bend


def chair_surfaces():
    """Project a schematic upholstery mask and sample its visible surfaces."""
    x, y, _ = CHAIR
    back = np.array([
        [x - 0.58, y + 0.397, 0.98], [x + 0.58, y + 0.397, 0.98],
        [x + 0.58, y + 0.397, 2.18], [x - 0.58, y + 0.397, 2.18],
    ])
    seat_front = np.array([
        [x - 0.61, y - 0.530, 0.76], [x + 0.61, y - 0.530, 0.76],
        [x + 0.61, y - 0.530, 0.96], [x - 0.61, y - 0.530, 0.96],
    ])
    seat_side = np.array([
        [x - 0.61, y + 0.49, 0.76], [x - 0.61, y - 0.530, 0.76],
        [x - 0.61, y - 0.530, 0.96], [x - 0.61, y + 0.49, 0.96],
    ])
    legs = [
        np.array([
            [x + dx - 0.037, y + dy, 0.08], [x + dx + 0.037, y + dy, 0.08],
            [x + dx + 0.037, y + dy, 0.76], [x + dx - 0.037, y + dy, 0.76],
        ])
        for dx, dy in ((-0.49, 0.40), (-0.49, -0.4), (0.49, -0.4))
    ]

    def points_on(face, columns, rows):
        across, vertical = face[1] - face[0], face[3] - face[0]
        return [
            face[0] + across * u + vertical * v
            for v in np.linspace(0.10, 0.91, rows)
            for u in np.linspace(0.09, 0.91, columns)
        ]

    return [*legs, back, seat_side, seat_front], points_on(back, 8, 11) + points_on(seat_front, 8, 4)


def formula_term(subscript, timed):
    term = Text(
        "T", font=style.FONT_FAMILY, font_size=33, slant=ITALIC, color=TEAL,
    )
    sub = label(subscript, 15, color=TEAL).next_to(term, RIGHT, buff=0.015)
    sub.shift(DOWN * 0.13)
    result = VGroup(term, sub)
    if timed:
        sup = label("(t)", 14, color=TEAL).move_to(sub.get_center() + UP * 0.31)
        result.add(sup)
    return result


class RoomCamera(ThreeDCamera):
    def get_mobjects_to_display(self, *args, **kwargs):
        ordered = super().get_mobjects_to_display(*args, **kwargs)
        # The wall and floor are a backdrop. Keep their outlines behind the
        # shaded furniture while the camera still depth-sorts the furniture.
        return sorted(ordered, key=lambda mobject: mobject.z_index != -20)


class Scene3(ThreeDScene):
    """A 20-second silent plate for the geometric layer voiceover."""

    def __init__(self, **kwargs):
        super().__init__(camera_class=RoomCamera, **kwargs)

    def construct(self):
        style.apply_scene_style(self)
        self.set_camera_orientation(phi=67 * DEGREES, theta=-52 * DEGREES, zoom=0.59)
        self.camera.reset_rotation_matrix()
        screen_offset = np.array([-2.50, -0.13, 0.0])
        self.room_offset = self.camera.get_rotation_matrix().T @ (screen_offset / 0.59)

        room = make_room().shift(self.room_offset).set_z_index(-20)
        plant = make_plant([0.58, 0.30, 0])
        leaves = plant[2]
        # Match Scene 1's canopy dimensions with fewer surface patches.
        for leaf in list(leaves):
            lighter = Sphere(resolution=(9, 14))
            lighter.stretch_to_fit_width(leaf.width)
            lighter.stretch_to_fit_height(leaf.height)
            lighter.stretch_to_fit_depth(leaf.depth)
            lighter.set_fill("#638B62", opacity=1).set_stroke("#4B704E", width=0.65)
            leaves.remove(leaf).add(lighter.move_to(leaf))
        plant.shift(self.room_offset).set_z_index(2)
        chair = make_chair(CHAIR).shift(self.room_offset).set_z_index(4)
        robot = make_rover().set_z_index(6)
        robot.save_state()
        self.place_rover(robot, 0)
        header = self.make_header()
        strip = self.make_rate_strip()
        right_panel = panel(4.60, 4.74, [4.13, 0.12, 0])
        right_panel.set_z_index(20)
        fusion = self.make_fusion_diagram()
        route_line = ParametricFunction(
            lambda t: route(t) - [0, 0, 0.32] + self.room_offset,
            t_range=(0, 1, 0.04), color=CLAY, stroke_width=2.8,
        ).set_z_index(1)
        route_line.set_stroke(opacity=0.66)

        self.add(room, plant, chair, robot)
        self.add_fixed_in_frame_mobjects(header, strip, right_panel)

        # 0:00–0:06 · Sensor fusion supplies the robot's body pose.
        # Register screen-space coordinates separately so future beats are not
        # added to the scene before their entrance animations.
        self.camera.add_fixed_in_frame_mobjects(*fusion)
        self.play(FadeIn(fusion[0], shift=UP * 0.06), run_time=0.60)
        for card, duration in zip(fusion[1:4], (0.80, 0.80, 0.90)):
            self.play(FadeIn(card, shift=UP * 0.07), run_time=duration)
        self.play(
            *(GrowArrow(arrow) for arrow in fusion[4:7]),
            FadeIn(fusion[7], shift=UP * 0.08),
            run_time=0.80,
        )
        self.play(GrowArrow(fusion[8]), FadeIn(fusion[9]), run_time=0.70)
        self.wait(1.40)

        # 0:06–0:10 · Apply fixed body-to-camera calibration.
        calibration = self.make_calibration_diagram()
        eye, _, _ = camera_frame(START)
        body_mark = Dot(self.screen_point(START), radius=0.078, color=CLAY).set_z_index(11)
        body_mark.add(marker_ring(body_mark.get_center(), CLAY, 0.15))
        camera_mark = marker_ring(self.screen_point(eye), TEAL, 0.128).set_z_index(12)
        offset_line = Line(body_mark.get_center(), camera_mark.get_center(), color=INK, stroke_width=1.7)
        offset_line.set_z_index(10)
        self.add_fixed_in_frame_mobjects(calibration, body_mark)
        self.play(FadeOut(fusion), FadeIn(calibration), FadeIn(body_mark), run_time=0.60)
        self.add_fixed_in_frame_mobjects(camera_mark, offset_line)
        self.play(Create(offset_line), FadeIn(camera_mark, scale=0.8), run_time=0.80)
        self.wait(2.60)

        # 0:10–0:14 · A mask + depth yields 3D points on the chair.
        faces, points = chair_surfaces()
        selected = [points[i] for i in (27, 44, 66, 109)]
        viewport_a = self.make_viewport(START, faces, selected)
        lines_a = self.make_depth_lines(START, selected)
        points_in_map = self.make_map_points(points)
        self.add_fixed_in_frame_mobjects(viewport_a, lines_a)
        self.play(
            FadeOut(calibration), FadeIn(viewport_a), Create(lines_a),
            FadeOut(body_mark), FadeOut(offset_line),
            chair.animate.set_opacity(0.30),
            run_time=0.80,
        )
        for group, duration in zip(
            (points_in_map[:40], points_in_map[40:88], points_in_map[88:]),
            (0.70, 0.70, 0.80),
        ):
            self.add_fixed_in_frame_mobjects(group)
            self.play(FadeIn(group), run_time=duration)
        self.wait(1.0)

        # 0:14–0:20 · The camera moves. The recovered world points stay put.
        viewport_b = self.make_viewport(END, faces, selected, second_view=True)
        lines_b = self.make_depth_lines(END, selected)
        result = self.make_map_result()
        self.play(FadeOut(lines_a), Create(route_line), run_time=0.60)
        self.play(
            UpdateFromAlphaFunc(robot, self.place_rover),
            UpdateFromAlphaFunc(
                camera_mark,
                lambda mark, alpha: mark.move_to(self.screen_point(camera_frame(route(alpha))[0])),
            ),
            Transform(viewport_a[3], viewport_b[3]),
            Transform(viewport_a[4], viewport_b[4]),
            run_time=2.50, rate_func=smooth,
        )
        self.remove(viewport_a[0])
        self.add_fixed_in_frame_mobjects(viewport_b[0], result, lines_b)
        self.play(Create(lines_b), FadeIn(result, shift=UP * 0.08), run_time=0.70)
        self.wait(2.20)

    def place_rover(self, robot, alpha):
        body = route(alpha)
        _, heading, _ = camera_frame(body)
        yaw = np.arctan2(heading[1], heading[0])
        robot.restore().rotate(yaw, axis=OUT, about_point=ORIGIN)
        robot.shift(body + self.room_offset)

    def screen_point(self, world_point):
        projected = self.camera.project_point(np.array(world_point) + self.room_offset)
        return np.array([projected[0], projected[1], 0.0])

    def make_header(self):
        banner = panel(12.75, 0.78, [0, 3.38, 0], stroke=TEAL)
        banner.set_stroke(TEAL, width=1.8)
        title = label("Layer 1 · Geometric reconstruction", 31, bold=True).move_to(banner)
        return VGroup(banner, title).set_z_index(40)

    def make_rate_strip(self):
        items = [
            ("10 Hz", "Pose estimation", True),
            ("1 Hz", "2D segmentation", False),
            ("3 Hz", "3D mapping", False),
            ("5 Hz", "4D scene graph", False),
        ]
        cards = VGroup(*(
            make_comparison_card(2.98, rate, process, result=False)
            for rate, process, _ in items
        )).arrange(RIGHT, buff=0.22).move_to([0, -3.19, 0])
        for card, (_, _, highlight) in zip(cards, items):
            card[1].scale(1.18)
            card[2].scale(1.11)
            if highlight:
                card[0].set_fill(SAGE, opacity=1).set_stroke(TEAL, width=2)
        return cards.set_z_index(40)

    def make_fusion_diagram(self):
        heading = label("Sensor fusion", 26, bold=True).move_to([4.13, 1.98, 0])
        cards = []
        arrows = []
        for text, x in zip(("LiDAR", "Camera", "IMU"), (2.79, 4.13, 5.47)):
            backing = panel(1.17, 0.54, [x, 1.14, 0], fill=style.BACKGROUND_COLOR)
            cards.append(VGroup(backing, label(text, 18, bold=True).move_to(backing)))
            arrows.append(style.make_arrow([x, 0.86, 0], [4.13 + 0.40 * (x - 4.13), 0.20, 0]))
        fusion_box = panel(3.42, 0.65, [4.13, -0.09, 0], fill=SAGE, stroke=TEAL)
        fusion = VGroup(fusion_box, label("SuperOdometry", 24, bold=True).move_to(fusion_box))
        output_arrow = style.make_arrow([4.13, -0.40, 0], [4.13, -1.17, 0])
        output = label("Robot body pose", 24, color=TEAL, bold=True).move_to([4.13, -1.48, 0])
        return VGroup(heading, *cards, *arrows, fusion, output_arrow, output).set_z_index(21)

    def make_calibration_diagram(self):
        heading = label("Camera pose", 27, bold=True).move_to([4.13, 1.98, 0])
        row = VGroup(
            formula_term("WC", True), label("=", 27),
            formula_term("WB", True), label("·", 27),
            formula_term("BC", False),
        ).arrange(RIGHT, buff=0.18).move_to([4.13, 0.78, 0])
        steps = VGroup(
            VGroup(Dot(radius=0.06, color=CLAY), label("Robot body pose", 20)).arrange(RIGHT, buff=0.14),
            VGroup(Dot(radius=0.06, color=TEAL), label("Fixed camera mount", 20)).arrange(RIGHT, buff=0.14),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.29).move_to([4.13, -0.46, 0])
        note = label("Camera pose in the world", 19, color=MUTED).move_to([4.13, -1.66, 0])
        return VGroup(heading, row, steps, note).set_z_index(21)

    def make_viewport(self, body, faces, selected, *, second_view=False):
        eye, forward, right = camera_frame(body)
        center = np.array([4.13, 0.28, 0.0])

        def project(point):
            offset = point - eye
            depth = np.dot(offset, forward)
            # Center the schematic view on the chair. Both views use the same
            # focal length and the same 3D samples with different poses.
            aim = LOOK_AT + 0.28 * OUT - eye
            aim_u = np.dot(aim, right) / np.dot(aim, forward)
            aim_v = np.dot(aim, OUT) / np.dot(aim, forward)
            return center + INSET_SCALE * np.array([
                np.dot(offset, right) / depth - aim_u,
                np.dot(offset, OUT) / depth - aim_v,
                0.0,
            ])

        heading = label("Camera view B" if second_view else "Camera view A", 25, bold=True)
        heading.move_to([4.13, 1.98, 0])
        image = Rectangle(
            width=3.78, height=2.72, fill_color="#F3EFE7", fill_opacity=1,
            stroke_color=RULE, stroke_width=1.4,
        ).move_to([4.13, 0.25, 0])
        image.set_z_index(21)
        guides = VGroup(
            Line([2.38, -0.37, 0], [5.88, -0.37, 0], color=RULE, stroke_width=1.0),
            Line([4.13, -0.95, 0], [4.13, 1.45, 0], color=RULE, stroke_width=1.0),
        )
        masks = VGroup(*(
            Polygon(
                *(project(p) for p in face), fill_color=SAGE, fill_opacity=0.92,
                stroke_color=TEAL, stroke_width=2.0,
            ) for face in faces
        ))
        pixels = VGroup(*(
            Dot(project(point), radius=0.042, color=CLAY)
            for point in selected
        ))
        key = VGroup(
            Dot(radius=0.054, color=TEAL),
            label("Chair mask", 16),
            Dot(radius=0.054, color=CLAY),
            label("Depth samples", 16),
        ).arrange(RIGHT, buff=0.16).move_to([4.13, -1.65, 0])
        return VGroup(heading, image, guides, masks, pixels, key).set_z_index(21)

    def make_depth_lines(self, body, selected):
        eye, _, _ = camera_frame(body)
        return VGroup(*(
            DashedLine(
                self.screen_point(eye), self.screen_point(point),
                color=CLAY, stroke_width=1.55, dash_length=0.09,
                dashed_ratio=0.58,
            ).set_stroke(opacity=0.75)
            for point in selected
        )).set_z_index(8)

    def make_map_points(self, points):
        return VGroup(*(
            Dot(
                self.screen_point(point),
                radius=0.032 if i % 7 else 0.039,
                color=TEAL if i % 7 else CLAY,
            ) for i, point in enumerate(points)
        )).set_z_index(9)

    def make_map_result(self):
        card = panel(3.10, 0.46, [-2.12, -2.38, 0], fill=SAGE, stroke=TEAL)
        title = label("Shared 3D map", 21, color=TEAL, bold=True).move_to(card)
        return VGroup(card, title).set_z_index(18)


def marker_ring(center, color, radius):
    return Circle(radius=radius, stroke_color=color, stroke_opacity=0.64, stroke_width=1.8).move_to(center)
