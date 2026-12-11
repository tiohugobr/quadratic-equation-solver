# Quadratic Equation Solver

A Streamlit application that solves and plots quadratic equations in the form
`ax^2 + bx + c = 0`. It displays the discriminant, real or complex roots,
vertex coordinates, and whether the parabola has a maximum or minimum.

## Run locally

From the `00_Tests/Quadratic_Equation` folder, run these commands in
PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Streamlit prints a local URL in the terminal. Open that URL in a browser to use
the application.

Coefficient A must be non-zero. If A is zero or the coefficient values are
outside the supported calculation range, the application displays an error.
