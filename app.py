import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
import numpy as np

# Set page config
st.set_page_config(
    page_title="COVID-19 Dashboard",
    page_icon="🦠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load data
@st.cache_data
def load_data():
    df = pd.read_csv('data/full/covid_full.csv/covid_processed.csv')
    df['date'] = pd.to_datetime(df['date'])
    return df

df = load_data()

# Title
st.title("🦠 COVID-19 Global Dashboard")
st.markdown("Interactive visualization of the COVID-19 epidemic across 150 countries")

# Sidebar filters
st.sidebar.header("Filters")

# Country filter
countries = sorted(df['country'].unique())
selected_countries = st.sidebar.multiselect(
    "Select Countries",
    countries,
    default=['United States', 'United Kingdom', 'India'] if 'United States' in countries else countries[:3]
)

# Date range filter
date_min = df['date'].min().to_pydatetime()
date_max = df['date'].max().to_pydatetime()
date_range = st.sidebar.slider(
    "Select Date Range",
    min_value=date_min,
    max_value=date_max,
    value=(date_min, date_max),
    step=pd.Timedelta(days=1)
)

# Filter data
filtered_df = df[
    (df['country'].isin(selected_countries)) &
    (df['date'] >= date_range[0]) &
    (df['date'] <= date_range[1])
].copy()

# Key metrics row
st.markdown("## 📊 Key Metrics")
col1, col2, col3, col4 = st.columns(4)

with col1:
    total_cases = filtered_df['cumulative_cases'].sum()
    st.metric("Total Cases", f"{total_cases:,.0f}")

with col2:
    total_deaths = filtered_df['cumulative_deaths'].sum()
    st.metric("Total Deaths", f"{total_deaths:,.0f}")

with col3:
    avg_vax_rate = filtered_df['vaccination_rate_pct'].mean()
    st.metric("Avg Vaccination Rate", f"{avg_vax_rate:.1f}%")

with col4:
    avg_cfr = filtered_df['case_fatality_rate_pct'].mean()
    st.metric("Avg Case Fatality Rate", f"{avg_cfr:.2f}%")

# Charts
st.markdown("## 📈 Trends Over Time")
chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    st.markdown("### New Cases Trend")
    cases_by_date = filtered_df.groupby('date')['new_cases'].sum().reset_index()
    fig_cases = px.line(cases_by_date, x='date', y='new_cases',
                        labels={'new_cases': 'New Cases', 'date': 'Date'},
                        color_discrete_sequence=['#1f77b4'])
    fig_cases.update_layout(hovermode='x unified', height=400)
    st.plotly_chart(fig_cases, use_container_width=True)

with chart_col2:
    st.markdown("### New Deaths Trend")
    deaths_by_date = filtered_df.groupby('date')['new_deaths'].sum().reset_index()
    fig_deaths = px.line(deaths_by_date, x='date', y='new_deaths',
                         labels={'new_deaths': 'New Deaths', 'date': 'Date'},
                         color_discrete_sequence=['#d62728'])
    fig_deaths.update_layout(hovermode='x unified', height=400)
    st.plotly_chart(fig_deaths, use_container_width=True)

# Country comparison
st.markdown("## 🌍 Comparison by Country")
country_stats = filtered_df.groupby('country').agg({
    'cumulative_cases': 'max',
    'cumulative_deaths': 'max',
    'cases_per_million': 'mean',
    'deaths_per_million': 'mean'
}).reset_index().sort_values('cumulative_cases', ascending=False)

comp_col1, comp_col2 = st.columns(2)

with comp_col1:
    st.markdown("### Cases per Million by Country")
    fig_cases_pm = px.bar(country_stats, x='country', y='cases_per_million',
                          color='cases_per_million',
                          color_continuous_scale='Blues',
                          labels={'cases_per_million': 'Cases/Million', 'country': 'Country'})
    fig_cases_pm.update_layout(height=400, xaxis_tickangle=-45)
    st.plotly_chart(fig_cases_pm, use_container_width=True)

with comp_col2:
    st.markdown("### Deaths per Million by Country")
    fig_deaths_pm = px.bar(country_stats, x='country', y='deaths_per_million',
                           color='deaths_per_million',
                           color_continuous_scale='Reds',
                           labels={'deaths_per_million': 'Deaths/Million', 'country': 'Country'})
    fig_deaths_pm.update_layout(height=400, xaxis_tickangle=-45)
    st.plotly_chart(fig_deaths_pm, use_container_width=True)

# Vaccination and policy analysis
st.markdown("## 💉 Vaccination & Policy Analysis")
vax_col1, vax_col2 = st.columns(2)

with vax_col1:
    st.markdown("### Vaccination Rate Over Time")
    vax_by_date = filtered_df.groupby('date')['vaccination_rate_pct'].mean().reset_index()
    fig_vax = px.line(vax_by_date, x='date', y='vaccination_rate_pct',
                      labels={'vaccination_rate_pct': 'Vaccination Rate (%)', 'date': 'Date'},
                      color_discrete_sequence=['#2ca02c'])
    fig_vax.update_layout(hovermode='x unified', height=400)
    st.plotly_chart(fig_vax, use_container_width=True)

with vax_col2:
    st.markdown("### Policy vs Mobility Index")
    policy_mobility = filtered_df.groupby('date').agg({
        'policy_index': 'mean',
        'mobility_index': 'mean'
    }).reset_index()
    fig_pm = go.Figure()
    fig_pm.add_trace(go.Scatter(x=policy_mobility['date'], y=policy_mobility['policy_index'],
                                name='Policy Index', line=dict(color='#ff7f0e')))
    fig_pm.add_trace(go.Scatter(x=policy_mobility['date'], y=policy_mobility['mobility_index'],
                                name='Mobility Index', line=dict(color='#9467bd')))
    fig_pm.update_layout(hovermode='x unified', height=400, legend=dict(x=0, y=1))
    st.plotly_chart(fig_pm, use_container_width=True)

# Wave analysis
st.markdown("## 🌊 Wave Analysis")
wave_data = filtered_df.groupby('wave_name')['new_cases'].sum().reset_index().sort_values('new_cases', ascending=False)
fig_wave = px.pie(wave_data, values='new_cases', names='wave_name',
                  title='Cases by Wave',
                  color_discrete_sequence=px.colors.qualitative.Set2)
st.plotly_chart(fig_wave, use_container_width=True)

# Data table
st.markdown("## 📋 Data Table")
st.dataframe(
    filtered_df[[
        'country', 'date', 'new_cases', 'cumulative_cases',
        'new_deaths', 'cumulative_deaths', 'vaccination_rate_pct',
        'policy_index', 'mobility_index'
    ]].sort_values('date', ascending=False).head(100),
    use_container_width=True,
    height=400
)

st.markdown("---")
st.markdown("**Dataset**: 150 countries | 1400+ days | 210,000 records")
st.markdown("**Last Updated**: " + str(df['date'].max().date()))
