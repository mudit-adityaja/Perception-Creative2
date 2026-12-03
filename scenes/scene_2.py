"""Scene 2: probabilistic factorization and SuperMap's three layers."""

from pathlib import Path

from manim import *

import project_style as style


PROJECT_ROOT = Path(__file__).resolve().parents[1]
NARRATION_PATH = PROJECT_ROOT / "assets" / "scene_2_narration.m4a"
NARRATION_DURATION = 32.064
SCENE_DURATION = 33.0

POSE_BLUE = "#3979B8"
INSTANCE_TEAL = "#238A83"
GRAPH_PURPLE = "#7756A8"


def make_scene_graph_icon():
    """A compact purple node-edge motif for the 4D scene graph callout."""
    points = [
        LEFT * 0.48 + UP * 0.12,
        LEFT * 0.10 + UP * 0.34,
        RIGHT * 0.30 + UP * 0.22,
        LEFT * 0.18 + DOWN * 0.23,
        RIGHT * 0.48 + DOWN * 0.12,
    ]
    links = [(0, 1), (1, 2), (0, 3), (3, 4), (1, 3), (2, 4)]
    edges = VGroup(
        *(Line(points[a], points[b], color=GRAPH_PURPLE, stroke_width=2.5) for a, b in links)
    )
    nodes = VGroup(
        *(Dot(point, radius=0.085, color=GRAPH_PURPLE) for point in points)
    )
    return VGroup(edges, nodes)


