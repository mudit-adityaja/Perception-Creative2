"""Scene 6: SuperMap results, reasoning demos, and limitations."""

from pathlib import Path

from manim import *

import project_style as style


PROJECT_ROOT = Path(__file__).resolve().parents[1]
NARRATION_PATH = PROJECT_ROOT / "assets" / "scene_6_narration.wav"
NARRATION_DURATION = 57.35
SCENE_DURATION = NARRATION_DURATION + 3.0

POSE_BLUE = "#3979B8"
INSTANCE_TEAL = "#238A83"
GRAPH_PURPLE = "#7756A8"
MUTED = "#82796E"
PALE = "#EFE8DD"
WARN = "#C85C3A"


def make_panel(title, width=6.1, height=3.7):
    """A paper-like panel consistent with the Editorial Math visual style."""
    frame = RoundedRectangle(width=width, height=height, corner_radius=0.14)
    frame.set_fill("#FFFDF8", opacity=0.94).set_stroke("#C8BDAE", width=1.7)
    heading = Text(title, font=style.FONT_FAMILY, font_size=22, weight=BOLD, color=style.TEXT_COLOR)
    heading.move_to(frame.get_top() + DOWN * 0.36)
    return VGroup(frame, heading)


def make_bag(center, scale=1.0, color=style.ARROW_COLOR):
    bag = RoundedRectangle(width=0.32, height=0.29, corner_radius=0.05)
    bag.set_fill(color, opacity=1).set_stroke(style.TEXT_COLOR, width=1.1)
    handle = Arc(radius=0.09, start_angle=0, angle=PI, color=style.TEXT_COLOR, stroke_width=1.5)
    handle.next_to(bag, UP, buff=-0.01)
    icon = VGroup(bag, handle).scale(scale).move_to(center)
    return icon


def make_whiteboard(center, label, *, target=False, width=0.52, height=0.72):
    fill = style.BLOCK_FILL_COLOR if target else "#FFFDF8"
    stroke = style.BLOCK_OUTLINE_COLOR if target else "#B8AA97"
    board = Rectangle(width=width, height=height)
    board.set_fill(fill, opacity=1).set_stroke(stroke, width=2.3 if target else 1.4)
    stand = Line(board.get_bottom(), board.get_bottom() + DOWN * 0.14, color=MUTED, stroke_width=2)
    tag = Text(label, font=style.FONT_FAMILY, font_size=12, color=style.TEXT_COLOR)
    tag.next_to(board, DOWN, buff=0.17)
    return VGroup(board, stand, tag).move_to(center)


