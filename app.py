import streamlit as st
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
st.set_page_config(page_title="Bangladesh EV Research", layout="wide")
st.title("Bangladesh EV Adoption and Impact Dashboard")
st.warning("Assumption notice: Bangladesh EV sales forecasts are scenario projections. No Bangladesh EV sales target was supplied.")

forecast = pd.read_csv(ROOT / "results" / "forecasts" / "ev_sales_forecasts_2027_2040.csv")
fleet = pd.read_csv(ROOT / "results" / "forecasts" / "active_ev_fleet_2027_2040.csv")
impact = pd.read_csv(ROOT / "results" / "impact_assessment" / "environmental_energy_impact.csv")
evaluation = pd.read_csv(ROOT / "results" / "tables" / "model_evaluation.csv")
segment_path = ROOT / "results" / "tables" / "segment_model_evaluation.csv"
calibration_path = ROOT / "results" / "tables" / "calibration_sensitivity.csv"
sensitivity_path = ROOT / "results" / "tables" / "sensitivity_analysis.csv"
sensitivity_path_mc = ROOT / "results" / "tables" / "monte_carlo_summary.csv"
local_evaluation_path = ROOT / "results" / "tables" / "bangladesh_local_model_evaluation.csv"
survey_summary_path = ROOT / "results" / "tables" / "ev_user_survey_summary.csv"
local_fleet_forecast_path = ROOT / "results" / "forecasts" / "bangladesh_informal_fleet_trend_2027_2040.csv"
formal_history_path = ROOT / "results" / "tables" / "bangladesh_formal_ev_registration_history.csv"
data_quality_path = ROOT / "results" / "tables" / "bangladesh_new_data_quality.csv"
segment_evaluation = pd.read_csv(segment_path) if segment_path.exists() else pd.DataFrame()
calibration_sensitivity = pd.read_csv(calibration_path) if calibration_path.exists() else pd.DataFrame()
sensitivity = pd.read_csv(sensitivity_path) if sensitivity_path.exists() else pd.DataFrame()
monte_carlo = pd.read_csv(sensitivity_path_mc) if sensitivity_path_mc.exists() else pd.DataFrame()
local_evaluation = pd.read_csv(local_evaluation_path) if local_evaluation_path.exists() else pd.DataFrame()
survey_summary = pd.read_csv(survey_summary_path) if survey_summary_path.exists() else pd.DataFrame()
local_fleet_forecast = pd.read_csv(local_fleet_forecast_path) if local_fleet_forecast_path.exists() else pd.DataFrame()
formal_history = pd.read_csv(formal_history_path) if formal_history_path.exists() else pd.DataFrame()
data_quality = pd.read_csv(data_quality_path) if data_quality_path.exists() else pd.DataFrame()

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(["International validation", "EV forecasts", "Active fleet", "Environmental and energy", "Segment/calibration sensitivity", "Bangladesh evidence"])
with tab1:
    st.subheader("Model evaluation")
    st.dataframe(evaluation, use_container_width=True)
with tab2:
    st.subheader("Annual EV sales")
    selected_scenarios = st.multiselect("Scenario", sorted(forecast["scenario"].unique()), default=sorted(forecast["scenario"].unique()))
    selected_categories = st.multiselect("Vehicle category", sorted(forecast["vehicle_category"].unique()), default=sorted(forecast["vehicle_category"].unique()))
    filtered_forecast = forecast[
        forecast["scenario"].isin(selected_scenarios)
        & forecast["vehicle_category"].isin(selected_categories)
    ]
    annual = filtered_forecast.groupby(["scenario", "year"], as_index=False)["annual_ev_sales"].sum()
    st.line_chart(annual.pivot(index="year", columns="scenario", values="annual_ev_sales"))
    st.dataframe(annual, use_container_width=True)
with tab3:
    st.subheader("Projected active EV fleet")
    active_filter = fleet[
        fleet["scenario"].isin(selected_scenarios)
        & fleet["vehicle_category"].isin(selected_categories)
    ]
    active = active_filter.groupby(["scenario", "year"], as_index=False)["active_ev_fleet"].sum()
    st.line_chart(active.pivot(index="year", columns="scenario", values="active_ev_fleet"))
with tab4:
    st.subheader("Operational electricity and CO2 impact")
    impact_filter = impact[
        impact["scenario"].isin(selected_scenarios)
        & impact["vehicle_category"].isin(selected_categories)
    ]
    annual_impact = impact_filter.groupby(["scenario", "year"], as_index=False)[
        ["ev_electricity_demand_kwh", "operational_co2_tco2e",
         "avoided_ice_co2_tco2e", "net_operational_co2_change_tco2e"]
    ].sum()
    st.line_chart(annual_impact.pivot(index="year", columns="scenario", values="ev_electricity_demand_kwh"))
    st.dataframe(annual_impact, use_container_width=True)
    survey_impact = impact_filter[impact_filter["survey_sample_n"] > 0]
    if not survey_impact.empty:
        st.subheader("Survey-profile impact sensitivity")
        st.caption("Matched vehicle categories only; respondent sample medians are not national population estimates.")
        survey_annual = survey_impact.groupby(["scenario", "year"], as_index=False)[
            ["ev_electricity_demand_kwh", "survey_adjusted_ev_electricity_demand_kwh",
             "survey_adjusted_operational_co2_tco2e", "survey_adjusted_avoided_ice_co2_tco2e",
             "survey_reported_running_cost_saving_bdt",
             "survey_reported_annual_maintenance_saving_bdt"]
        ].sum()
        st.line_chart(
            survey_annual.pivot(index="year", columns="scenario",
                                values="survey_adjusted_ev_electricity_demand_kwh")
        )
        st.dataframe(survey_annual, use_container_width=True)
with tab5:
    st.subheader("International segment benchmarks")
    if not segment_evaluation.empty:
        st.dataframe(segment_evaluation, use_container_width=True)
    st.subheader("Bangladesh calibration sensitivity")
    if not calibration_sensitivity.empty:
        st.dataframe(calibration_sensitivity, use_container_width=True)
    st.subheader("Scenario and impact sensitivity")
    if not sensitivity.empty:
        st.dataframe(sensitivity, use_container_width=True)
    st.subheader("Monte Carlo assumption distributions")
    if not monte_carlo.empty:
        st.dataframe(monte_carlo, use_container_width=True)
with tab6:
    st.subheader("Bangladesh-local evidence")
    st.warning(
        "Only five formal registration years are reported. The 15-year informal series is an "
        "active-fleet estimate, not sales. The local trend is exploratory and does not replace "
        "the eight-category scenario forecast."
    )
    if not data_quality.empty:
        st.dataframe(data_quality, use_container_width=True)
    if not local_fleet_forecast.empty:
        st.subheader("Informal active-fleet trend extrapolations")
        st.line_chart(
            local_fleet_forecast.pivot(
                index="year", columns="model", values="predicted_informal_active_fleet"
            )
        )
        st.dataframe(local_fleet_forecast, use_container_width=True)
    if not local_evaluation.empty:
        st.subheader("Chronological local trend evaluation")
        st.dataframe(local_evaluation, use_container_width=True)
    if not formal_history.empty:
        st.subheader("Reported formal EV registrations")
        st.dataframe(formal_history, use_container_width=True)
    if not survey_summary.empty:
        st.subheader("EV user survey summary")
        st.caption("Aggregated respondent results only; IDs and free-text feedback are not displayed.")
        st.dataframe(survey_summary, use_container_width=True)
