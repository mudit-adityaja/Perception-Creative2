from manim import *


class IntroScene(Scene):
    def construct(self):
        title = Text("Hello, Manim!")
        subtitle = Text("A new visual project", font_size=28).next_to(title, DOWN)
        self.play(Write(title))
        self.play(FadeIn(subtitle, shift=UP * 0.2))
        self.wait()
