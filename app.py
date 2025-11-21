import dash
from dash import html, dcc
import dash_bootstrap_components as dbc
from flask import Flask, redirect

# Initialize the Flask server
server = Flask(__name__)
server.secret_key = 'good-luck-Antoine'  


# Initialize Dash app WITH the server
app = dash.Dash(
    __name__,
    server=server,  # This is crucial!
    use_pages=True,
    external_stylesheets=[dbc.themes.BOOTSTRAP],
    suppress_callback_exceptions=True
)

app.title = "Dashboard"

# Navigation sidebar
sidebar = dbc.Nav(
    [
        dbc.NavLink(
            [
                html.Div(page["name"], className="ms-2"),
            ],
            href=page["path"],
            active="exact",
        )
        for page in dash.page_registry.values()
    ],
    vertical=True,
    pills=True,
    className="bg-light",
)

# Main app layout
app.layout = dbc.Container([
    dcc.Location(id='url', refresh=False),
    dbc.Row([
        dbc.Col([
            html.H1("Dashboard", 
                   className="text-center bg-primary text-white p-3"),
            html.Hr(),
        ])
    ]),
    
    dbc.Row([
        dbc.Col([
            sidebar
        ], width=2, className="bg-light"),
        
        dbc.Col([
            dash.page_container
        ], width=10),
    ])
], fluid=True)

if __name__ == '__main__':
    app.run(debug=True, port=8050)
    # app.run(host="10.40.34.179",debug=False, port=8051)