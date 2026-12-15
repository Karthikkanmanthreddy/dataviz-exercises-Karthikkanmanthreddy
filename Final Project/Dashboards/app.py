import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path


# Page configuration
st.set_page_config(
    page_title="Powering the Future",
    page_icon="⚡",
    layout="wide"
)

# Dashboard title
st.title("⚡ Powering the Future")
st.subheader("A Data-Driven Analysis of Europe's Renewable Energy Transition")

st.markdown("""
Explore Europe's electricity generation, renewable energy growth,
country-level performance and carbon emissions from 2015 to 2025.
""")
# Load dataset
@st.cache_data
def load_data():
    BASE_DIR = Path(__file__).resolve().parent.parent

    data = pd.read_csv(
        BASE_DIR / "Dataset" / "ember_electricity_data.csv"
    )

    data["Date"] = pd.to_datetime(data["Date"])
    data["Year"] = data["Date"].dt.year

    return data


df = load_data()

st.write("Dataset dimensions:", df.shape)

available_years = sorted(
    df["Year"].dropna().astype(int).unique().tolist()
)

st.write("Available years:", available_years)

st.write("Dataset preview:")
st.dataframe(df.head())
st.sidebar.header("Dashboard Filters")

selected_years = st.sidebar.slider(
    "Select Year Range",
    min_value=2015,
    max_value=2025,
    value=(2015, 2025)
)

filtered_df = df[
    (df["Year"] >= selected_years[0]) &
    (df["Year"] <= selected_years[1])
]

st.write("Filtered dataset:", filtered_df.shape)
# Filter European country-level data
europe_df = filtered_df[
    (filtered_df["Continent"] == "Europe") &
    (filtered_df["Area type"] == "Country or economy")
]

# Extract aggregated electricity categories
total_gen = europe_df[
    europe_df["Electricity source"] == "Total generation"
]["Generation (TWh)"].sum()

renewable_gen = europe_df[
    europe_df["Electricity source"] == "Renewables"
]["Generation (TWh)"].sum()

total_emissions = europe_df[
    europe_df["Electricity source"] == "Total generation"
]["Emissions (MtCO2e)"].sum()

renewable_share = (
    (renewable_gen / total_gen) * 100
    if total_gen > 0 else 0
)

# Display KPI cards
st.subheader("European Electricity Transition: Key Indicators")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Generation", f"{total_gen:,.1f} TWh")
col2.metric("Renewable Generation", f"{renewable_gen:,.1f} TWh")
col3.metric("Renewable Share", f"{renewable_share:.1f}%")
col4.metric("Carbon Emissions", f"{total_emissions:,.1f} MtCO₂e")
# Annual electricity generation trends

st.subheader("Annual Electricity Generation Trends")

annual_data = europe_df[
    europe_df["Electricity source"].isin(
        ["Total generation", "Renewables"]
    )
].groupby(
    ["Year", "Electricity source"],
    as_index=False
)["Generation (TWh)"].sum()

fig = px.line(
    annual_data,
    x="Year",
    y="Generation (TWh)",
    color="Electricity source",
    markers=True,
    title="European Electricity Generation: Total vs Renewables"
)

fig.update_layout(
    template="plotly_white",
    xaxis_title="Year",
    yaxis_title="Generation (TWh)",
    legend_title="Electricity Source",
    hovermode="x unified"
)

st.plotly_chart(fig, use_container_width=True)
# Annual carbon emissions trend

st.subheader("Annual Electricity-Related Carbon Emissions")

emissions_data = europe_df[
    europe_df["Electricity source"] == "Total generation"
].groupby(
    "Year",
    as_index=False
)["Emissions (MtCO2e)"].sum()

fig_emissions = px.line(
    emissions_data,
    x="Year",
    y="Emissions (MtCO2e)",
    markers=True,
    title="How Electricity-Related Carbon Emissions Changed Across Europe"
)

fig_emissions.update_traces(
    line=dict(width=3),
    marker=dict(size=8)
)

fig_emissions.update_layout(
    template="plotly_white",
    xaxis_title="Year",
    yaxis_title="Carbon Emissions (MtCO₂e)",
    hovermode="x unified"
)

st.plotly_chart(
    fig_emissions,
    use_container_width=True
)
# Country-level renewable generation

st.subheader("Renewable Electricity Generation by Country")

country_renewables = europe_df[
    europe_df["Electricity source"] == "Renewables"
].groupby(
    "Area",
    as_index=False
)["Generation (TWh)"].sum()

country_renewables = country_renewables.sort_values(
    "Generation (TWh)",
    ascending=False
)

