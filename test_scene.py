from manim import *

import project_style as style


class FormulaFactorization(Scene):
    def construct(self):
        style.apply_scene_style(self)

        term_specs = [
            (
                r"P(\mathcal{I}_t, \mathcal{M}_t, P_t \mid \mathcal{M}_{t-1}, Q_t)",
                "Joint distribution",
            ),
            (r"P(P_t \mid \mathcal{M}_{t-1}, Q_t)", "Pose Estimation"),
            (
                r"P(\mathcal{I}_t \mid \mathcal{M}_{t-1}, Q_t, P_t)",
                "Instance Association",
            ),
            (
                r"P(\mathcal{M}_t \mid \mathcal{M}_{t-1}, Q_t, P_t, \mathcal{I}_t)",
                "Online Map Update",
            ),
        ]

        columns = VGroup()
        for expression, label in term_specs:
            formula_box = style.make_formula_box(expression)
            caption = style.make_formula_label(label).next_to(formula_box, DOWN, buff=0.13)
            columns.add(VGroup(formula_box, caption))

        equals = style.make_formula_operator("=")
        multiplication = VGroup(
            style.make_formula_operator(r"\times"),
            style.make_formula_operator(r"\times"),
        )
        equation = VGroup(
            columns[0],
            equals,
            columns[1],
            multiplication[0],
            columns[2],
            multiplication[1],
            columns[3],
        ).arrange(RIGHT, buff=0.14, aligned_edge=DOWN)

        # Normalize the fourth box's vertical position to the first box.
        caption_y = columns[0][1].get_y()
        columns[3][0].set_y(columns[0][0].get_y())
        columns[3][1].next_to(columns[3][0], DOWN, buff=0.13)
        columns[3][1].set_y(caption_y)

        # Keep operators level with the boxed expressions, above their captions.
        operator_y = columns[0][0].get_center()[1]
        for operator in [equals, *multiplication]:
            operator.set_y(operator_y)

        equation.scale_to_fit_width(config.frame_width - 0.6)
        equation.move_to(ORIGIN)

        self.play(FadeIn(equation, shift=UP * 0.12), run_time=1.2)
        self.wait(8.8)
