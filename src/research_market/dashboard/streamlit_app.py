import streamlit as st
import json
import os
from pathlib import Path
from src.research_market.dashboard.report_loader import load_market_research_report
from pydantic import ValidationError

st.set_page_config(page_title="Market Research Review", layout="wide")

st.title("📊 Market Research Bot - Reviewer Dashboard")
st.markdown("**Phase 3 MVP - Read Only**")

uploaded_file = st.file_uploader("Upload MarketResearchReport JSON", type=["json"])

def highlight_status(text: str) -> str:
    """Helper to color-code critical status flags"""
    if not text:
        return ""
    if "NO_TRADE" in text or "BLOCKED" in text or "VETO" in text:
        return f"🛑 **{text}**"
    if "REDUCE_SIZE" in text:
        return f"🛡️ **{text}**"
    if "WAIT" in text:
        return f"⏳ **{text}**"
    return text

if uploaded_file is not None:
    temp_path = "temp_report.json"
    try:
        # Save uploaded file temporarily to use our secure loader
        with open(temp_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
            
        report = load_market_research_report(temp_path)
        st.success("✅ Report loaded and validated successfully.")
        
        st.header("1. Macro Context")
        col1, col2, col3 = st.columns(3)
        col1.metric("Session", report.session)
        col2.metric("Timestamp", report.timestamp)
        col3.markdown(f"**Risk Level:** {highlight_status(report.macro_context.risk_level.value)}")
        
        st.markdown(f"**Summary:** {report.macro_context.summary}")
        
        # Draw table for bias
        st.subheader("Macro Bias")
        macro_col1, macro_col2, macro_col3, macro_col4, macro_col5 = st.columns(5)
        macro_col1.metric("Regime", report.macro_context.macro_regime)
        macro_col2.metric("DXY", report.macro_context.dxy_bias.value)
        macro_col3.metric("US10Y", report.macro_context.us10y_bias.value)
        macro_col4.metric("Gold", report.macro_context.gold_macro_bias.value)
        macro_col5.metric("BTC", report.macro_context.btc_macro_bias.value)
        
        st.divider()
        
        st.header("2. Symbol Decisions")
        
        for dec in report.decisions:
            with st.expander(f"Symbol: {dec.symbol} | Final Bias: {dec.final_bias.value} | Score: {dec.confidence_score}", expanded=True):
                c1, c2, c3, c4 = st.columns(4)
                c1.markdown(f"**Macro Bias:** {dec.macro_bias.value}")
                c2.markdown(f"**W1 Bias:** {dec.w1_bias.value}")
                c3.markdown(f"**D1 Bias:** {dec.d1_bias.value}")
                c4.markdown(f"**H1 Regime:** {dec.h1_regime.value}")
                
                st.markdown("### Permissions & Action")
                a1, a2, a3 = st.columns(3)
                a1.markdown(f"**Bot V9 Permission:** {highlight_status(dec.bot_v9_permission.value)}")
                a2.markdown(f"**Final Decision:** {highlight_status(dec.final_decision.value)}")
                a3.markdown(f"**Risk Mode:** {highlight_status(dec.risk_mode.value)}")
                
                if dec.no_trade_if:
                    st.error(f"**No Trade If / Reasons:** {', '.join([highlight_status(r.value) for r in dec.no_trade_if])}")
                    
        with st.expander("Show Raw JSON"):
            raw_data = json.loads(uploaded_file.getvalue().decode("utf-8"))
            st.json(raw_data)
            
    except ValidationError as e:
        st.error("❌ Pydantic Validation Error: The uploaded JSON does not match the strict MarketResearchReport schema.")
        st.code(str(e))
    except ValueError as e:
        st.error(f"❌ Value Error: {str(e)}")
    except Exception as e:
        st.error(f"❌ Error loading report: {str(e)}")
    finally:
        # Cleanup
        if os.path.exists(temp_path):
            os.remove(temp_path)
else:
    st.info("Please upload a JSON file to review.")