fig_country = px.bar(
    country_renewables,
    x="Generation (TWh)",
    y="Area",
    orientation="h",
    color="Generation (TWh)",
title="Cumulative Renewable Electricity Generation by European Country (2015–2025)",
    color_continuous_scale="Blues"
)

fig_country.update_layout(
    template="plotly_white",
    xaxis_title="Renewable Generation (TWh)",
    yaxis_title="Country",
    yaxis=dict(categoryorder="total ascending")
)

st.plotly_chart(fig_country, use_container_width=True)
st.caption(
    "Values represent cumulative renewable electricity generation "
    "across the selected year range, measured in TWh."
)
# Interactive country comparison

st.subheader("Compare Renewable Electricity Generation by Country")

country_trends = filtered_df[
    (filtered_df["Electricity source"] == "Renewables") &
    (filtered_df["Area type"] == "Country or economy") &
    (filtered_df["Continent"] == "Europe")
].copy()

available_countries = sorted(country_trends["Area"].dropna().unique())

selected_countries = st.multiselect(
    "Select countries to compare:",
    options=available_countries,
    default=available_countries[:5]
)

if selected_countries:

    comparison_data = country_trends[
        country_trends["Area"].isin(selected_countries)
    ]

    annual_comparison = (
        comparison_data
        .groupby(["Year", "Area"], as_index=False)
        ["Generation (TWh)"]
        .sum()
    )

    fig_comparison = px.line(
        annual_comparison,
        x="Year",
        y="Generation (TWh)",
        color="Area",
        markers=True,
        title="Renewable Electricity Generation Trends by Country"
    )

    fig_comparison.update_layout(
        template="plotly_white",
        xaxis_title="Year",
        yaxis_title="Renewable Generation (TWh)",
        legend_title="Country"
    )

    st.plotly_chart(fig_comparison, use_container_width=True)

else:
    st.info("Please select at least one country.")
    # Interactive carbon emissions comparison

st.subheader("Compare Electricity-Related Carbon Emissions by Country")

# Use Total generation records to avoid double-counting emissions
emissions_data = filtered_df[
    (filtered_df["Electricity source"] == "Total generation") &
    (filtered_df["Area type"] == "Country or economy") &
    (filtered_df["Continent"] == "Europe")
].copy()

# Remove records without emissions data
emissions_data = emissions_data.dropna(
    subset=["Emissions (MtCO2e)"]
)

# Get available countries
emission_countries = sorted(
    emissions_data["Area"].dropna().unique()
)

# Country selector
selected_emission_countries = st.multiselect(
    "Select countries for emissions comparison:",
    options=emission_countries,
    default=emission_countries[:5],
    key="emissions_country_selector"
)

if selected_emission_countries:

    selected_emissions = emissions_data[
        emissions_data["Area"].isin(selected_emission_countries)
    ]

    annual_emissions = (
        selected_emissions
        .groupby(["Year", "Area"], as_index=False)
        ["Emissions (MtCO2e)"]
        .sum()
    )

    fig_emissions = px.line(
        annual_emissions,
        x="Year",
        y="Emissions (MtCO2e)",
        color="Area",
        markers=True,
        title="Annual Electricity-Related Carbon Emissions by Country"
    )

    fig_emissions.update_layout(
        template="plotly_white",
        xaxis_title="Year",
        yaxis_title="Carbon Emissions (MtCO2e)",
        legend_title="Country"
    )

    st.plotly_chart(
        fig_emissions,
        use_container_width=True
    )
    st.caption(
    "Key insight: Electricity-related carbon emissions declined "
    "across the selected countries between 2015 and 2025, "
    "although the pace of reduction differs considerably."
)

else:
    st.info("Please select at least one country.")

    # Renewable vs Fossil Fuel Generation
st.header("Renewable vs Fossil Fuel Generation by Country")

st.markdown(
    "Compare renewable and fossil electricity generation "
    "across European countries."
)

energy_sources = filtered_df[
    (filtered_df["Area type"] == "Country or economy") &
    (filtered_df["Continent"] == "Europe") &
    (filtered_df["Electricity source"].isin(["Renewables", "Fossil"])) &
    (filtered_df["Is aggregated source"] == True)
]

energy_comparison = (
    energy_sources.groupby(
        ["Area", "Electricity source"],
        as_index=False
    )["Generation (TWh)"].sum()
)

# Sort countries by combined electricity generation
country_order = (
    energy_comparison.groupby("Area")["Generation (TWh)"]
    .sum()
    .sort_values(ascending=True)
    .index.tolist()
)

