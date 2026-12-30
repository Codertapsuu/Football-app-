"""File chạy chính: streamlit run app.py"""
import streamlit as st

from ui import data_tab, search_tab, compare_tab, similar_tab, price_tab

st.set_page_config(page_title="Phân tích cầu thủ", layout="wide")
st.title("Phân tích và so sánh cầu thủ bóng đá")

tabs = st.tabs(['Tổng quan', 'Tìm kiếm', 'So sánh', 'Cầu thủ tương tự', 'Dự đoán giá'])
modules = [data_tab, search_tab, compare_tab, similar_tab, price_tab]
for tab, module in zip(tabs, modules):
    with tab:
        module.render()
