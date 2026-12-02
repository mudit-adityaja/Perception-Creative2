"""Scene 4: instance association, geometric consistency, and label fusion."""

import numpy as np
from manim import *

import project_style as style
from scenes.rover import make_rover
from scenes.scene_1 import make_chair, make_plant, make_room


SCENE_DURATION = 115.0
POSE_BLUE = "#3979B8"
INSTANCE_TEAL = "#238A83"
GRAPH_PURPLE = "#7756A8"
MUTED = "#82796E"
PAPER = "#FFFDF8"
PALE = "#EFE8DD"
WARN = style.ARROW_COLOR


class BackdropCamera(ThreeDCamera):
    """Keep the outline-only room shell behind the shaded objects."""

    def get_mobjects_to_display(self, *args, **kwargs):
        ordered = super().get_mobjects_to_display(*args, **kwargs)
        return sorted(ordered, key=lambda mobject: mobject.z_index != -20)


def chair_icon(center, scale=1.0, color=style.BLOCK_OUTLINE_COLOR):
    """A small, repeatable chair silhouette for 2D sensor panels."""
    x, y, _ = center
    parts = VGroup(
        Rectangle(width=0.62, height=0.20).set_fill(color, opacity=1).set_stroke(color, width=1),
        Rectangle(width=0.62, height=0.58).set_fill(color, opacity=1).set_stroke(color, width=1),
        Line([-0.22, -0.36, 0], [-0.22, -0.72, 0], color="#604A3D", stroke_width=3),
        Line([0.22, -0.36, 0], [0.22, -0.72, 0], color="#604A3D", stroke_width=3),
    )
    parts[0].move_to([0, -0.26, 0])
    parts[1].move_to([0, 0.08, 0])
    return parts.scale(scale).move_to([x, y, 0])


def scene_credit():
    return Text(
        "Adapted from Zhao et al., RSS 2026",
        font=style.FONT_FAMILY,
        font_size=13,
        color=MUTED,
    ).to_corner(DL, buff=0.22)


def depth_ticks(origin_x=-5.0, y=0.48, step=1.35):
    ticks = VGroup()
    for meters in range(7):
        x = origin_x + meters * step
        ticks.add(Line([x, y - 0.08, 0], [x, y + 0.08, 0], color=MUTED, stroke_width=1.3))
        ticks.add(Text(str(meters), font=style.FONT_FAMILY, font_size=13, color=MUTED).move_to([x, y - 0.25, 0]))
    return ticks