fig_energy = px.bar(
    energy_comparison,
    x="Generation (TWh)",
    y="Area",
    color="Electricity source",
    barmode="group",
    orientation="h",
    title="Renewable vs Fossil Electricity Generation Across Europe",
    color_discrete_map={
        "Renewables": "#2E8B57",
        "Fossil": "#E76F51"
    },
    category_orders={"Area": country_order}
)

fig_energy.update_layout(
    template="plotly_white",
    xaxis_title="Electricity Generation (TWh)",
    yaxis_title="European Country",
    legend_title="Energy Source",
    height=850,
    title_x=0.5
)

st.plotly_chart(fig_energy, use_container_width=True)
# Renewable Electricity Share by Country
st.header("Renewable Electricity Share by Country")

st.markdown(
    "Compare the share of total electricity generation supplied "
"by renewable sources across European countries over the selected period."
)

# Filter aggregated renewable generation records
renewable_share_data = filtered_df[
    (filtered_df["Area type"] == "Country or economy") &
    (filtered_df["Continent"] == "Europe") &
    (filtered_df["Electricity source"] == "Renewables") &
    (filtered_df["Is aggregated source"] == True)
].copy()
renewable_by_country = (
    renewable_share_data.groupby("Area")["Generation (TWh)"]
    .sum(min_count=1)
    .rename("Renewable Generation (TWh)")
)

# Total electricity generation
total_generation_data = filtered_df[
    (filtered_df["Area type"] == "Country or economy") &
    (filtered_df["Continent"] == "Europe") &
    (filtered_df["Electricity source"] == "Total generation") &
    (filtered_df["Is aggregated source"] == True)
].copy()

total_by_country = (
    total_generation_data.groupby("Area")["Generation (TWh)"]
    .sum(min_count=1)
    .rename("Total Generation (TWh)")
)

# Combine both datasets
country_renewable_share = pd.concat(
    [renewable_by_country, total_by_country],
    axis=1
).dropna()

# Calculate weighted renewable share
country_renewable_share["Renewable Share (%)"] = (
    country_renewable_share["Renewable Generation (TWh)"] /
    country_renewable_share["Total Generation (TWh)"] * 100
)

country_renewable_share = (
    country_renewable_share
    .reset_index()
    .sort_values("Renewable Share (%)", ascending=True)
)

# Create horizontal bar chart
fig_share = px.bar(
    country_renewable_share,
    x="Renewable Share (%)",
    y="Area",
    orientation="h",
    color="Renewable Share (%)",
    color_continuous_scale="Greens",
    title="Generation-Weighted Renewable Electricity Share by Country"
)

fig_share.update_layout(
    template="plotly_white",
    xaxis_title="Renewable Electricity Share (%)",
    yaxis_title="European Country",
    height=850,
    title_x=0.5
)

st.plotly_chart(fig_share, use_container_width=True)

st.caption(
    "Renewable electricity share is calculated as total renewable "
    "generation divided by total electricity generation over "
    "the selected period."
)
# Renewable Energy Mix by Technology
st.header("Renewable Energy Mix by Technology")

st.markdown(
    "Explore how different renewable energy technologies "
    "contribute to electricity generation across Europe."
)

renewable_mix = filtered_df[
    (filtered_df["Area type"] == "Country or economy") &
    (filtered_df["Continent"] == "Europe") &
    (filtered_df["Is aggregated source"] == False) &
    (filtered_df["Electricity source"].isin([
        "Hydro",
        "Solar",
        "Onshore wind",
        "Offshore wind",
        "Bioenergy",
        "Other renewables"
    ]))
].copy()

# Combine onshore and offshore wind
renewable_mix["Technology"] = renewable_mix[
    "Electricity source"
].replace({
    "Onshore wind": "Wind",
    "Offshore wind": "Wind"
})

# Aggregate generation by year and technology
technology_trend = (
    renewable_mix.groupby(
        ["Year", "Technology"],
        as_index=False
    )["Generation (TWh)"].sum()
)

fig_mix = px.area(
    technology_trend,
    x="Year",
    y="Generation (TWh)",
    color="Technology",
    title="Evolution of Renewable Electricity Generation by Technology",
    color_discrete_sequence=px.colors.qualitative.Safe
)

fig_mix.update_layout(
    template="plotly_white",
    xaxis_title="Year",
    yaxis_title="Electricity Generation (TWh)",
    legend_title="Technology",
    title_x=0.5
)

st.plotly_chart(fig_mix, use_container_width=True)

