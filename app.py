import math
from typing import NamedTuple

import plotly.graph_objects as go
import streamlit as st


class QuadraticSolution(NamedTuple):
    discriminant: float
    root_one: complex
    root_two: complex
    vertex_x: float
    vertex_y: float
    extremum: str


def solve_quadratic(a: float, b: float, c: float) -> QuadraticSolution:
    """Solve ax^2 + bx + c = 0 and return its roots and vertex."""
    if not all(math.isfinite(value) for value in (a, b, c)):
        raise ValueError("All coefficients must be finite numbers.")
    if a == 0:
        raise ValueError("Coefficient A must not be zero for a quadratic equation.")

    discriminant = b * b - 4.0 * a * c
    if not math.isfinite(discriminant):
        raise ValueError("The coefficient values are too large to calculate safely.")

    denominator = 2.0 * a
    if denominator == 0 or not math.isfinite(denominator):
        raise ValueError("The coefficient values are outside the supported range.")

    if discriminant >= 0:
        square_root = math.sqrt(discriminant)
        q_value = -0.5 * (b + math.copysign(square_root, b))
        if q_value == 0:
            real_root_one = -b / denominator
            real_root_two = real_root_one
        else:
            real_root_one = q_value / a
            real_root_two = c / q_value
        root_one = complex(real_root_one, 0.0)
        root_two = complex(real_root_two, 0.0)
    else:
        real_part = -b / denominator
        imaginary_part = math.sqrt(-discriminant) / abs(denominator)
        root_one = complex(real_part, imaginary_part)
        root_two = complex(real_part, -imaginary_part)

    vertex_x = -b / denominator
    vertex_y = -(discriminant / 4.0) / a
    numeric_results = (
        root_one.real,
        root_one.imag,
        root_two.real,
        root_two.imag,
        vertex_x,
        vertex_y,
    )
    if not all(math.isfinite(value) for value in numeric_results):
        raise ValueError("The coefficient values are outside the supported range.")

    return QuadraticSolution(
        discriminant=discriminant,
        root_one=root_one,
        root_two=root_two,
        vertex_x=vertex_x,
        vertex_y=vertex_y,
        extremum="minimum" if a > 0 else "maximum",
    )


def format_root(root: complex) -> str:
    if root.imag == 0:
        return f"{root.real:.6g}"
    sign = "+" if root.imag > 0 else "-"
    return f"{root.real:.6g} {sign} {abs(root.imag):.6g}i"


def create_parabola_figure(
    a: float, b: float, c: float, solution: QuadraticSolution
) -> go.Figure:
    point_x_values = [solution.vertex_x]
    if solution.discriminant >= 0:
        point_x_values.extend((solution.root_one.real, solution.root_two.real))

    span = max(
        1.0,
        abs(solution.vertex_x) * 0.25,
        *(abs(value - solution.vertex_x) * 1.25 for value in point_x_values),
    )
    point_count = 401
    x_values = [
        solution.vertex_x + span * (2.0 * index / (point_count - 1) - 1.0)
        for index in range(point_count)
    ]
    if not all(math.isfinite(value) for value in x_values):
        raise ValueError("The coefficient values exceed the supported plotting range.")

    y_values = [a * x_value * x_value + b * x_value + c for x_value in x_values]
    if not all(math.isfinite(value) for value in y_values):
        raise ValueError("The coefficient values exceed the supported plotting range.")

    figure = go.Figure()
    figure.add_trace(
        go.Scatter(
            x=x_values,
            y=y_values,
            mode="lines",
            name="y = ax^2 + bx + c",
        )
    )
    figure.add_trace(
        go.Scatter(
            x=[solution.vertex_x],
            y=[solution.vertex_y],
            mode="markers",
            name="Vertex",
            marker={"size": 10, "color": "red"},
        )
    )
    figure.add_hline(y=0, line_dash="dash", line_color="gray")
    figure.update_layout(
        title="Quadratic Function",
        xaxis_title="x",
        yaxis_title="y",
        hovermode="x unified",
    )
    return figure


st.set_page_config(page_title="Quadratic Equation Solver")
st.title("Quadratic Equation Solver")
st.write("Solve and plot an equation in the form ax^2 + bx + c = 0.")

column_a, column_b, column_c = st.columns(3)
with column_a:
    coefficient_a = st.number_input(
        "Coefficient A", value=1.0, step=0.1, format="%.6g"
    )
with column_b:
    coefficient_b = st.number_input(
        "Coefficient B", value=-3.0, step=0.1, format="%.6g"
    )
with column_c:
    coefficient_c = st.number_input(
        "Coefficient C", value=2.0, step=0.1, format="%.6g"
    )

coefficients = (coefficient_a, coefficient_b, coefficient_c)
if st.button("Calculate & Plot", type="primary"):
    st.session_state.pop("solution", None)
    st.session_state.pop("solution_coefficients", None)
    try:
        solution = solve_quadratic(*coefficients)
    except ValueError as error:
        st.error(str(error))
    else:
        st.session_state["solution"] = solution
        st.session_state["solution_coefficients"] = coefficients

if st.session_state.get("solution_coefficients") != coefficients:
    st.session_state.pop("solution", None)
    st.session_state.pop("solution_coefficients", None)

solution = st.session_state.get("solution")
if solution is not None:
    st.subheader("Results")
    result_column_one, result_column_two = st.columns(2)
    with result_column_one:
        st.metric("Discriminant (Delta)", f"{solution.discriminant:.6g}")
        st.write(f"**Root 1:** {format_root(solution.root_one)}")
        st.write(f"**Root 2:** {format_root(solution.root_two)}")
    with result_column_two:
        st.write(
            f"**Vertex:** ({solution.vertex_x:.6g}, {solution.vertex_y:.6g})"
        )
        st.write(f"**Parabola has a:** {solution.extremum}")

    try:
        parabola_figure = create_parabola_figure(
            *coefficients, solution=solution
        )
    except ValueError as error:
        st.warning(f"Results are available, but the chart could not be plotted: {error}")
    else:
        st.plotly_chart(parabola_figure, use_container_width=True)

    if st.button("Clear Results"):
        st.session_state.pop("solution", None)
        st.session_state.pop("solution_coefficients", None)
        st.rerun()