class Scene6(Scene):
    def construct(self):
        style.apply_scene_style(self)
        self.add_sound(str(NARRATION_PATH), time_offset=0)

        credit = Text(
            "Adapted from Zhao et al., RSS 2026",
            font=style.FONT_FAMILY,
            font_size=13,
            color=MUTED,
        ).to_corner(DL, buff=0.22)
        self.add(credit)

        # Panel 1: Table V ablation F1 results.
        ablation_title = Text(
            "Mapping ablation · object-map F1",
            font=style.FONT_FAMILY,
            font_size=30,
            weight=BOLD,
            color=style.TEXT_COLOR,
        ).move_to([0, 3.15, 0])
        object_badge = RoundedRectangle(width=2.65, height=0.46, corner_radius=0.12)
        object_badge.set_fill(PALE, opacity=1).set_stroke("#B8AA97", width=1.2)
        object_count = Text("41 annotated objects", font=style.FONT_FAMILY, font_size=17, color=style.TEXT_COLOR)
        object_count.move_to(object_badge)
        object_badge_group = VGroup(object_badge, object_count).move_to([4.75, 2.45, 0])

        rows = []
        row_specs = [
            ("Full system", 0.631, INSTANCE_TEAL),
            ("Without 2D tracker", 0.578, MUTED),
            ("Without geometric update", 0.576, MUTED),
            ("Without Bayesian label fusion", 0.520, WARN),
        ]
        bar_left = -1.25
        max_bar_width = 4.65
        row_y = [1.63, 0.62, -0.39, -1.40]
        for (label, value, color), y in zip(row_specs, row_y):
            name = Text(label, font=style.FONT_FAMILY, font_size=19, color=style.TEXT_COLOR)
            name.move_to([-4.15, y, 0])
            background_bar = RoundedRectangle(width=max_bar_width, height=0.37, corner_radius=0.1)
            background_bar.set_fill(PALE, opacity=1).set_stroke(opacity=0)
            background_bar.move_to([bar_left + max_bar_width / 2, y, 0])
            bar = RoundedRectangle(width=max_bar_width * value / 0.65, height=0.37, corner_radius=0.1)
            bar.set_fill(color, opacity=1).set_stroke(opacity=0)
            bar.move_to([bar_left + bar.width / 2, y, 0])
            score = Text(f"{value:.3f}", font=style.FONT_FAMILY, font_size=21, weight=BOLD, color=color)
            score.move_to([4.0, y, 0])
            rows.append(VGroup(name, background_bar, bar, score))

        drop_note = Text(
            "Largest drop",
            font=style.FONT_FAMILY,
            font_size=18,
            weight=BOLD,
            color=WARN,
        )
        drop_note.next_to(rows[3][3], RIGHT, buff=0.22)
        panel_1 = VGroup(ablation_title, object_badge_group, *rows, drop_note)
        for row in rows[1:]:
            row.set_opacity(0)
        drop_note.set_opacity(0)

        # Panel 2: a schematic contrast between video and temporal graph input.
        title_2 = Text(
            "Reasoning with scene history",
            font=style.FONT_FAMILY,
            font_size=30,
            weight=BOLD,
            color=style.TEXT_COLOR,
        ).move_to([0, 3.15, 0])
        video_panel = make_panel("RGB video", width=5.45, height=3.55).move_to([-3.25, 0.35, 0])
        graph_panel = make_panel("4D scene graph", width=5.45, height=3.55).move_to([3.25, 0.35, 0])
        video_frames = VGroup()
        bag_positions = [np.array([-4.8, 0.55, 0]), np.array([-3.25, 0.2, 0]), np.array([-1.7, -0.15, 0])]
        for i, pos in enumerate(bag_positions):
            frame = RoundedRectangle(width=1.25, height=1.1, corner_radius=0.08)
            frame.set_fill(PALE, opacity=1).set_stroke("#B8AA97", width=1.2)
            bag = make_bag(pos + UP * 0.16, scale=0.9)
            timestamp = Text(f"t{i}", font=style.FONT_FAMILY, font_size=13, color=MUTED)
            timestamp.next_to(frame, DOWN, buff=0.07)
            video_frames.add(VGroup(frame.move_to(pos), bag, timestamp))
        video_path = DashedLine(bag_positions[0], bag_positions[1], color=WARN, stroke_width=2.3)
        video_path_2 = DashedLine(bag_positions[1], bag_positions[2], color=WARN, stroke_width=2.3)
        search_noise = VGroup(
            *[
                Dot(point, radius=0.045, color=MUTED)
                for point in [
                    [-4.9, -0.75, 0], [-4.4, -0.85, 0], [-3.6, -0.72, 0],
                    [-2.7, -0.88, 0], [-2.05, -0.75, 0], [-3.1, -0.55, 0],
                ]
            ]
        )
        video_caption = Text("frame-by-frame clues", font=style.FONT_FAMILY, font_size=15, color=MUTED)
        video_caption.move_to([-3.25, -1.15, 0])

        timeline = Line([1.2, 0.35, 0], [5.15, 0.35, 0], color=GRAPH_PURPLE, stroke_width=2.4)
        graph_nodes = VGroup(
            *[
                Dot(point, radius=0.11, color=GRAPH_PURPLE)
                for point in [[1.45, 0.35, 0], [3.1, 0.35, 0], [4.85, 0.35, 0]]
            ]
        )
        graph_tags = VGroup(
            Text("bag · t₀", font=style.FONT_FAMILY, font_size=14, color=style.TEXT_COLOR).move_to([1.45, 0.75, 0]),
            Text("bag · t₁", font=style.FONT_FAMILY, font_size=14, color=style.TEXT_COLOR).move_to([3.1, 0.75, 0]),
            Text("bag · t₂", font=style.FONT_FAMILY, font_size=14, color=style.TEXT_COLOR).move_to([4.85, 0.75, 0]),
        )
        search_wide = Ellipse(width=3.4, height=1.25).set_stroke(WARN, width=2.2, opacity=0.65)
        search_wide.move_to([3.15, -0.55, 0])
        search_narrow = Ellipse(width=1.05, height=0.7).set_stroke(INSTANCE_TEAL, width=3)
        search_narrow.move_to([4.8, -0.55, 0])
        target_item = Star(n=4, outer_radius=0.13, inner_radius=0.06, color=WARN, fill_opacity=1)
        target_item.move_to([4.8, -0.55, 0])
        graph_caption = Text("history narrows the search", font=style.FONT_FAMILY, font_size=15, color=INSTANCE_TEAL)
        graph_caption.move_to([3.25, -1.22, 0])
        panel_2 = VGroup(
            title_2, video_panel, graph_panel,
            video_frames, video_path, video_path_2, search_noise, video_caption,
            timeline, graph_nodes, graph_tags, search_wide, search_narrow, target_item, graph_caption,
        )

        # Panel 3: four identical boards; the relation to the painting resolves the target.
        title_3 = Text(
            "Real-robot navigation · spatial disambiguation",
            font=style.FONT_FAMILY,
            font_size=29,
            weight=BOLD,
            color=style.TEXT_COLOR,
        ).move_to([0, 3.15, 0])
        map_panel = make_panel("4D map", width=6.15, height=3.65).move_to([-3.65, 0.3, 0])
        camera_panel = make_panel("Camera view", width=5.25, height=3.65).move_to([3.25, 0.3, 0])
        map_floor = Rectangle(width=5.5, height=2.35)
        map_floor.set_fill(PALE, opacity=0.9).set_stroke("#C8BDAE", width=1.2)
        map_floor.move_to([-3.65, -0.05, 0])
        candidate_positions = [[-5.6, 0.45, 0], [-4.25, -0.65, 0], [-2.7, 0.65, 0], [-1.85, -0.48, 0]]
        boards = VGroup(
            *[
                make_whiteboard(pos, f"{i + 1}", target=(i == 2), width=0.45, height=0.62)
                for i, pos in enumerate(candidate_positions)
            ]
        )
        painting = Rectangle(width=0.42, height=0.42)
        painting.set_fill(WARN, opacity=0.88).set_stroke("#A74931", width=1.2)
        painting.move_to([-2.4, 0.12, 0])
        painting_label = Text("painting", font=style.FONT_FAMILY, font_size=12, color=style.TEXT_COLOR)
        painting_label.next_to(painting, DOWN, buff=0.04)
        relation_arrow = Arrow(
            painting.get_left(),
            boards[2].get_right(),
            color=INSTANCE_TEAL,
            stroke_width=2.8,
            buff=0.1,
            max_tip_length_to_length_ratio=0.2,
        )
        relation_label = Text("next to", font=style.FONT_FAMILY, font_size=14, color=INSTANCE_TEAL)
        relation_label.move_to([-2.62, 0.95, 0])
        map_caption = Text("target: whiteboard next to painting", font=style.FONT_FAMILY, font_size=15, color=INSTANCE_TEAL)
        map_caption.move_to([-3.65, -1.35, 0])

        camera_view = RoundedRectangle(width=4.45, height=2.3, corner_radius=0.08)
        camera_view.set_fill("#DFE6E3", opacity=1).set_stroke(style.BLOCK_OUTLINE_COLOR, width=1.5)
        camera_view.move_to([3.25, -0.05, 0])
        camera_wall = Line([1.1, 0.67, 0], [5.4, 0.67, 0], color="#B8AA97", stroke_width=2)
        camera_boards = VGroup(
            *[
                Rectangle(width=0.55, height=0.86).set_fill("#FFFDF8", opacity=1).set_stroke("#B8AA97", width=1.4)
                for _ in range(4)
            ]
        )
        camera_boards.arrange(RIGHT, buff=0.35).move_to([3.25, 0.0, 0])
        camera_target_glow = SurroundingRectangle(camera_boards[2], buff=0.08, color=INSTANCE_TEAL, stroke_width=3)
        camera_robot = Dot([3.25, -0.7, 0], radius=0.12, color=WARN)
        camera_relation = DashedLine(camera_robot.get_center(), camera_boards[2].get_bottom(), color=INSTANCE_TEAL, stroke_width=2)
        camera_caption = Text("four visually similar whiteboards", font=style.FONT_FAMILY, font_size=15, color=MUTED)
        camera_caption.move_to([3.25, -1.35, 0])
        panel_3 = VGroup(
            title_3, map_panel, camera_panel, map_floor, boards, painting, painting_label,
            relation_arrow, relation_label, map_caption, camera_view, camera_wall,
            camera_boards, camera_target_glow, camera_robot, camera_relation, camera_caption,
        )

        # Limitations and project-page outro.
        limitations_title = Text(
            "Current limitations",
            font=style.FONT_FAMILY,
            font_size=31,
            weight=BOLD,
            color=style.TEXT_COLOR,
        ).move_to([0, 2.7, 0])
        dynamic_card = make_panel("Fast-moving objects", width=5.1, height=1.85)
        dynamic_card.move_to([-2.75, 0.55, 0])
        dynamic_detail = Text(
            "Tracking highly dynamic motion remains difficult.",
            font=style.FONT_FAMILY,
            font_size=16,
            color=style.TEXT_COLOR,
        ).move_to(dynamic_card.get_center() + DOWN * 0.25)
        prompt_card = make_panel("Predefined text prompts", width=5.1, height=1.85)
        prompt_card.move_to([2.75, 0.55, 0])
        prompt_detail = Text(
            "Detection searches a supplied prompt list.",
            font=style.FONT_FAMILY,
            font_size=16,
            color=style.TEXT_COLOR,
        ).move_to(prompt_card.get_center() + DOWN * 0.25)
        limitations = VGroup(limitations_title, dynamic_card, dynamic_detail, prompt_card, prompt_detail)

        outro = RoundedRectangle(width=10.8, height=3.2, corner_radius=0.2)
        outro.set_fill(style.BLOCK_FILL_COLOR, opacity=0.95).set_stroke(style.BLOCK_OUTLINE_COLOR, width=2.5)
        outro_title = Text(
            "SuperMap",
            font=style.FONT_FAMILY,
            font_size=43,
            weight=BOLD,
            color=style.TEXT_COLOR,
        ).move_to(outro.get_center() + UP * 0.68)
        outro_subtitle = Text(
            "A spatio-temporal map for visual-language navigation",
            font=style.FONT_FAMILY,
            font_size=20,
            color=style.TEXT_COLOR,
        ).move_to(outro.get_center() + UP * 0.02)
        outro_url = Text(
            "superodometry.com/supermap",
            font=style.FONT_FAMILY,
            font_size=23,
            color=style.BLOCK_OUTLINE_COLOR,
        ).move_to(outro.get_center() + DOWN * 0.72)
        outro_group = VGroup(outro, outro_title, outro_subtitle, outro_url)

        # Stage the evidence in order, with the credit fixed throughout.
        self.add(*rows[1:], drop_note)
        self.play(FadeIn(ablation_title), FadeIn(object_badge_group), run_time=1.2)
        self.play(FadeIn(rows[0], shift=UP * 0.12), run_time=1.2)
        self.wait(4.0)
        self.play(rows[1].animate.set_opacity(1), run_time=1.0)
        self.play(rows[2].animate.set_opacity(1), run_time=1.0)
        self.play(rows[3].animate.set_opacity(1), run_time=1.0)
        self.wait(5.0)
        self.play(Indicate(rows[0], color=INSTANCE_TEAL, scale_factor=1.025), run_time=1.2)
        self.wait(4.0)
        self.play(drop_note.animate.set_opacity(1), Indicate(rows[3], color=WARN, scale_factor=1.035), run_time=1.3)
        self.wait_until(25.5)

        self.play(FadeOut(panel_1), FadeIn(video_panel), FadeIn(graph_panel), FadeIn(title_2), run_time=1.0)
        self.play(
            LaggedStart(FadeIn(video_frames[0]), FadeIn(video_frames[1]), FadeIn(video_frames[2]), lag_ratio=0.25),
            Create(video_path), Create(video_path_2),
            run_time=1.8,
        )
        self.play(FadeIn(search_noise), FadeIn(video_caption), run_time=0.7)
        self.play(Create(timeline), FadeIn(graph_nodes), FadeIn(graph_tags), Create(search_wide), run_time=1.1)
        self.play(Transform(search_wide, search_narrow), FadeIn(target_item), FadeIn(graph_caption), run_time=1.3)
        self.wait_until(31.5)

        self.play(FadeOut(panel_2), FadeIn(map_panel), FadeIn(camera_panel), FadeIn(title_3), run_time=0.9)
        self.play(FadeIn(map_floor), FadeIn(boards), FadeIn(painting), FadeIn(painting_label), run_time=1.0)
        self.play(Create(relation_arrow), FadeIn(relation_label), FadeIn(map_caption), run_time=1.0)
        self.play(
            FadeIn(camera_view), Create(camera_wall), FadeIn(camera_boards), FadeIn(camera_robot),
            run_time=1.0,
        )
        self.play(Create(camera_target_glow), Create(camera_relation), FadeIn(camera_caption), run_time=1.0)
        self.wait_until(38.0)

        self.play(FadeOut(panel_3), FadeIn(limitations), run_time=0.9)
        self.play(
            dynamic_card[0].animate.set_stroke(color="#D3A294"),
            dynamic_card[1].animate.set_color("#76615A"),
            dynamic_detail.animate.set_color("#76615A"),
            run_time=0.3,
        )
        self.wait(0.18)
        self.play(
            dynamic_card[0].animate.set_stroke(color="#C8BDAE"),
            dynamic_card[1].animate.set_color(style.TEXT_COLOR),
            dynamic_detail.animate.set_color(style.TEXT_COLOR),
            run_time=0.35,
        )
        self.play(
            prompt_card[0].animate.set_stroke(color="#B5A7C8"),
            prompt_card[1].animate.set_color("#665D70"),
            prompt_detail.animate.set_color("#665D70"),
            run_time=0.3,
        )
        self.wait(0.18)
        self.play(
            prompt_card[0].animate.set_stroke(color="#C8BDAE"),
            prompt_card[1].animate.set_color(style.TEXT_COLOR),
            prompt_detail.animate.set_color(style.TEXT_COLOR),
            run_time=0.35,
        )
        self.wait_until(NARRATION_DURATION)
        self.play(FadeOut(limitations), FadeIn(outro_group), run_time=1.0)
        self.wait(max(0, SCENE_DURATION - self.time))

    def wait_until(self, timestamp):
        self.wait(max(0, timestamp - self.time))