st.caption(
    "Generation is aggregated across European country-level "
    "records. Onshore and offshore wind are combined into "
    "one category. Aggregated source categories are excluded "
    "to avoid double-counting."
)
# Renewable Generation Growth by Country
st.header("Renewable Generation Growth by Country")

st.markdown(
    "Identify the European countries with the largest increase "
    "in renewable electricity generation between the selected years."
)

growth_data = filtered_df[
    (filtered_df["Area type"] == "Country or economy") &
    (filtered_df["Continent"] == "Europe") &
    (filtered_df["Electricity source"] == "Renewables") &
    (filtered_df["Is aggregated source"] == True)
].copy()

# Aggregate generation by country and year
country_year_generation = (
    growth_data.groupby(["Area", "Year"], as_index=False)
    ["Generation (TWh)"].sum()
)

# Identify the first and last selected years
start_year = selected_years[0]
end_year = selected_years[1]

start_data = country_year_generation[
    country_year_generation["Year"] == start_year
][["Area", "Generation (TWh)"]].rename(
    columns={"Generation (TWh)": "Start Generation"}
)

end_data = country_year_generation[
    country_year_generation["Year"] == end_year
][["Area", "Generation (TWh)"]].rename(
    columns={"Generation (TWh)": "End Generation"}
)

growth_comparison = start_data.merge(
    end_data,
    on="Area",
    how="inner"
)

growth_comparison["Generation Increase"] = (
    growth_comparison["End Generation"] -
    growth_comparison["Start Generation"]
)

growth_comparison = growth_comparison.sort_values(
    "Generation Increase",
    ascending=False
).head(15)

fig_growth = px.bar(
    growth_comparison.sort_values("Generation Increase"),
    x="Generation Increase",
    y="Area",
    orientation="h",
    color="Generation Increase",
    color_continuous_scale="Greens",
    title="Top 15 European Countries by Renewable Generation Growth"
)

fig_growth.update_layout(
    template="plotly_white",
    xaxis_title="Increase in Renewable Generation (TWh)",
    yaxis_title="European Country",
    height=650,
    title_x=0.5
)

st.plotly_chart(fig_growth, use_container_width=True)

st.caption(
    "Growth represents the absolute difference in annual renewable "
    "generation between the selected start and end years. "
    "Countries without observations in both years are excluded."
)
# Renewable Share vs Carbon Intensity
st.header("Renewable Share vs Carbon Intensity")

st.markdown(
    "Explore the relationship between renewable electricity share "
    "and electricity-related carbon intensity across European countries."
)

# Extract renewable share
renewable_data = filtered_df[
    (filtered_df["Area type"] == "Country or economy") &
    (filtered_df["Continent"] == "Europe") &
    (filtered_df["Electricity source"] == "Renewables") &
    (filtered_df["Is aggregated source"] == True)
].copy()

# Extract overall electricity carbon intensity
intensity_data = filtered_df[
    (filtered_df["Area type"] == "Country or economy") &
    (filtered_df["Continent"] == "Europe") &
    (filtered_df["Electricity source"] == "Total generation") &
    (filtered_df["Is aggregated source"] == True)
].copy()

# Calculate average indicators by country
renewable_avg = (
    renewable_data.groupby("Area", as_index=False)
    ["Share of generation (%)"].mean()
)

intensity_avg = (
    intensity_data.groupby("Area", as_index=False)
    ["Emissions intensity (gCO2e/kWh)"].mean()
)

# Combine both indicators
correlation_data = renewable_avg.merge(
    intensity_avg,
    on="Area",
    how="inner"
).dropna()

# Scatter plot
fig_correlation = px.scatter(
    correlation_data,
    x="Share of generation (%)",
    y="Emissions intensity (gCO2e/kWh)",
    hover_name="Area",
    size="Share of generation (%)",
    color="Share of generation (%)",
    color_continuous_scale="Greens",
    trendline="ols",
    title="Renewable Electricity Share vs Carbon Intensity by Country"
)

fig_correlation.update_layout(
    template="plotly_white",
    xaxis_title="Average Renewable Electricity Share (%)",
    yaxis_title="Average Carbon Intensity (gCO2e/kWh)",
    height=600,
    title_x=0.5
)

st.plotly_chart(fig_correlation, use_container_width=True)

st.caption(
    "Each point represents one European country. Renewable share and "
    "carbon intensity are averaged over the selected period."
)
# Top 10 Countries by Renewable Electricity Share

st.header("Top 10 Countries by Renewable Electricity Share")

st.markdown(
    "Identify the European countries with the highest "
    "renewable electricity share in the selected end year."
)