class Scene2(Scene):
    def construct(self):
        style.apply_scene_style(self)

        lhs = MathTex(
            r"P(\mathcal{I}_t,",
            r"\mathcal{M}_t",
            r",P_t\mid",
            r"\mathcal{M}_{t-1}",
            ",",
            r"Q_t",
            ")",
            color=style.TEXT_COLOR,
        )
        equals = MathTex("=", color=style.TEXT_COLOR)
        pose = MathTex(
            r"P(P_t\mid",
            r"\mathcal{M}_{t-1}",
            ",",
            r"Q_t",
            ")",
            color=style.TEXT_COLOR,
        )
        times_1 = MathTex(r"\times", color=style.ARROW_COLOR)
        association = MathTex(
            r"P(\mathcal{I}_t\mid",
            r"\mathcal{M}_{t-1}",
            ",",
            r"Q_t",
            r",P_t)",
            color=style.TEXT_COLOR,
        )
        times_2 = MathTex(r"\times", color=style.ARROW_COLOR)
        map_update = MathTex(
            r"P(",
            r"\mathcal{M}_t",
            r"\mid",
            r"\mathcal{M}_{t-1}",
            ",",
            r"Q_t",
            r",P_t,\mathcal{I}_t)",
            color=style.TEXT_COLOR,
        )
        # Reflow the factorization into three readable rows. Each multiplication
        # sign stays outside its probability term.
        lhs_equals_pose = VGroup(lhs, equals, pose).arrange(RIGHT, buff=0.16)
        association_row = VGroup(times_1, association).arrange(RIGHT, buff=0.16)
        map_update_row = VGroup(times_2, map_update).arrange(RIGHT, buff=0.16)
        formula_rows = VGroup(lhs_equals_pose, association_row, map_update_row)
        # Scale the rows together so every symbol keeps a consistent size.
        formula_rows.arrange(DOWN, aligned_edge=LEFT, buff=0.38)
        formula_rows.scale_to_fit_width(config.frame_width - 1.0)
        formula_rows.move_to([0, 0.2, 0])
        # Keep the two lower factors to the right so the Layer 3 arrow can
        # travel from the left-hand M_t to its graph icon without crossing text.
        association_row.shift(RIGHT * 4.2)
        map_update_row.shift(RIGHT * 4.2)

        pose_label = Text(
            "Layer 1: Geometric Pose Estimation",
            font=style.FONT_FAMILY,
            font_size=20,
            color=POSE_BLUE,
        ).next_to(pose, DOWN, buff=0.08)

        association_label = Text(
            "Layer 2: Instance Association",
            font=style.FONT_FAMILY,
            font_size=19,
            color=INSTANCE_TEAL,
        ).next_to(association, DOWN, buff=0.08)
        map_update_label = Text(
            "Layer 2: Online Map Update",
            font=style.FONT_FAMILY,
            font_size=19,
            color=INSTANCE_TEAL,
        ).next_to(map_update, DOWN, buff=0.08)

        graph_icon = make_scene_graph_icon()
        graph_label = Text(
            "Layer 3: 4D Scene Graph",
            font=style.FONT_FAMILY,
            font_size=23,
            color=GRAPH_PURPLE,
        )
        graph_callout = VGroup(graph_icon, graph_label).arrange(DOWN, buff=0.10)
        graph_callout.move_to([lhs[1].get_center()[0], -2.80, 0])
        # Stack the graph callout under the left-hand M_t so its arrow is vertical.
        mt_anchor = lhs[1].get_bottom() + DOWN * 0.06
        graph_arrow = Arrow(
            mt_anchor,
            graph_icon.get_top() + UP * 0.02,
            color=GRAPH_PURPLE,
            stroke_width=3.5,
            buff=0.08,
            max_tip_length_to_length_ratio=0.18,
        )

        equation = VGroup(*formula_rows)
        sensor_and_previous_map = VGroup(
            lhs[3], lhs[5],
            pose[1], pose[3],
            association[1], association[3],
            map_update[3], map_update[5],
        )
        def wait_until(timestamp):
            remaining = timestamp - self.time
            if remaining > 0.01:
                self.wait(remaining)

        self.add_sound(str(NARRATION_PATH), time_offset=0)
        self.play(Write(equation), run_time=3.0)
        # Match emphasis to the narration: inputs first, then each factor in
        # the order it is named, followed by the three explicit layer roles.
        wait_until(5.1)
        self.play(
            Indicate(
                sensor_and_previous_map,
                color=style.ARROW_COLOR,
                scale_factor=style.EMPHASIS_SCALE_FACTOR,
            ),
            run_time=style.INPUT_EMPHASIS_RUN_TIME,
        )
        wait_until(11.0)
        self.play(
            Indicate(pose, color=POSE_BLUE, scale_factor=style.EMPHASIS_SCALE_FACTOR),
            run_time=style.EMPHASIS_RUN_TIME,
        )
        self.play(
            Indicate(association, color=INSTANCE_TEAL, scale_factor=style.EMPHASIS_SCALE_FACTOR),
            run_time=style.EMPHASIS_RUN_TIME,
        )
        self.play(
            Indicate(map_update, color=INSTANCE_TEAL, scale_factor=style.EMPHASIS_SCALE_FACTOR),
            run_time=style.EMPHASIS_RUN_TIME,
        )

        # The narration pauses, then maps those same factors to system layers.
        wait_until(15.0)
        self.play(FadeIn(pose_label, shift=UP * 0.08), run_time=style.EMPHASIS_RUN_TIME)
        self.play(
            Indicate(
                VGroup(pose, pose_label),
                color=POSE_BLUE,
                scale_factor=style.EMPHASIS_SCALE_FACTOR,
            ),
            run_time=style.EMPHASIS_RUN_TIME,
        )
        wait_until(17.0)
        self.play(
            FadeIn(association_label, shift=UP * 0.08),
            run_time=0.6,
        )
        self.play(
            Indicate(
                VGroup(association, association_label),
                color=INSTANCE_TEAL,
                scale_factor=style.EMPHASIS_SCALE_FACTOR,
            ),
            run_time=style.EMPHASIS_RUN_TIME,
        )
        wait_until(20.5)
        self.play(
            FadeIn(map_update_label, shift=UP * 0.08),
            run_time=0.6,
        )
        self.play(
            Indicate(
                VGroup(map_update, map_update_label),
                color=INSTANCE_TEAL,
                scale_factor=style.EMPHASIS_SCALE_FACTOR,
            ),
            run_time=style.EMPHASIS_RUN_TIME,
        )
        wait_until(25.9)
        self.play(
            Create(graph_arrow),
            FadeIn(graph_callout, shift=UP * 0.12),
            run_time=1.2,
        )
        wait_until(28.1)
        self.play(Indicate(graph_callout, color=GRAPH_PURPLE, scale_factor=1.04), run_time=0.8)
        remaining = SCENE_DURATION - self.time
        if remaining > 0.01:
            self.wait(remaining)
