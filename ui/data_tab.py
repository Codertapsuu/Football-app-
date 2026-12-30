"""Giao diện tab Tổng quan (TV1)."""
import plotly.express as px
import streamlit as st

from src.data_loader import load_players


@st.cache_data
def get_players():
    return load_players()


def render():
    st.header("Tổng quan")
    try:
        df = get_players()
    except (FileNotFoundError, ValueError) as error:
        st.error(f"Không đọc được dữ liệu: {error}")
        return

    col1, col2, col3 = st.columns(3)
    col1.metric("Số cầu thủ", f"{len(df):,}")
    col2.metric("Tuổi trung bình", f"{df['age'].mean():.1f}")
    col3.metric("Giá trung vị (triệu €)", f"{df['value_eur'].median() / 1e6:.2f}")

    st.plotly_chart(px.histogram(df.dropna(subset=["age"]), x="age",
                                 title="Phân bố tuổi",
                                 labels={"age": "Tuổi"}))

    counts = df["position_group"].value_counts().reset_index()
    st.plotly_chart(px.bar(counts, x="position_group", y="count",
                           title="Số cầu thủ theo vị trí",
                           labels={"position_group": "Vị trí", "count": "Số cầu thủ"}))

    st.subheader("10 cầu thủ giá trị cao nhất")
    top = df.nlargest(10, "value_eur")[["name", "club", "age", "position_group", "value_eur"]]
    st.dataframe(top, hide_index=True)