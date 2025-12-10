"""
Page 1: Executive Overview
Key KPIs, Revenue Trends, and Channel Performance
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import sys
sys.path.append('..')
from utils.data_loader import load_campaign_performance, load_customer_data
from utils.charts import format_currency, format_number, line_chart, horizontal_bar_chart

st.set_page_config(page_title="Executive Overview", page_icon="📈", layout="wide")

st.title("📈 Executive Overview")
st.markdown("Key performance indicators and high-level metrics for NovaMart marketing operations")

# Load data
df_campaign = load_campaign_performance()
df_customers = load_customer_data()

# Sidebar filters
st.sidebar.header("Filters")
year_filter = st.sidebar.selectbox("Select Year", options=['All', 2023, 2024], index=0)

if year_filter != 'All':
    df_filtered = df_campaign[df_campaign['year'] == year_filter]
else:
    df_filtered = df_campaign.copy()

# KPI Cards
st.markdown("### 🎯 Key Performance Indicators")
col1, col2, col3, col4 = st.columns(4)

total_revenue = df_filtered['revenue'].sum()
total_conversions = df_filtered['conversions'].sum()
avg_roas = df_filtered['revenue'].sum() / df_filtered['spend'].sum()
total_customers = len(df_customers)

with col1:
    st.metric(
        label="Total Revenue",
        value=format_currency(total_revenue),
        delta=f"{((df_filtered[df_filtered['year']==2024]['revenue'].sum() / df_filtered[df_filtered['year']==2023]['revenue'].sum()) - 1) * 100:.1f}% YoY" if year_filter == 'All' else None
    )

with col2:
    st.metric(
        label="Total Conversions",
        value=format_number(total_conversions),
        delta=f"{format_number(total_conversions / len(df_filtered) * 365)} annual rate"
    )

with col3:
    st.metric(
        label="Overall ROAS",
        value=f"{avg_roas:.2f}x",
        help="Return on Ad Spend"
    )

with col4:
    st.metric(
        label="Customer Base",
        value=format_number(total_customers),
        delta=f"{(df_customers['is_churned']==0).sum()} active"
    )

st.markdown("---")

# Row 2: Revenue Trend and Channel Performance
col1, col2 = st.columns([3, 2])

with col1:
    st.markdown("### 📊 Revenue Trend Over Time")
    
    # Aggregation toggle
    agg_level = st.radio("Aggregation", ['Daily', 'Weekly', 'Monthly'], horizontal=True, key='trend_agg')
    
    if agg_level == 'Daily':
        trend_df = df_filtered.groupby('date').agg({'revenue': 'sum'}).reset_index()
    elif agg_level == 'Weekly':
        trend_df = df_filtered.groupby(pd.Grouper(key='date', freq='W')).agg({'revenue': 'sum'}).reset_index()
    else:
        trend_df = df_filtered.groupby(pd.Grouper(key='date', freq='M')).agg({'revenue': 'sum'}).reset_index()
    
    fig = px.line(trend_df, x='date', y='revenue', 
                  title=f'{agg_level} Revenue Trend',
                  labels={'revenue': 'Revenue (₹)', 'date': 'Date'})
    fig.update_traces(line_color='#1f77b4', line_width=2)
    fig.add_scatter(x=trend_df['date'], y=trend_df['revenue'].rolling(7).mean(),
                    mode='lines', name='7-period MA', line=dict(dash='dash', color='orange'))
    fig.update_layout(height=400, margin=dict(l=20, r=20, t=40, b=20))
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.markdown("### 📊 Channel Performance")
    
    metric_select = st.selectbox("Select Metric", ['revenue', 'conversions', 'roas'], 
                                  format_func=lambda x: {'revenue': 'Revenue', 'conversions': 'Conversions', 'roas': 'ROAS'}[x])
    
    if metric_select == 'roas':
        channel_df = df_filtered.groupby('channel').agg({'revenue': 'sum', 'spend': 'sum'}).reset_index()
        channel_df['roas'] = channel_df['revenue'] / channel_df['spend']
        channel_df = channel_df.sort_values('roas', ascending=True)
        fig = px.bar(channel_df, x='roas', y='channel', orientation='h',
                     title='ROAS by Channel', color='roas', color_continuous_scale='Blues')
    else:
        channel_df = df_filtered.groupby('channel').agg({metric_select: 'sum'}).reset_index()
        channel_df = channel_df.sort_values(metric_select, ascending=True)
        fig = px.bar(channel_df, x=metric_select, y='channel', orientation='h',
                     title=f'{metric_select.title()} by Channel', color=metric_select, color_continuous_scale='Blues')
    
    fig.update_layout(height=400, margin=dict(l=20, r=20, t=40, b=20), showlegend=False)
    st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# Row 3: Regional Performance and Campaign Type Breakdown
col1, col2 = st.columns(2)

with col1:
    st.markdown("### 🗺️ Regional Revenue Distribution")
    region_df = df_filtered.groupby('region').agg({'revenue': 'sum', 'conversions': 'sum'}).reset_index()
    region_df = region_df.sort_values('revenue', ascending=False)
    
    fig = px.pie(region_df, values='revenue', names='region', 
                 title='Revenue Share by Region',
                 color_discrete_sequence=px.colors.qualitative.Set2)
    fig.update_traces(textposition='inside', textinfo='percent+label')
    fig.update_layout(height=400, margin=dict(l=20, r=20, t=40, b=20))
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.markdown("### 🎯 Campaign Type Performance")
    campaign_type_df = df_filtered.groupby('campaign_type').agg({
        'revenue': 'sum', 'spend': 'sum', 'conversions': 'sum'
    }).reset_index()
    campaign_type_df['roas'] = campaign_type_df['revenue'] / campaign_type_df['spend']
    
    fig = px.bar(campaign_type_df, x='campaign_type', y=['revenue', 'spend'],
                 title='Revenue vs Spend by Campaign Type',
                 barmode='group', color_discrete_sequence=['#1f77b4', '#ff7f0e'])
    fig.update_layout(height=400, margin=dict(l=20, r=20, t=40, b=20),
                      xaxis_title='Campaign Type', yaxis_title='Amount (₹)')
    st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# Row 4: Quick Stats Table
st.markdown("### 📋 Channel Performance Summary")
summary_df = df_filtered.groupby('channel').agg({
    'impressions': 'sum',
    'clicks': 'sum',
    'conversions': 'sum',
    'spend': 'sum',
    'revenue': 'sum'
}).reset_index()

summary_df['CTR'] = (summary_df['clicks'] / summary_df['impressions'] * 100).round(2)
summary_df['CVR'] = (summary_df['conversions'] / summary_df['clicks'] * 100).round(2)
summary_df['ROAS'] = (summary_df['revenue'] / summary_df['spend']).round(2)
summary_df['CPA'] = (summary_df['spend'] / summary_df['conversions']).round(2)

# Format for display
summary_display = summary_df.copy()
summary_display['spend'] = summary_display['spend'].apply(lambda x: f"₹{x:,.0f}")
summary_display['revenue'] = summary_display['revenue'].apply(lambda x: f"₹{x:,.0f}")
summary_display['impressions'] = summary_display['impressions'].apply(lambda x: f"{x:,.0f}")
summary_display['clicks'] = summary_display['clicks'].apply(lambda x: f"{x:,.0f}")
summary_display['conversions'] = summary_display['conversions'].apply(lambda x: f"{x:,.0f}")
summary_display['CTR'] = summary_display['CTR'].apply(lambda x: f"{x}%")
summary_display['CVR'] = summary_display['CVR'].apply(lambda x: f"{x}%")
summary_display['ROAS'] = summary_display['ROAS'].apply(lambda x: f"{x}x")
summary_display['CPA'] = summary_display['CPA'].apply(lambda x: f"₹{x:,.0f}")

summary_display.columns = ['Channel', 'Impressions', 'Clicks', 'Conversions', 'Spend', 'Revenue', 'CTR', 'CVR', 'ROAS', 'CPA']
st.dataframe(summary_display.sort_values('Revenue', ascending=False), use_container_width=True, hide_index=True)

# Insights
st.markdown("---")
st.markdown("### 💡 Key Insights")
col1, col2 = st.columns(2)

with col1:
    st.success(f"""
    **Top Performing Channel:** {summary_df.loc[summary_df['revenue'].idxmax(), 'channel']} 
    with ₹{summary_df['revenue'].max():,.0f} revenue
    """)
    
with col2:
    best_roas_channel = summary_df.loc[summary_df['ROAS'].idxmax(), 'channel']
    best_roas = summary_df['ROAS'].max()
    st.info(f"""
    **Best ROAS:** {best_roas_channel} at {best_roas}x return on ad spend
    """)
