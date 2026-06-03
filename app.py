import streamlit as st
import data_api__v3__gsheets as api

st.set_page_config(page_title="Minimal QC Form", page_icon="✅")
st.title("Minimal QC Form")

try:
    item = api.get_next_item()
    current_item_id = item["item_id"]

except Exception as e:
    st.error(f"取得題目失敗：{e!r}")
    st.stop()

st.info(f"目前題號：{current_item_id}")

with st.form("qc_form", clear_on_submit=True):
    opt_empty = st.checkbox("a. 空音檔")
    opt_incomplete = st.checkbox("b. 錄音不完全")
    opt_intent_mismatch = st.checkbox("c. 與 metadata 的 intent 不對應")
    opt_weird = st.checkbox("d. 其他怪怪的")
    weird_note = st.text_area("其他理由", disabled=not opt_weird)
    submitted = st.form_submit_button("送出")

if submitted:
    payload = {
    "item_id": current_item_id,
    "opt_empty": opt_empty,
    "opt_incomplete": opt_incomplete,
    "opt_intent_mismatch": opt_intent_mismatch,
    "opt_weird": opt_weird,
    "weird_note": weird_note,
}

    try:
        result = api.submit_result(**payload)
        st.success(f"已送出：題號 {result['item_id']}")
    except Exception as e:
        st.error(f"送出失敗：{e!r}")
