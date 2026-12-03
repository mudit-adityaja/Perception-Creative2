"""Reusable Manim geometry for the SuperMap explainer's wheeled rover."""

import numpy as np
from manim import DEGREES, ORIGIN, OUT, RIGHT, UP, Cylinder, Line3D, Sphere, VGroup

import project_style as style


# The lens uses the same local transform as the rover geometry.
# These dimensions illustrate calibration in the scene.
ROVER_SCALE = 1.13
ROVER_FLOOR_Z = -0.43
LENS_CENTER = np.array([0.44, 0.0, 0.73])
ROVER_FLOOR = np.array([0.0, 0.0, ROVER_FLOOR_Z])
CAMERA_PUSH, _, CAMERA_RISE = ROVER_FLOOR + ROVER_SCALE * (LENS_CENTER - ROVER_FLOOR)
CAMERA_YAW_FROM_CHASSIS = 32 * DEGREES


def make_rover():
    """Return a fresh rover with its body pose at the origin.

    Local +X is the camera's forward direction. Place the body's origin
    at world z = -ROVER_FLOOR_Z to make the wheels meet a floor at z = 0.
    """
    shell = "#DDD4C3"
    tire = "#343A3B"
    metal = "#6A7973"
    glass = "#164542"

    def ellipsoid(center, radii, color, resolution=(9, 14)):
        part = Sphere(radius=1, resolution=resolution)
        for axis, radius in enumerate(radii):
            part.stretch(radius, axis, about_point=ORIGIN)
        return part.set_fill(color, opacity=1).set_stroke(width=0).move_to(center)

    def cylinder(center, radius, length, axis, color):
        return Cylinder(
            radius=radius, height=length, direction=axis, resolution=(2, 20),
        ).set_fill(color, opacity=1).set_stroke(width=0).move_to(center)

    def shaft(start, end, color, thickness):
        return Line3D(start, end, color=color, thickness=thickness, resolution=(2, 8))

    wheels = VGroup()
    arms = VGroup()
    for side in (-1, 1):
        axle_y = 0.43 * side
        wheels.add(
            cylinder([-0.03, axle_y, -0.15], 0.28, 0.18, UP, tire),
            cylinder([-0.03, 0.527 * side, -0.15], 0.188, 0.024, UP, metal),
            cylinder([-0.03, 0.545 * side, -0.15], 0.132, 0.024, UP, shell),
            cylinder([-0.03, 0.562 * side, -0.15], 0.055, 0.025, UP, style.ARROW_COLOR),
        )
        shoulder = np.array([0.02, 0.31 * side, 0.44])
        elbow = np.array([0.12, 0.51 * side, 0.40])
        wrist = np.array([0.30, 0.56 * side, 0.50])
        arms.add(
            ellipsoid(shoulder, (0.092, 0.092, 0.092), style.ARROW_COLOR, (6, 10)),
            shaft(shoulder, elbow, metal, 0.079),
            ellipsoid(elbow, (0.065, 0.065, 0.065), tire, (6, 10)),
            shaft(elbow, wrist, shell, 0.064),
            ellipsoid(wrist, (0.059, 0.058, 0.060), style.ARROW_COLOR, (6, 10)),
        )
        for spread in (-1, 1):
            arms.add(
                shaft(wrist, wrist + [0.12, 0.0, 0.051 * spread], tire, 0.034),
                shaft(
                    wrist + [0.12, 0.0, 0.051 * spread],
                    wrist + [0.17, 0.0, 0.024 * spread], tire, 0.027,
                ),
            )

    chassis = VGroup(
        wheels,
        ellipsoid([-0.045, 0, 0.12], (0.40, 0.38, 0.27), style.ARROW_COLOR),
        ellipsoid([0, 0, 0.27], (0.37, 0.37, 0.29), shell),
        cylinder([0.005, 0, 0.505], 0.27, 0.11, OUT, style.ARROW_COLOR),
        arms,
    ).rotate(-CAMERA_YAW_FROM_CHASSIS, axis=OUT, about_point=ORIGIN)

    lens = LENS_CENTER
    head = VGroup(
        ellipsoid([0.025, 0, 0.735], (0.365, 0.377, 0.302), shell),
        cylinder(lens - [0.050, 0, 0], 0.196, 0.108, RIGHT, style.ARROW_COLOR),
        cylinder(lens - [0.003, 0, 0], 0.154, 0.044, RIGHT, tire),
        ellipsoid(lens, (0.058, 0.124, 0.124), glass, (8, 14)),
        ellipsoid(lens + [0.051, -0.038, 0.041], (0.012, 0.029, 0.029), style.BLOCK_FILL_COLOR, (5, 8)),
        shaft([-0.16, 0.10, 0.95], [-0.19, 0.10, 1.18], metal, 0.030),
        shaft([-0.19, 0.10, 1.18], [-0.10, 0.10, 1.34], metal, 0.027),
        ellipsoid([-0.10, 0.10, 1.35], (0.059, 0.059, 0.063), style.ARROW_COLOR, (6, 10)),
    )
    return VGroup(chassis, head).scale(ROVER_SCALE, about_point=ROVER_FLOOR)
