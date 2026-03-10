import os
import dash
from dash import Dash, html, dcc
import dash_bootstrap_components as dbc
from data_loader import load_data

CSV_PATH = os.environ.get("AVOCADO_CSV", "avocado.csv")

app = Dash(
    __name__,
    use_pages=True,
    external_stylesheets=[dbc.themes.FLATLY],
    suppress_callback_exceptions=True,
    title="Avocado Dashboard",
)

try:
    _df = load_data(CSV_PATH)
    app.server.config["AVOCADO_DF"] = _df
    _load_error = None
except FileNotFoundError:
    app.server.config["AVOCADO_DF"] = None
    _load_error = (
        f"avocado.csv not found at '{CSV_PATH}'. Place it in the same folder as app.py."
    )

NAV_PAGES = [
    ("Overview", "/"),
    ("Pricing", "/pricing"),
    ("Geography", "/geography"),
    ("Trends", "/trends"),
    ("Deep Dives", "/deep-dives"),
]

navbar = dbc.Navbar(
    dbc.Container(
        [
            dbc.NavbarBrand(
                "Avocado Sales Dashboard", href="/", className="fw-bold fs-5"
            ),
            dbc.Nav(
                [
                    dbc.NavLink(label, href=href, active="exact")
                    for label, href in NAV_PAGES
                ],
                navbar=True,
                className="ms-auto",
            ),
        ],
        fluid=True,
    ),
    color="success",
    dark=True,
    sticky="top",
    className="mb-0",
)

app.layout = html.Div(
    [
        navbar,
        dbc.Alert(
            _load_error, color="danger", className="m-3", is_open=bool(_load_error)
        )
        if _load_error
        else html.Div(),
        dbc.Container(dash.page_container, fluid=True, className="py-3"),
    ]
)

if __name__ == "__main__":
    app.run(debug=False, host="0.0.0.0", port=8050)
