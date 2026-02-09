import streamlit as st
import pandas as pd

# ================= PAGE CONFIG =================
st.set_page_config(page_title="CricketMatchAI", layout="centered")

# ================= SIDEBAR =================
st.sidebar.header("⚙️ Settings")
run_weight = st.sidebar.slider("Runs weight", 0.5, 2.0, 1.0, 0.1)
wicket_weight = st.sidebar.slider("Wickets weight", 10, 40, 25, 5)
catch_weight = st.sidebar.slider("Catches weight", 5, 20, 10, 5)

# ================= TITLE =================
st.title("🏏 Cricket Match Performance Analyzer (AI)")

# ================= FILE UPLOADER =================
uploaded_file = st.file_uploader(
    "Upload match CSV file",
    type=["csv"],
    key="match_csv"
)

# ================= MULTI MATCH TOGGLE =================
multi_mode = st.checkbox("📊 Multi-Match Consistency Mode")

# ================= MAIN LOGIC =================
if uploaded_file is not None:
    data = pd.read_csv(uploaded_file)

    required_cols = {"Player", "Runs", "Wickets", "Catches"}
    if not required_cols.issubset(data.columns):
        st.error("CSV must contain columns: Player, Runs, Wickets, Catches")
    else:
        # -------- PERFORMANCE SCORE --------
        data["PerformanceScore"] = (
            data["Runs"] * run_weight
            + data["Wickets"] * wicket_weight
            + data["Catches"] * catch_weight
        )

        # -------- FORM LABEL --------
        def predict_form(score):
            if score >= 60:
                return "🟢 Good"
            elif score >= 30:
                return "🟡 Average"
            else:
                return "🔴 Poor"

        data["Form"] = data["PerformanceScore"].apply(predict_form)

        # -------- SORT --------
        data = data.sort_values(by="PerformanceScore", ascending=False)

        # ================= DISPLAY SINGLE MATCH =================
        st.subheader("📊 Match Analysis")
        st.dataframe(
            data[["Player", "Runs", "Wickets", "Catches", "PerformanceScore", "Form"]],
            use_container_width=True
        )

        st.success(f"🏆 Player of the Match: {data.iloc[0]['Player']}")

        st.subheader("📈 Performance Graph")
        st.bar_chart(
            data.set_index("Player")["PerformanceScore"]
        )

        # ================= MULTI MATCH CONSISTENCY =================
        if multi_mode and "Match" in data.columns:
            st.subheader("📊 Consistency Analysis")

            consistency = (
                data.groupby("Player")["PerformanceScore"]
                .agg(["mean", "std", "count"])
                .reset_index()
            )

            consistency["ConsistencyScore"] = (
                consistency["mean"] / (consistency["std"] + 1)
            )

            consistency = consistency.sort_values(
                by="ConsistencyScore", ascending=False
            )

            st.dataframe(
                consistency[["Player", "ConsistencyScore", "count"]],
                use_container_width=True
            )

            st.subheader("📈 Form Trend")

            trend = (
                data.sort_values("Match")
                .groupby("Player")["PerformanceScore"]
                .apply(lambda x: x.iloc[-1] - x.iloc[0])
                .reset_index(name="Trend")
            )

            def trend_label(val):
                if val > 5:
                    return "⬆ Improving"
                elif val < -5:
                    return "⬇ Declining"
                else:
                    return "➡ Stable"

            trend["FormTrend"] = trend["Trend"].apply(trend_label)

            st.dataframe(
                trend[["Player", "FormTrend"]],
                use_container_width=True
            )

        st.markdown("---")
        st.caption("Built with ❤️ using Python & Streamlit")
