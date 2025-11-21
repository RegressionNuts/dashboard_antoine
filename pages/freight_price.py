import dash
from dash import html, dcc
import dash_bootstrap_components as dbc
import plotly.express as px
import pandas as pd
import plotly.graph_objects as go
from dash import callback, Output, Input
from data.configs.freight_data_config import ROUTE_INFO,DATA_PATH
import colorsys

PRICE_CURVE = {
    'Current_Month': '0_10', 
    'Front_Month': '1_3',
    'Current_Quarter':'0_15',
    'Front_Quarter':'1_3'
}

dash.register_page(__name__, path='/freight-price', name='Freight Price', category="Freight")

def load_route_data(symbol):
    rootpath = DATA_PATH[symbol]
    routes= list(ROUTE_INFO[symbol].keys())+['spot']
    toplot = pd.DataFrame()
    for route in routes:
        _df = pd.read_csv(f'{rootpath}/{route}.csv')
        _df['date'] = pd.to_datetime(_df['date'])
        _df.set_index('date', inplace=True)
        toplot[f'{route}_spot'] =_df['close'] #/factor[route]
    return toplot

def load_price(symbol,price_tag):
    rootpath = DATA_PATH[symbol]
    path = f'{rootpath}/{symbol}_{PRICE_CURVE[price_tag]}.csv'
    data = pd.read_csv(path)
    data['date'] = pd.to_datetime(data['date'])
    data.set_index('date', inplace=True)
   
    data.rename(columns={'close':f'{price_tag}_spot'}, inplace=True)
    return data[[f'{price_tag}{tail}' for tail in ['_spot']]]
    

def generate_colors(k, saturation=0.7, value=0.9):
    if k <= 0:
        return []
    
    colors = []
    for i in range(k):
        hue = i / max(k, 1)
        r, g, b = colorsys.hsv_to_rgb(hue, saturation, value)
        
        hex_color = '#{:02x}{:02x}{:02x}'.format(
            int(r * 255), 
            int(g * 255), 
            int(b * 255)
        )
        colors.append(hex_color)
    return colors

def create_figure(ship_tag, data_tag, price_tag, x_range=None):
    routes = list(ROUTE_INFO[ship_tag].keys())+['spot'] + [price_tag]
    routes_info = load_route_data(ship_tag)
    price_curve = load_price(ship_tag, price_tag)

    routes_info = pd.merge(routes_info, price_curve, how='left', left_index=True, right_index=True)
    fig = go.Figure()
    print(routes_info.columns)

    colors = generate_colors(len(routes))
    
    # Filter data if x_range is provided
    if x_range and len(x_range) == 2:
        start_date, end_date = pd.to_datetime(x_range[0]), pd.to_datetime(x_range[1])
        routes_info = routes_info[(routes_info.index >= start_date) & (routes_info.index <= end_date)]
        price_curve = price_curve[(price_curve.index >= start_date) & (price_curve.index <= end_date)]
    
    # Calculate Y-axis ranges based on filtered data
    y1_min, y1_max = float('inf'), float('-inf')
    y2_min, y2_max = float('inf'), float('-inf')
    
    for i in range(len(routes)):
        color = colors[i]
        route = routes[i]
        y_data = routes_info[f'{route}_{data_tag}'].dropna()
        
        if len(y_data) > 0:
            y1_min = min(y1_min, y_data.min())
            y1_max = max(y1_max, y_data.max())
        
        tag = f'<b>{route}</b>'+'<br>Date: %{x}<br>Value: %{y:.2f}<extra></extra>'
        fig.add_trace(go.Scatter(
            x=routes_info.index,
            y=routes_info[f'{route}_{data_tag}'],
            mode='lines',
            name=route,
            line=dict(color=color, width=2),
            hovertemplate=tag,
            yaxis='y1'
        ))
    
    # Add price curve
    if data_tag != 'spot'and len(price_curve) > 0:
        y2_min = price_curve[f'{price_tag}_spot'].min()
        y2_max = price_curve[f'{price_tag}_spot'].max()
        
        tag_price = f'<b>{price_tag} Price</b>'+'<br>Date: %{x}<br>Value: %{y:.2f}<extra></extra>'
        fig.add_trace(go.Scatter(
            x=price_curve.index,
            y=price_curve[f'{price_tag}_spot'],
            mode='lines',
            name=f'{price_tag} Price',
            line=dict(color='black', width=3, dash='dot'),
            hovertemplate=tag_price,
            yaxis='y2'
        ))
    
    # Add padding to Y-axis ranges
    y1_padding = (y1_max - y1_min) * 0.05 if y1_max > y1_min else abs(y1_min) * 0.05
    y2_padding = (y2_max - y2_min) * 0.05 if y2_max > y2_min else abs(y2_min) * 0.05
    
    y1_range = [y1_min - y1_padding, y1_max + y1_padding]
    y2_range = [y2_min - y2_padding, y2_max + y2_padding]
    
    # Update layout
    fig.update_layout(
        title={
            'text': f'{ship_tag} Routes {data_tag}',
            'x': 0.5,
            'xanchor': 'center',
            'font': {'size': 20}
        },
        xaxis=dict(
            title='Date',
            rangeselector=dict(
                buttons=list([
                    dict(count=7, label="1w", step="day", stepmode="backward"),
                    dict(count=1, label="1m", step="month", stepmode="backward"),
                    dict(count=3, label="3m", step="month", stepmode="backward"),
                    dict(count=6, label="6m", step="month", stepmode="backward"),
                    dict(count=1, label="YTD", step="year", stepmode="todate"),
                    dict(count=1, label="1y", step="year", stepmode="backward"),
                    dict(step="all", label="All")
                ]),
                bgcolor='lightblue',
                activecolor='blue',
                font={'color': 'black'}
            ),
            rangeslider=dict(
                visible=True,
                thickness=0.08,
                bgcolor='lightgray'
            ),
            type="date"
        ),
        yaxis=dict(
            title='Value',
            gridcolor='lightgray',
            range=y1_range
        ),
        yaxis2=dict(
            title=f'{price_tag} Price',
            title_font=dict(size=12),
            anchor='x',
            overlaying='y',
            side='right',
            range=y2_range
        ),
        plot_bgcolor='white',
        height=700,
        showlegend=True,
        hovermode='x unified',
        legend=dict(
            orientation="v",
            yanchor="bottom",
            y=0.5,
            xanchor="right",
            x=1.3
        )
    )
    
    return fig

