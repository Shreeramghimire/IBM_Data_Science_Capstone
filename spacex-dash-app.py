# Import required libraries
import pandas as pd
import dash
from dash import html, dcc
from dash.dependencies import Input, Output
import plotly.express as px

# Read the airline data into pandas dataframe
spacex_df = pd.read_csv("spacex_launch_dash.csv")
max_payload = spacex_df['Payload Mass (kg)'].max()
min_payload = spacex_df['Payload Mass (kg)'].min()

# Create a dash application
app = dash.Dash(__name__)

# Create an app layout
app.layout = html.Div(children=[
    html.H1('SpaceX Launch Records Dashboard',
            style={'textAlign': 'center', 'color': '#503D36',
                   'font-size': 40}),
    
    # TASK 1: Add a dropdown list to enable Launch Site selection
    dcc.Dropdown(id='site-dropdown',
                 options=[
                     {'label': 'All Sites', 'value': 'ALL'},
                     {'label': 'CCAFS LC-40', 'value': 'CCAFS LC-40'},
                     {'label': 'VAFB SLC-4E', 'value': 'VAFB SLC-4E'},
                     {'label': 'KSC LC-39A', 'value': 'KSC LC-39A'},
                     {'label': 'CCAFS SLC-40', 'value': 'CCAFS SLC-40'}
                 ],
                 value='ALL',
                 placeholder='Select a Launch Site here',
                 searchable=True
    ),
    
    html.Br(),

    # TASK 2: Add a pie chart to show the total successful launches count for all sites
    html.Div(dcc.Graph(id='success-pie-chart')),
    html.Br(),

    html.P("Payload range (Kg):"),
    
    # TASK 3: Add a slider to select payload range
    dcc.RangeSlider(id='payload-slider',
                    min=0,
                    max=10000,
                    step=1000,
                    marks={0: '0 kg', 2500: '2500 kg', 5000: '5000 kg', 
                           7500: '7500 kg', 10000: '10000 kg'},
                    value=[min_payload, max_payload]
    ),
    
    html.Br(),

    # TASK 4: Add a scatter chart to show the correlation between payload and launch success
    html.Div(dcc.Graph(id='success-payload-scatter-chart')),
])

# TASK 2 callback
@app.callback(
    Output('success-pie-chart', 'figure'),
    Input('site-dropdown', 'value')
)
def get_pie_chart(entered_site):
    if entered_site == 'ALL':
        success_by_site = spacex_df[spacex_df['class'] == 1].groupby('Launch Site').size().reset_index(name='count')
        fig = px.pie(success_by_site, values='count', names='Launch Site', 
                    title='Total Successful Launches by Site',
                    color_discrete_sequence=px.colors.qualitative.Set3)
        return fig
    else:
        site_data = spacex_df[spacex_df['Launch Site'] == entered_site]
        success_count = site_data[site_data['class'] == 1].shape[0]
        failure_count = site_data[site_data['class'] == 0].shape[0]
        fig = px.pie(values=[success_count, failure_count], 
                    names=['Success', 'Failure'],
                    title=f'Success vs Failure for {entered_site}',
                    color=['Success', 'Failure'],
                    color_discrete_map={'Success': 'green', 'Failure': 'red'})
        return fig

# TASK 4 callback
@app.callback(
    Output('success-payload-scatter-chart', 'figure'),
    [Input('site-dropdown', 'value'),
     Input('payload-slider', 'value')]
)
def update_scatter_chart(entered_site, payload_range):
    low, high = payload_range
    filtered_df = spacex_df[(spacex_df['Payload Mass (kg)'] >= low) & 
                           (spacex_df['Payload Mass (kg)'] <= high)]
    
    if entered_site != 'ALL':
        filtered_df = filtered_df[filtered_df['Launch Site'] == entered_site]
    
    fig = px.scatter(filtered_df, x='Payload Mass (kg)', y='class', 
                    color='Booster Version Category',
                    title=f'Payload vs. Outcome for {entered_site if entered_site != "ALL" else "All Sites"}',
                    labels={'class': 'Launch Outcome', 'Payload Mass (kg)': 'Payload Mass (kg)'},
                    color_discrete_sequence=px.colors.qualitative.Plotly)
    
    fig.update_yaxes(tickvals=[0, 1], ticktext=['Failure', 'Success'], range=[-0.2, 1.2])
    return fig

# Run the app
if __name__ == '__main__':
    app.run(debug=True)