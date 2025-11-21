import dash
from dash import html, dcc
import dash_bootstrap_components as dbc

dash.register_page(__name__, path='/', name='Home', order=0)

# Category definitions
categories = {
    "Freight": {
        "color": "success", 
        "pages": [
            {"name": "Price Analysis", "path": "/freight-price", "description": "Freight price movements and analysis"},
        ]
    },
   
}

def create_category_card(category_name, category_data):
    cards = []
    for page in category_data["pages"]:
        card = dbc.Card([
            dbc.CardBody([
                html.H5(page["name"], className=f"card-title text-{category_data['color']}"),
                html.P(page["description"], className="card-text"),
                dbc.Button("View Page", 
                          color=category_data["color"], 
                          href=page["path"],
                          size="sm")
            ])
        ], className="h-100")
        cards.append(dbc.Col(card, width=4))
    
    return html.Div([
        html.H2(category_name, className=f"mt-4 text-{category_data['color']}"),
        html.Hr(),
        dbc.Row(cards, className="g-3 mb-4")
    ])

layout = dbc.Container([
    html.Div([
        html.H1("Welcome! :) ", className="text-center my-4"),
        html.P("Select a category and page to explore commodity data and analytics", 
              className="text-center text-muted lead mb-5"),
    ]),
    
    # Display all categories
    *[create_category_card(cat_name, cat_data) for cat_name, cat_data in categories.items()]
], fluid=True)