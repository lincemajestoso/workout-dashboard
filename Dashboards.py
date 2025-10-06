import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html, Input, Output


app = Dash(__name__)

# Data import and cleaning

df1 = 'https://docs.google.com/spreadsheets/d/1szw1e546piQko0heluimKg_AobGzYVqy9XTDfvV6o5U/export?format=csv&gid=0#gid=0'
df2 = 'https://docs.google.com/spreadsheets/d/1szw1e546piQko0heluimKg_AobGzYVqy9XTDfvV6o5U/export?format=csv&gid=1877948211#gid=1877948211'
df1 = pd.read_csv(df1)
df2 = pd.read_csv(df2)

dfx = pd.merge(df1, df2, on='exercise_id')
dfx["date"] = pd.to_datetime(dfx["date"], errors="coerce", dayfirst=True)
dfx['total_weight_moved'] = dfx['weight_kg'] * dfx['sets'] * dfx['reps']

# -- App layout--

# - Filters -
app.layout = html.Div([
    html.H1('Workout Data Dashboard (Pedro Gonçalves)'),
    html.H4('This project compiles all workout data collected from June 17th 2025 until the most recent possible day (not up-to-date at the moment), in order to gather insights about performance and personal bests, by measuring total weight moved.'),
    html.Div([

        html.H3('Muscle Group'),
        dcc.Dropdown(
            id='muscle-group-dropdown',
            options=[{'label': m, 'value': m} for m in dfx['muscle_group'].unique()],
            style={'flex': '1'}

        ),
        html.H3('Exercise name',
                ),
        dcc.Dropdown(
            id='exercise-dropdown',
            style={'flex': '1'}
        ),
        html.H3('Exercise variation'),
        dcc.Dropdown(
            id='variation-dropdown',
            style={'flex': '1'}
        ),
        html.H3('Equipment used'),
        dcc.Dropdown(
            id='equipment-dropdown',
            style={'flex': '1'})
    ],
        style={
            "display": "flex",
            "gap": "10px",
            "alignItems": "center",
            "marginBottom": "20px"
        }),

    # - KPI Cards -

    html.Div([
            html.Div(id='card_pr'),
            html.Div(id='card_volume'),
        ], style={
        'display': 'flex',
        'gap': '20px',
        }),

# - Chart -
    html.Br(),
    html.Div(id='output_container'),

    dcc.Graph(id='exercise_chart')

])

# -----------------
# Exercise filters callbacks

# ---- Muscle Group Options ----
@app.callback(
    Output("muscle-group-dropdown", "options"),
    [
        Input("exercise-dropdown", "value"),
        Input("equipment-dropdown", "value"),
        Input("variation-dropdown", "value")
    ]
)
def update_muscle_options(exercise_slctd, equipment_slctd, variation_slctd):
    dff = dfx.copy()
    if exercise_slctd:
        dff = dff[dff["exercise_name"] == exercise_slctd]
    if equipment_slctd:
        dff = dff[dff["equipment"] == equipment_slctd]
    if variation_slctd:
        dff = dff[dff["variation"] == variation_slctd]

    return [{"label": m, "value": m} for m in sorted(dff["muscle_group"].dropna().unique())]


# ---- Exercise Options ----
@app.callback(
    Output("exercise-dropdown", "options"),
    [
        Input("muscle-group-dropdown", "value"),
        Input("equipment-dropdown", "value"),
        Input("variation-dropdown", "value")
    ]
)
def update_exercise_options(muscle_slctd, equipment_slctd, variation_slctd):
    dff = dfx.copy()
    if muscle_slctd:
        dff = dff[dff["muscle_group"] == muscle_slctd]
    if equipment_slctd:
        dff = dff[dff["equipment"] == equipment_slctd]
    if variation_slctd:
        dff = dff[dff["variation"] == variation_slctd]

    return [{"label": e, "value": e} for e in sorted(dff["exercise_name"].dropna().unique())]


# ---- Equipment Options ----
@app.callback(
    Output("equipment-dropdown", "options"),
    [
        Input("muscle-group-dropdown", "value"),
        Input("exercise-dropdown", "value"),
        Input("variation-dropdown", "value")
    ]
)
def update_equipment_options(muscle_slctd, exercise_slctd, variation_slctd):
    dff = dfx.copy()
    if muscle_slctd:
        dff = dff[dff["muscle_group"] == muscle_slctd]
    if exercise_slctd:
        dff = dff[dff["exercise_name"] == exercise_slctd]
    if variation_slctd:
        dff = dff[dff["variation"] == variation_slctd]

    return [{"label": eq, "value": eq} for eq in sorted(dff["equipment"].dropna().unique())]


# ---- Variation Options ----
@app.callback(
    Output("variation-dropdown", "options"),
    [
        Input("muscle-group-dropdown", "value"),
        Input("exercise-dropdown", "value"),
        Input("equipment-dropdown", "value")
    ]
)
def update_variation_options(muscle_slctd, exercise_slctd, equipment_slctd):
    dff = dfx.copy()
    if muscle_slctd:
        dff = dff[dff["muscle_group"] == muscle_slctd]
    if exercise_slctd:
        dff = dff[dff["exercise_name"] == exercise_slctd]
    if equipment_slctd:
        dff = dff[dff["equipment"] == equipment_slctd]

    return [{"label": v, "value": v} for v in sorted(dff["variation"].dropna().unique())]



# ------------------------------------------------------------------------------
# Connect the Plotly graphs with Dash Components

@app.callback(
    [Output(component_id='output_container', component_property='children'),
     Output(component_id='exercise_chart', component_property='figure'),
     Output(component_id='card_pr', component_property='children'),
     Output(component_id='card_volume', component_property='children')
     ],
    [Input(component_id='muscle-group-dropdown', component_property='value'),
     Input(component_id='exercise-dropdown', component_property='value'),
     Input(component_id='variation-dropdown', component_property='value'),
     Input(component_id='equipment-dropdown', component_property='value')]
)

def update_graph(muscle_slctd, exercise_slctd, variation_slctd, equipment_slctd):

    if all(slctd is None for slctd in [muscle_slctd, exercise_slctd, variation_slctd, equipment_slctd]):
        container = f'Data displayed for all exercises. Select variables to filter data.'
    else:
        container = f'The selection currently being displayed is: {muscle_slctd}, {exercise_slctd}, {variation_slctd}, {equipment_slctd}'

    dff = dfx.copy()
    if muscle_slctd is not None:
        dff = dff[dff['muscle_group'] == muscle_slctd]
    if exercise_slctd is not None:
        dff = dff[dff['exercise_name'] == exercise_slctd]
    if variation_slctd is not None:
        dff = dff[dff['variation'] == variation_slctd]
    if equipment_slctd is not None:
        dff = dff[dff['equipment'] == equipment_slctd]

    if dff.empty:
        card_pr = html.H4('PR: -')
    else:
        row_pr = dff.loc[dff['weight_kg'].idxmax()]
        card_pr = html.H4(f'PR: {row_pr['weight_kg']} kg x {row_pr['reps']}')

    card_volume = html.H4(f"Total Volume: {dff['total_weight_moved'].sum():,.0f} kg")


    fig = px.bar(
        data_frame=dff,
        x='date',
        y='total_weight_moved',
        color='muscle_group',
    )

    fig.update_xaxes(categoryorder='category ascending')

    fig.update_layout(
        title_text='Exercise data',
        title_xanchor='center',
        title_font=dict(size=24),
        title_x=0.5
,
    )

    return container, fig, card_pr, card_volume

# ------------------------------------------------------------------------------
if __name__ == '__main__':
    app.run(debug=True)


