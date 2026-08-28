# Import required libraries
import pandas as pd
import dash
from dash import html, dcc
from dash.dependencies import Input, Output
import plotly.express as px

# Read the SpaceX launch data into pandas dataframe
spacex_df = pd.read_csv("spacex_launch_dash.csv")
max_payload = spacex_df["Payload Mass (kg)"].max()
min_payload = spacex_df["Payload Mass (kg)"].min()

# Create a Dash application
app = dash.Dash(__name__)

# Create an app layout
app.layout = html.Div(children=[
    html.H1(
        "SpaceX Launch Records Dashboard",
        style={"textAlign": "center", "color": "#503D36", "font-size": 40},
    ),

    # TASK 1: Launch Site dropdown
    dcc.Dropdown(
        id="site-dropdown",
        options=[
            {"label": "All Sites", "value": "ALL"},
            *[
                {"label": site, "value": site}
                for site in sorted(spacex_df["Launch Site"].dropna().unique())
            ],
        ],
        value="ALL",
        placeholder="Select a Launch Site here",
        searchable=True,
    ),
    html.Br(),

    # TASK 2: Pie chart
    html.Div(dcc.Graph(id="success-pie-chart")),
    html.Br(),

    html.P("Payload range (Kg):"),

    # TASK 3: Payload range slider
    dcc.RangeSlider(
        id="payload-slider",
        min=0,
        max=10000,
        step=1000,
        marks={i: str(i) for i in range(0, 10001, 1000)},
        value=[min_payload, max_payload],
    ),

    # TASK 4: Scatter chart
    html.Div(dcc.Graph(id="success-payload-scatter-chart")),
])


# TASK 2: Callback for pie chart
@app.callback(
    Output(component_id="success-pie-chart", component_property="figure"),
    Input(component_id="site-dropdown", component_property="value"),
)
def get_pie_chart(entered_site):
    if entered_site == "ALL":
        success_counts = spacex_df["class"].value_counts().reset_index()
        success_counts.columns = ["class", "count"]
        fig = px.pie(
            success_counts,
            values="count",
            names="class",
            title="Total Success Launches for All Sites",
        )
    else:
        filtered_df = spacex_df[spacex_df["Launch Site"] == entered_site]
        outcome_counts = filtered_df["class"].value_counts().reset_index()
        outcome_counts.columns = ["class", "count"]
        outcome_counts["Outcome"] = outcome_counts["class"].map(
            {1: "Success", 0: "Failure"}
        )
        fig = px.pie(
            outcome_counts,
            values="count",
            names="Outcome",
            title=f"Launch Success vs Failure for {entered_site}",
        )
    return fig


# TASK 4: Callback for scatter plot
@app.callback(
    Output(
        component_id="success-payload-scatter-chart",
        component_property="figure",
    ),
    [
        Input(component_id="site-dropdown", component_property="value"),
        Input(component_id="payload-slider", component_property="value"),
    ],
)
def get_scatter_chart(entered_site, payload_range):
    low, high = payload_range

    filtered_df = spacex_df[
        (spacex_df["Payload Mass (kg)"] >= low)
        & (spacex_df["Payload Mass (kg)"] <= high)
    ]

    if entered_site != "ALL":
        filtered_df = filtered_df[filtered_df["Launch Site"] == entered_site]

    title_site = "All Sites" if entered_site == "ALL" else entered_site

    fig = px.scatter(
        filtered_df,
        x="Payload Mass (kg)",
        y="class",
        color="Booster Version Category",
        title=f"Payload vs Launch Outcome — {title_site}",
        labels={"class": "Launch Outcome (0 = Failure, 1 = Success)"},
    )
    return fig


# Run the app
if __name__ == "__main__":
    app.run()