class Scene4(ThreeDScene):
    """A 115-second silent visual plate for the instance-layer narration."""

    def __init__(self, **kwargs):
        super().__init__(camera_class=BackdropCamera, **kwargs)

    def construct(self):
        style.apply_scene_style(self)
        credit = scene_credit()
        self.add_fixed_in_frame_mobjects(credit)

        self.detector_setup()
        self.wait_until(10.0)
        self.motion_compensated_association()
        self.wait_until(45.0)
        self.geometric_consistency()
        self.wait_until(90.0)
        self.bayesian_fusion()
        self.wait_until(SCENE_DURATION)

    def wait_until(self, timestamp):
        remaining = timestamp - self.time
        if remaining > 0:
            self.wait(remaining)

    def detector_setup(self):
        title = Text(
            "From text prompt to persistent instance",
            font=style.FONT_FAMILY,
            font_size=31,
            weight=BOLD,
            color=style.TEXT_COLOR,
        ).move_to([0, 3.15, 0])

        prompt_card = RoundedRectangle(width=2.45, height=1.15, corner_radius=0.14)
        prompt_card.set_fill(PAPER, opacity=1).set_stroke("#B8AA97", width=1.5)
        prompt_card.move_to([-5.25, 0.15, 0])
        prompt_heading = Text("Text prompt", font=style.FONT_FAMILY, font_size=17, color=MUTED)
        prompt_heading.next_to(prompt_card, UP, buff=0.16)
        prompt_text = Text('"chair"', font=style.FONT_FAMILY, font_size=25, weight=BOLD, color=style.TEXT_COLOR)
        prompt_text.move_to(prompt_card)

        detector_center = np.array([-1.75, 0.15, 0])
        tracker_center = np.array([1.75, 0.15, 0])
        mask_center = np.array([5.05, 0.15, 0])

        detector_chair = chair_icon(detector_center, scale=0.58)
        detector_box = SurroundingRectangle(detector_chair, buff=0.13, color=WARN, stroke_width=3)
        detector_heading = Text("Grounding DINO", font=style.FONT_FAMILY, font_size=19, weight=BOLD, color=style.TEXT_COLOR)
        detector_heading.move_to([detector_center[0], 1.25, 0])
        detector_caption = Text("text-conditioned box", font=style.FONT_FAMILY, font_size=15, color=MUTED)
        detector_caption.move_to([detector_center[0], -1.12, 0])

        tracker_chair = chair_icon(tracker_center, scale=0.58)
        tracker_box = SurroundingRectangle(tracker_chair, buff=0.13, color=INSTANCE_TEAL, stroke_width=3)
        tracker_heading = Text("ByteTrack", font=style.FONT_FAMILY, font_size=19, weight=BOLD, color=style.TEXT_COLOR)
        tracker_heading.move_to([tracker_center[0], 1.25, 0])
        id_badge = RoundedRectangle(width=1.10, height=0.42, corner_radius=0.1)
        id_badge.set_fill(style.BLOCK_FILL_COLOR, opacity=1).set_stroke(style.BLOCK_OUTLINE_COLOR, width=1.3)
        id_text = Text("ID 17", font=style.FONT_FAMILY, font_size=16, weight=BOLD, color=style.TEXT_COLOR)
        id_text.move_to(id_badge)
        id_group = VGroup(id_badge, id_text).move_to([tracker_center[0] + 0.72, tracker_center[1] + 0.53, 0])
        tracker_caption = Text("same object, persistent ID", font=style.FONT_FAMILY, font_size=15, color=MUTED)
        tracker_caption.move_to([tracker_center[0], -1.12, 0])

        mask_chair = chair_icon(mask_center, scale=0.58, color=INSTANCE_TEAL)
        mask_shape = Polygon(
            [-0.28, -0.25, 0], [0.27, -0.27, 0], [0.31, 0.31, 0],
            [0.11, 0.39, 0], [-0.18, 0.34, 0], [-0.32, 0.05, 0],
            fill_color=POSE_BLUE,
            fill_opacity=0.38,
            stroke_color=POSE_BLUE,
            stroke_width=2,
        ).move_to(mask_center)
        mask_heading = Text("SAM 2", font=style.FONT_FAMILY, font_size=19, weight=BOLD, color=style.TEXT_COLOR)
        mask_heading.move_to([mask_center[0], 1.25, 0])
        mask_caption = Text("pixel-level mask", font=style.FONT_FAMILY, font_size=15, color=MUTED)
        mask_caption.move_to([mask_center[0], -1.12, 0])

        arrows = VGroup(
            Arrow(prompt_card.get_right(), detector_chair.get_left(), color=WARN, stroke_width=3.4, buff=0.18),
            Arrow(detector_chair.get_right(), tracker_chair.get_left(), color=WARN, stroke_width=3.4, buff=0.22),
            Arrow(tracker_chair.get_right(), mask_chair.get_left(), color=WARN, stroke_width=3.4, buff=0.22),
        )
        setup = VGroup(
            title, prompt_card, prompt_heading, prompt_text,
            detector_heading, detector_chair, detector_box, detector_caption,
            tracker_heading, tracker_chair, tracker_box, id_group, tracker_caption,
            mask_heading, mask_chair, mask_shape, mask_caption, arrows,
        )
        setup.set_opacity(0)
        self.add_fixed_in_frame_mobjects(setup)
        self.play(VGroup(title, prompt_card, prompt_heading, prompt_text).animate.set_opacity(1), run_time=1.2)
        self.play(VGroup(arrows[0], detector_heading, detector_chair, detector_box, detector_caption).animate.set_opacity(1), run_time=1.4)
        self.play(VGroup(arrows[1], tracker_heading, tracker_chair, tracker_box, id_group, tracker_caption).animate.set_opacity(1), run_time=1.4)
        self.play(VGroup(arrows[2], mask_heading, mask_chair, mask_shape, mask_caption).animate.set_opacity(1), run_time=1.4)
        self.wait_until(10.0)
        self.play(FadeOut(setup), run_time=0.7)

    def motion_compensated_association(self):
        self.set_camera_orientation(phi=67 * DEGREES, theta=-52 * DEGREES, zoom=0.59)
        self.camera.reset_rotation_matrix()
        screen_offset = np.array([-2.50, -0.13, 0.0])
        room_offset = self.camera.get_rotation_matrix().T @ (screen_offset / 0.59)

        room = make_room().shift(room_offset).set_z_index(-20)
        for surface in room:
            surface.set_fill(opacity=0)
        chair_position = np.array([2.1, -0.05, 0.0]) + room_offset
        plant_position = np.array([0.7, -0.08, 0.0]) + room_offset
        chair = make_chair(chair_position).set_z_index(5)
        plant = make_plant(plant_position).set_z_index(4)
        rover_center = np.array([-3.30, -2.65, 0.38]) + room_offset
        rover = make_rover().shift(rover_center).set_z_index(7)
        stored_center = np.array([2.1, -0.05, 1.16]) + room_offset
        map_dot = Sphere(radius=0.095, resolution=(8, 12))
        map_dot.set_fill(WARN, opacity=1).set_stroke(width=0).move_to(stored_center).set_z_index(9)

        title = Text(
            "3D-to-2D motion-compensated association",
            font=style.FONT_FAMILY,
            font_size=29,
            weight=BOLD,
            color=style.TEXT_COLOR,
        ).move_to([0, 3.25, 0])
        inset = RoundedRectangle(width=4.25, height=2.85, corner_radius=0.14)
        inset.set_fill(PAPER, opacity=0.98).set_stroke("#B8AA97", width=1.5).move_to([4.45, 0.5, 0])
        inset_title = Text("Current camera view", font=style.FONT_FAMILY, font_size=18, weight=BOLD, color=style.TEXT_COLOR)
        inset_title.move_to([4.45, 1.62, 0])
        chair_screen = chair_icon([3.55, 0.3, 0], scale=0.47)
        detection_box = SurroundingRectangle(chair_screen, buff=0.11, color=INSTANCE_TEAL, stroke_width=2.5)
        projection_mark = Circle(radius=0.085, color=INSTANCE_TEAL, stroke_width=3).move_to(chair_screen.get_center())
        projection_label = Text("3D projected center", font=style.FONT_FAMILY, font_size=14, color=INSTANCE_TEAL)
        projection_label.move_to([3.75, -0.77, 0])
        drift_box = SurroundingRectangle(chair_screen, buff=0.11, color=WARN, stroke_width=2.6)
        drift_box.set_stroke(opacity=0.95)
        drift_box.shift(RIGHT * 0.86)
        drift_box.set_opacity(0)
        drift_label = Text("image-only prediction drifts", font=style.FONT_FAMILY, font_size=14, color=WARN)
        drift_label.move_to([4.70, -0.77, 0]).set_opacity(0)
        tracked_id = Text("matched detection → chair ID 17", font=style.FONT_FAMILY, font_size=15, weight=BOLD, color=style.BLOCK_OUTLINE_COLOR)
        tracked_id.move_to([4.45, -1.22, 0]).set_opacity(0)

        eq5 = MathTex(
            r"\hat{\mathbf{c}}_i(t)=\pi(\mathbf{K}P_t^{-1}\mathbf{X}_i)",
            font_size=28,
            color=style.TEXT_COLOR,
        ).move_to([-2.45, -2.50, 0])
        eq5_tag = Text("Eq. 5 · project stored 3D center", font=style.FONT_FAMILY, font_size=15, color=POSE_BLUE)
        eq5_tag.next_to(eq5, UP, buff=0.12)
        eq4 = MathTex(
            r"\mathbf{S}_i(t)=[\mathbf{c}_i^\top,\mathbf{s}_i^\top,\dot{\mathbf{c}}_i^\top]^\top",
            font_size=27,
            color=style.TEXT_COLOR,
        ).move_to([3.8, -2.50, 0])
        eq4_tag = Text("Eq. 4 · ByteTrack box state", font=style.FONT_FAMILY, font_size=15, color=POSE_BLUE)
        eq4_tag.next_to(eq4, UP, buff=0.12)
        formula_band = VGroup(eq5_tag, eq5, eq4_tag, eq4)
        if formula_band.width > config.frame_width - 0.6:
            formula_band.scale_to_fit_width(config.frame_width - 0.6).move_to([0, -2.55, 0])

        overlay = VGroup(
            title, inset, inset_title, chair_screen, detection_box, projection_mark,
            projection_label, formula_band,
        )
        overlay.set_opacity(0)
        self.add(room, chair, plant, rover, map_dot)
        self.add_fixed_in_frame_mobjects(overlay, drift_box, drift_label, tracked_id)
        self.play(
            FadeIn(room), FadeIn(chair), FadeIn(plant), FadeIn(rover), FadeIn(map_dot),
            overlay.animate.set_opacity(1),
            run_time=2.0,
        )
        self.wait_until(16.0)
        self.play(
            Rotate(rover, angle=32 * DEGREES, axis=OUT, about_point=rover_center),
            chair_screen.animate.shift(LEFT * 0.7),
            detection_box.animate.shift(LEFT * 0.7),
            projection_mark.animate.shift(LEFT * 0.7),
            drift_box.animate.shift(RIGHT * 0.72).set_opacity(1),
            drift_label.animate.set_opacity(1),
            run_time=4.0,
            rate_func=smooth,
        )
        self.play(Indicate(map_dot, color=WARN, scale_factor=1.18), Indicate(eq5, color=POSE_BLUE), run_time=1.0)
        self.play(Indicate(detection_box, color=POSE_BLUE, scale_factor=1.04), FadeIn(tracked_id), run_time=1.0)
        self.wait_until(45.0)
        self.play(
            FadeOut(room), FadeOut(chair), FadeOut(plant), FadeOut(rover), FadeOut(map_dot),
            FadeOut(overlay), FadeOut(drift_box), FadeOut(drift_label), FadeOut(tracked_id),
            run_time=0.8,
        )

    def depth_case(self, case):
        """Return a 2D sensor-ray example for the three depth residual cases."""
        origin_x, y, step = -5.0, 0.48, 1.35
        ray = Line([origin_x, y, 0], [origin_x + 6 * step, y, 0], color=style.TEXT_COLOR, stroke_width=2.2)
        camera = VGroup(
            Triangle().scale(0.18).rotate(-PI / 2).set_fill(POSE_BLUE, opacity=1).set_stroke(POSE_BLUE, width=1),
            Text("camera", font=style.FONT_FAMILY, font_size=14, color=POSE_BLUE),
        ).arrange(DOWN, buff=0.08).move_to([origin_x, 1.0, 0])
        ticks = depth_ticks(origin_x, y, step)
        range_label = Text("distance along the sensor ray (m)", font=style.FONT_FAMILY, font_size=14, color=MUTED)
        range_label.move_to([-0.95, -0.10, 0])

        objects = VGroup(ray, camera, ticks, range_label)
        point_4 = origin_x + 4 * step

        if case == "visible":
            title = Text("1 · Visible chair", font=style.FONT_FAMILY, font_size=23, weight=BOLD, color=INSTANCE_TEAL)
            title.move_to([0, 2.1, 0])
            expected = Circle(radius=0.16, color=POSE_BLUE, stroke_width=3).move_to([point_4, y, 0])
            measured = Dot([point_4, y, 0], radius=0.09, color=INSTANCE_TEAL)
            label = Text("stored point and measured surface both at 4 m", font=style.FONT_FAMILY, font_size=16, color=style.TEXT_COLOR)
            label.move_to([0.3, 1.35, 0])
            equation = MathTex(r"\Delta d=d_{proj}-D(\mathbf{u})=4-4=0\,\mathrm{m}", font_size=31, color=style.TEXT_COLOR)
            status = Text(r"|Δd| ≤ τ  →  visible; keep the map point", font=style.FONT_FAMILY, font_size=19, color=INSTANCE_TEAL)
            equation.move_to([-3.25, -1.15, 0])
            status.move_to([2.35, -1.15, 0])
            objects.add(title, expected, measured, label, equation, status)
        elif case == "occluded":
            title = Text("2 · Occluded chair", font=style.FONT_FAMILY, font_size=23, weight=BOLD, color=WARN)
            title.move_to([0, 2.1, 0])
            expected = Circle(radius=0.17, color=POSE_BLUE, stroke_width=3).move_to([point_4, y, 0])
            person_x = origin_x + 2 * step
            person = VGroup(
                Circle(radius=0.15, color=WARN, fill_opacity=1),
                RoundedRectangle(width=0.42, height=0.55, corner_radius=0.1).set_fill(WARN, opacity=1).set_stroke(WARN, width=1),
            ).arrange(DOWN, buff=0.03).move_to([person_x, y, 0])
            closer_ray = Line([origin_x, y, 0], [person_x, y, 0], color=WARN, stroke_width=5)
            label = Text("person blocks the ray at 2 m", font=style.FONT_FAMILY, font_size=16, color=style.TEXT_COLOR)
            label.move_to([0.3, 1.35, 0])
            point_label = Text("stored chair · 4 m", font=style.FONT_FAMILY, font_size=14, color=POSE_BLUE)
            point_label.next_to(expected, UP, buff=0.14)
            person_label = Text("measured surface · 2 m", font=style.FONT_FAMILY, font_size=14, color=WARN)
            person_label.next_to(person, DOWN, buff=0.12)
            equation = MathTex(r"\Delta d=4-2=+2\,\mathrm{m}", font_size=31, color=style.TEXT_COLOR)
            status = Text("+2 m > τ  →  occluded; retain the chair behind it", font=style.FONT_FAMILY, font_size=19, color=WARN)
            equation.move_to([-3.25, -1.15, 0])
            status.move_to([2.35, -1.15, 0])
            objects.add(title, expected, person, closer_ray, label, point_label, person_label, equation, status)
        else:
            title = Text("3 · Removed plant", font=style.FONT_FAMILY, font_size=23, weight=BOLD, color=WARN)
            title.move_to([0, 2.1, 0])
            expected = Circle(radius=0.17, color=POSE_BLUE, stroke_width=3).move_to([point_4, y, 0])
            wall_x = origin_x + 6 * step
            wall = VGroup(
                Rectangle(width=0.28, height=1.25).set_fill("#C8BDAE", opacity=1).set_stroke(MUTED, width=1.4),
                Text("wall", font=style.FONT_FAMILY, font_size=14, color=style.TEXT_COLOR),
            ).arrange(DOWN, buff=0.10).move_to([wall_x, y + 0.25, 0])
            old_plant = VGroup(
                *[Circle(radius=0.14, color="#638B62", fill_opacity=0.28, stroke_opacity=0.55).move_to([point_4 + dx, y + 0.15 + dz, 0])
                  for dx, dz in [(-0.15, 0.05), (0, 0.18), (0.15, 0.05), (0, -0.08)]]
            )
            free_ray = Line([origin_x, y, 0], [wall_x, y, 0], color=INSTANCE_TEAL, stroke_width=3, stroke_opacity=0.7)
            label = Text("sensor sees the wall at 6 m behind the stored point", font=style.FONT_FAMILY, font_size=16, color=style.TEXT_COLOR)
            label.move_to([-0.2, 1.35, 0])
            point_label = Text("old plant location · 4 m", font=style.FONT_FAMILY, font_size=14, color=POSE_BLUE)
            point_label.next_to(expected, UP, buff=0.14)
            wall_label = Text("measured surface · 6 m", font=style.FONT_FAMILY, font_size=14, color=MUTED)
            wall_label.next_to(wall, DOWN, buff=0.10)
            equation = MathTex(r"\Delta d=4-6=-2\,\mathrm{m}", font_size=31, color=style.TEXT_COLOR)
            status = Text("−2 m < −τ  →  free space; penalize occupancy", font=style.FONT_FAMILY, font_size=19, color=WARN)
            equation.move_to([-3.25, -1.15, 0])
            status.move_to([2.35, -1.15, 0])
            objects.add(title, expected, wall, old_plant, free_ray, label, point_label, wall_label, equation, status)

        return objects

    def geometric_consistency(self):
        heading = Text("Geometric consistency from depth", font=style.FONT_FAMILY, font_size=31, weight=BOLD, color=style.TEXT_COLOR)
        heading.move_to([0, 3.20, 0])
        assumption = Text("Stored point at 4 m  ·  depth tolerance τ = 1 m (< 2 m)", font=style.FONT_FAMILY, font_size=18, color=MUTED)
        assumption.move_to([0, 2.65, 0])
        case_visible = self.depth_case("visible")
        case_occluded = self.depth_case("occluded")
        case_removed = self.depth_case("removed")
        self.add_fixed_in_frame_mobjects(case_visible, heading, assumption)
        self.play(FadeIn(heading), FadeIn(assumption), FadeIn(case_visible), run_time=1.0)
        self.wait_until(54.0)
        case_occluded.set_opacity(0)
        self.add_fixed_in_frame_mobjects(case_occluded)
        self.play(FadeOut(case_visible), case_occluded.animate.set_opacity(1), run_time=0.8)
        self.wait_until(66.0)
        case_removed.set_opacity(0)
        self.add_fixed_in_frame_mobjects(case_removed)
        self.play(FadeOut(case_occluded), case_removed.animate.set_opacity(1), run_time=0.8)

        log_odds = MathTex(
            r"L(o_k\mid Q_{1:t})=L(o_k\mid Q_{1:t-1})+\operatorname{logit}(P(o_k\mid Q_t))",
            font_size=26,
            color=style.TEXT_COLOR,
        ).scale_to_fit_width(config.frame_width - 0.85).move_to([0, -3.18, 0])
        equation_tag = Text("Eq. 8 · occupancy log-odds update", font=style.FONT_FAMILY, font_size=15, color=POSE_BLUE)
        equation_tag.next_to(log_odds, UP, buff=0.06)

        gauge_label = Text("occupancy evidence", font=style.FONT_FAMILY, font_size=15, color=MUTED)
        gauge_label.move_to([3.65, -1.60, 0])
        gauge_cells = VGroup()
        for i in range(5):
            cell = RoundedRectangle(width=0.42, height=0.27, corner_radius=0.05)
            cell.set_fill(INSTANCE_TEAL if i < 4 else PALE, opacity=1).set_stroke("#B8AA97", width=1)
            cell.move_to([2.95 + i * 0.48, -2.02, 0])
            gauge_cells.add(cell)
        count_label = Text("free-space updates: 1 / 5", font=style.FONT_FAMILY, font_size=15, color=INSTANCE_TEAL)
        count_label.move_to([3.65, -2.40, 0])
        earlier = Text("earlier map t₀", font=style.FONT_FAMILY, font_size=14, color=MUTED)
        earlier.move_to([-3.3, -2.04, 0])
        timeline = Line([-4.7, -2.38, 0], [-1.8, -2.38, 0], color=MUTED, stroke_width=2)
        timeline_dot = Dot([-2.0, -2.38, 0], radius=0.075, color=WARN)
        timeline_label = Text("plant point", font=style.FONT_FAMILY, font_size=14, color=WARN)
        timeline_label.next_to(timeline_dot, DOWN, buff=0.1)
        map_points = VGroup(*[
            Dot([-2.0 + dx, -1.7 + dy, 0], radius=0.045, color=WARN)
            for dx, dy in [(-0.16, -0.05), (-0.08, 0.02), (0, -0.01), (0.10, 0.07), (0.15, -0.08)]
        ])
        map_label = Text("unsupported points in active map", font=style.FONT_FAMILY, font_size=13, color=MUTED)
        map_label.next_to(map_points, UP, buff=0.05)
        update_overlay = VGroup(log_odds, equation_tag, gauge_label, gauge_cells, count_label, earlier, timeline, timeline_dot, timeline_label, map_points, map_label)
        update_overlay.set_opacity(0)
        self.add_fixed_in_frame_mobjects(update_overlay)
        self.play(update_overlay.animate.set_opacity(1), run_time=1.6)
        self.wait_until(75.0)
        self.play(
            FadeOut(map_points),
            FadeOut(timeline_dot),
            FadeOut(timeline_label),
            gauge_cells[1].animate.set_fill(PALE),
            gauge_cells[2].animate.set_fill(PALE),
            gauge_cells[3].animate.set_fill(PALE),
            count_label.animate.become(Text("free-space updates: 5 / 5", font=style.FONT_FAMILY, font_size=15, color=WARN).move_to(count_label)),
            run_time=3.0,
        )
        self.wait_until(90.0)
        self.play(FadeOut(heading), FadeOut(assumption), FadeOut(case_removed), FadeOut(update_overlay), run_time=0.8)

    def bayesian_fusion(self):
        title = Text("Bayesian label fusion", font=style.FONT_FAMILY, font_size=31, weight=BOLD, color=style.TEXT_COLOR)
        title.move_to([0, 3.18, 0])
        example = Text("Illustrative example", font=style.FONT_FAMILY, font_size=17, color=MUTED)
        example.move_to([0, 2.72, 0])
        formula = MathTex(
            r"P(L_j=c\mid z_{1:t})=\eta\cdot",
            r"P(z_t\mid L_j=c)",
            r"\cdot",
            r"P(L_j=c\mid z_{1:t-1})",
            font_size=27,
            color=style.TEXT_COLOR,
        )
        formula.scale_to_fit_width(config.frame_width - 0.75).move_to([0, 2.05, 0])
        likelihood_tag = Text("detector likelihood", font=style.FONT_FAMILY, font_size=14, color=POSE_BLUE)
        likelihood_tag.move_to(formula[1].get_center() + DOWN * 0.36)
        prior_tag = Text("previous belief", font=style.FONT_FAMILY, font_size=14, color=MUTED)
        prior_tag.move_to(formula[3].get_center() + DOWN * 0.36)
        norm_tag = Text("η normalizes", font=style.FONT_FAMILY, font_size=14, color=INSTANCE_TEAL)
        norm_tag.move_to(formula[0].get_center() + DOWN * 0.36)

        detector_chip = RoundedRectangle(width=2.8, height=0.48, corner_radius=0.12)
        detector_chip.set_fill(PALE, opacity=1).set_stroke("#B8AA97", width=1.3)
        detector_text = Text('Detector label: “stool”', font=style.FONT_FAMILY, font_size=17, color=WARN)
        detector_text.move_to(detector_chip)
        chip_group = VGroup(detector_chip, detector_text).move_to([0, 1.22, 0])

        header_class = Text("Candidate class", font=style.FONT_FAMILY, font_size=16, weight=BOLD, color=style.TEXT_COLOR).move_to([-5.0, 0.65, 0])
        header_prior = Text("Prior", font=style.FONT_FAMILY, font_size=16, weight=BOLD, color=MUTED).move_to([-2.6, 0.65, 0])
        header_like = Text("P(“stool” | class)", font=style.FONT_FAMILY, font_size=16, weight=BOLD, color=POSE_BLUE).move_to([0.0, 0.65, 0])
        header_post = Text("Fused probability", font=style.FONT_FAMILY, font_size=16, weight=BOLD, color=INSTANCE_TEAL).move_to([3.0, 0.65, 0])

        candidates = [
            ("Chair", 0.76, 0.25, 0.597, INSTANCE_TEAL),
            ("Stool", 0.16, 0.70, 0.352, WARN),
            ("Armchair", 0.08, 0.20, 0.050, MUTED),
        ]
        prior_bars = VGroup()
        posterior_bars = VGroup()
        labels = VGroup()
        likelihood_values = VGroup()
        prior_numbers = VGroup()
        posterior_numbers = VGroup()
        row_ys = [0.02, -0.78, -1.58]
        for (name, prior, likelihood, posterior, color), row_y in zip(candidates, row_ys):
            class_label = Text(name, font=style.FONT_FAMILY, font_size=19, weight=BOLD if name == "Chair" else "NORMAL", color=style.TEXT_COLOR)
            class_label.move_to([-5.0, row_y, 0])
            labels.add(class_label)

            prior_track = RoundedRectangle(width=1.65, height=0.25, corner_radius=0.06)
            prior_track.set_fill(PALE, opacity=1).set_stroke(opacity=0).move_to([-2.7, row_y, 0])
            prior_bar = RoundedRectangle(width=1.65 * prior / 0.8, height=0.25, corner_radius=0.06)
            prior_bar.set_fill(MUTED, opacity=0.9).set_stroke(opacity=0)
            prior_bar.move_to([prior_track.get_left()[0] + prior_bar.width / 2, row_y, 0])
            prior_bars.add(VGroup(prior_track, prior_bar))
            prior_num = Text(f"{prior:.2f}", font=style.FONT_FAMILY, font_size=16, color=MUTED).move_to([-1.55, row_y, 0])
            prior_numbers.add(prior_num)

            like = Text(f"{likelihood:.2f}", font=style.FONT_FAMILY, font_size=18, color=POSE_BLUE)
            like.move_to([0.0, row_y, 0])
            likelihood_values.add(like)

            post_track = RoundedRectangle(width=2.30, height=0.31, corner_radius=0.07)
            post_track.set_fill(PALE, opacity=1).set_stroke(opacity=0).move_to([2.8, row_y, 0])
            post_bar = RoundedRectangle(width=2.30 * posterior, height=0.31, corner_radius=0.07)
            post_bar.set_fill(color, opacity=1).set_stroke(opacity=0)
            post_bar.move_to([post_track.get_left()[0] + post_bar.width / 2, row_y, 0])
            posterior_bars.add(VGroup(post_track, post_bar))
            post_num = Text(f"{posterior:.3f}", font=style.FONT_FAMILY, font_size=17, weight=BOLD if name == "Chair" else "NORMAL", color=color)
            post_num.move_to([4.55, row_y, 0])
            posterior_numbers.add(post_num)

        posterior_bars.set_opacity(0)
        posterior_numbers.set_opacity(0)
        takeaway = Text(
            "One “stool” reading raises stool belief, while chair remains most likely.",
            font=style.FONT_FAMILY,
            font_size=19,
            color=INSTANCE_TEAL,
        ).move_to([0, -2.55, 0])
        panel = VGroup(
            title, example, formula, norm_tag, likelihood_tag, prior_tag, chip_group,
            header_class, header_prior, header_like, header_post,
            labels, prior_bars, prior_numbers, likelihood_values,
            posterior_bars, posterior_numbers, takeaway,
        )
        panel.set_opacity(0)
        self.add_fixed_in_frame_mobjects(panel)
        self.play(VGroup(title, example, formula).animate.set_opacity(1), run_time=1.4)
        self.play(VGroup(norm_tag, likelihood_tag, prior_tag, chip_group).animate.set_opacity(1), run_time=0.9)
        self.play(VGroup(header_class, header_prior, header_like, header_post, labels).animate.set_opacity(1), run_time=0.8)
        self.play(VGroup(prior_bars, prior_numbers, likelihood_values).animate.set_opacity(1), run_time=1.2)
        self.wait_until(101.0)
        self.play(posterior_bars.animate.set_opacity(1), posterior_numbers.animate.set_opacity(1), FadeIn(takeaway), run_time=1.2)
        self.play(Indicate(posterior_bars[1], color=WARN, scale_factor=1.04), Indicate(posterior_bars[0], color=INSTANCE_TEAL, scale_factor=1.04), run_time=1.0)
        self.wait_until(SCENE_DURATION)