# Get the selected end year
latest_year = selected_years[1]

# Filter renewable electricity records
latest_renewables = filtered_df[
    (filtered_df["Year"] == latest_year) &
    (filtered_df["Area type"] == "Country or economy") &
    (filtered_df["Continent"] == "Europe") &
    (filtered_df["Electricity source"] == "Renewables") &
    (filtered_df["Is aggregated source"] == True)
].copy()

# Calculate average monthly renewable share for each country
country_share = (
    latest_renewables.groupby("Area", as_index=False)
    ["Share of generation (%)"].mean()
)

# Sort and select top 10
top_10_share = country_share.sort_values(
    "Share of generation (%)",
    ascending=False
).head(10)

st.write("Selected end year:", latest_year)
# Create horizontal bar chart

fig_top10_share = px.bar(
    top_10_share.sort_values("Share of generation (%)"),
    x="Share of generation (%)",
    y="Area",
    orientation="h",
    color="Share of generation (%)",
    color_continuous_scale="Greens",
    text_auto=".1f",
    title=f"Top 10 European Countries by Renewable Electricity Share ({latest_year})"
)

fig_top10_share.update_layout(
    template="plotly_white",
    xaxis_title="Renewable Electricity Share (%)",
    yaxis_title="Country",
    height=600,
    title_x=0.5,
    yaxis=dict(categoryorder="total ascending")
)

st.plotly_chart(fig_top10_share, use_container_width=True)

st.caption(
    "Values represent the average monthly renewable electricity share "
    "for each country during the selected end year."
)
# Top 10 Countries by Carbon Emissions Reduction

st.header("Top 10 Countries by Carbon Emissions Reduction")

st.markdown(
    "Identify the European countries that achieved the largest "
    "reductions in electricity-related carbon emissions."
)

# Get selected start and end years
start_year = selected_years[0]
end_year = selected_years[1]

# Filter total-generation emissions records
emissions_data = filtered_df[
    (filtered_df["Area type"] == "Country or economy") &
    (filtered_df["Continent"] == "Europe") &
    (filtered_df["Electricity source"] == "Total generation") &
    (filtered_df["Is aggregated source"] == True)
].copy()

# Calculate annual emissions by country
# Preserve missing values instead of treating them as zero
annual_emissions = (
    emissions_data.groupby(["Area", "Year"])["Emissions (MtCO2e)"]
    .sum(min_count=1)
    .reset_index()
)
# Keep only the selected start and end years
comparison = annual_emissions[
    annual_emissions["Year"].isin([start_year, end_year])
]

# Reshape data to compare both years
emissions_pivot = comparison.pivot(
    index="Area",
    columns="Year",
    values="Emissions (MtCO2e)"
).reset_index()

# Keep countries with data in both years
emissions_pivot = emissions_pivot.dropna(
    subset=[start_year, end_year]
)

# Calculate emissions reduction
emissions_pivot["Emissions Reduction (MtCO2e)"] = (
    emissions_pivot[start_year] - emissions_pivot[end_year]
)

# Select the top 10 countries with the largest reductions
top_10_reduction = (
    emissions_pivot.sort_values(
        "Emissions Reduction (MtCO2e)",
        ascending=False
    )
    .head(10)
)

# Reset table index
top_10_reduction = top_10_reduction.reset_index(drop=True)

st.write(f"Comparison period: {start_year}–{end_year}")

st.dataframe(
    top_10_reduction[
        ["Area", start_year, end_year, "Emissions Reduction (MtCO2e)"]
    ].round(2),
    use_container_width=True
)
# Create horizontal bar chart

fig_emissions_reduction = px.bar(
    top_10_reduction.sort_values(
        "Emissions Reduction (MtCO2e)"
    ),
    x="Emissions Reduction (MtCO2e)",
    y="Area",
    orientation="h",
    color="Emissions Reduction (MtCO2e)",
    color_continuous_scale="Greens",
    text_auto=".2f",
    title=f"Top 10 European Countries by Carbon Emissions Reduction ({start_year}–{end_year})"
)

fig_emissions_reduction.update_layout(
    template="plotly_white",
    xaxis_title="Reduction in Carbon Emissions (MtCO₂e)",
    yaxis_title="Country",
    height=600,
    title_x=0.5,
    yaxis=dict(categoryorder="total ascending")
)

st.plotly_chart(
    fig_emissions_reduction,
    use_container_width=True
)

st.caption(
    "Reduction is calculated as starting-year emissions minus "
    "ending-year emissions. Positive values indicate a reduction; "
    "negative values indicate an increase."
)