layout = dbc.Container([
    html.H1("Freight Price Analysis"),
    html.Hr(),
    
    html.Div([
        html.Label("Ship Route", 
                style={'fontWeight': 'bold', 'marginBottom': '10px', 'color': '#2c3e50'}),
        dcc.RadioItems(
            options=['C5TC', 'P4TC', 'S10TC'], 
            value='C5TC', 
            id='ship_tag',
            inline=True,
            labelStyle={
                'marginRight': '20px',
                'padding': '5px 10px',
                'fontWeight': '500'
            },
            style={'marginBottom': '20px'}
        )
    ]),
    html.Div([
        html.Label("Data Type", 
                style={'fontWeight': 'bold', 'marginBottom': '10px', 'color': '#2c3e50'}),
        dcc.RadioItems(
            options=['spot'], 
            value='spot', 
            id='data_tag',
            inline=True,
            labelStyle={
                'marginRight': '15px',
                'padding': '5px 10px',
                'fontWeight': '500'
            }
        )
    ]),
    html.Div([
        html.Label("Price Curve", 
                style={'fontWeight': 'bold', 'marginBottom': '10px', 'color': '#2c3e50'}),
        dcc.RadioItems(
            options=['Current_Month', 'Front_Month', 'Current_Quarter', 'Front_Quarter', 'Front_Year'], 
            value='Current_Month', 
            id='price_tag',
            inline=True,
            labelStyle={
                'marginRight': '15px',
                'padding': '5px 10px',
                'fontWeight': '500'
            }
        )
    ]),
    dbc.Col([
        dcc.Graph(
            id='freight-price-fig',
            config={
                'displayModeBar': True,
                'modeBarButtonsToAdd': ['select2d', 'lasso2d'],
                'displaylogo': False
            }
        )
    ]),
])

@callback(
    Output('freight-price-fig', 'figure'),
    [
        Input('ship_tag', 'value'),
        Input('data_tag', 'value'),
        Input('price_tag', 'value'),
        Input('freight-price-fig', 'relayoutData')
    ]
)
def update_freight_price_fig(ship_tag, data_tag, price_tag, relayout_data):
    # Extract x-axis range from relayout data if available
    x_range = None
    if relayout_data:
        if 'xaxis.range[0]' in relayout_data and 'xaxis.range[1]' in relayout_data:
            x_range = [relayout_data['xaxis.range[0]'], relayout_data['xaxis.range[1]']]
        elif 'xaxis.range' in relayout_data:
            x_range = relayout_data['xaxis.range']
    
    # Create figure with adaptive Y-axes
    fig = create_figure(ship_tag, data_tag, price_tag, x_range)
    
    return fig