import streamlit as st
import pandas as pd
from src.summary import summary, daily, ROOT
from src.sandbox import execute_demo, demo_backend

st.set_page_config(page_title="LLM Paper-Trading Agent",layout="wide")
st.title("LLM Paper-Trading Agent")
st.warning("Academic software demonstration. Historical paper results are not evidence of profitability. All interactive instruments are fictional; no brokerage connection or real orders.")
history,agent,memory=st.tabs(["Historical experiments","Offline agent sandbox","Hybrid retrieval"])
with history:
    s=summary()
    st.caption("Reported original assignment results — not results of this independent sandbox.")
    cols=st.columns(4)
    cols[0].metric("Final simulated equity",f"${s['final_equity']:,.2f}")
    cols[1].metric("Paper return",f"{s['return_percent']:+.4f}%")
    cols[2].metric("Iterations",s["iterations"])
    cols[3].metric("Submitted orders",s["orders"])
    frame=pd.DataFrame(daily())
    frame["end_equity"]=frame["end_equity"].astype(float)
    st.subheader("Reported end-of-day equity")
    st.line_chart(frame.set_index("date")[["end_equity"]])
    st.dataframe(frame,hide_index=True)
    bt=pd.read_csv(ROOT/"results/backtests.csv")
    st.subheader("Original 20-day comparison")
    st.bar_chart(bt[bt["experiment"]=="Comparison"].set_index("model")["return_percent"])
    st.caption("The comparison period overlaps the training collection period; no independent test or claim of profitability.")
    st.subheader("Original adapter training loss")
    st.line_chart(pd.read_csv(ROOT/"results/training_loss.csv").set_index("epoch"))
with agent:
    st.write("Exercise structured tool calling, JSON validation and simulated execution against fixed fictional data.")
    choice=st.selectbox("Backend",["Deterministic test fixture (no model)","Qwen base model","Qwen + local LoRA adapter"])
    if choice.startswith("Deterministic"):
        context_mode="model_tool"
    else:
        mode=st.radio("Fixture lookup",["App-prefetched fixtures (recommended)","Model-requested tools (strict test)"])
        context_mode="prefetch" if mode.startswith("App") else "model_tool"
        st.caption("App-prefetched mode supplies both fictional fixtures before generation. Strict mode tests whether the model requests its own tools.")
    use_notes=st.checkbox("Include retrieved technical notes (requires RAG dependencies)")
    if st.button("Run synthetic exercise"):
        try:
            if choice.startswith("Deterministic"):
                backend=demo_backend
            else:
                from src.llm import load_backend
                with st.spinner("Loading local Qwen weights (first use downloads the base model)"):
                    backend=load_backend(choice=="Qwen + local LoRA adapter")
            notes=[]
            if use_notes:
                from src.retrieval import search
                notes=[m["text"] for m in search("JSON response validation and simulated execution constraints")]
            with st.spinner("Running sandbox"):
                result=execute_demo(backend,notes=notes,context_mode=context_mode)
            st.subheader(result["status"])
            if result["status"]=="Safe no-action fallback":
                st.info("The model exhausted its validation attempts. No simulated position changed.")
            elif result["status"]=="No change":
                st.info("The model returned a valid hold decision.")
            left,right=st.columns(2)
            left.json(result["before"])
            right.json(result["after"])
            st.subheader("Execution trace")
            st.json(result["trace"])
        except Exception as exc:
            st.error(f"Demo failed: {exc}")
with memory:
    st.write("Search independent technical notes using a 30% BM25 and 70% semantic score. This is not the original reflection corpus.")
    topic=st.selectbox("Technical query",["Handling malformed JSON","Preventing invalid orders","Avoiding evaluation leakage","How hybrid retrieval works","LoRA checkpoint verification"])
    if st.button("Retrieve notes"):
        try:
            from src.retrieval import search
            for hit in search(topic):
                st.markdown(f"**{hit['id']}** — {hit['text']}")
                st.caption(f"Hybrid {hit['hybrid_score']:.3f} | BM25 {hit['bm25_normalized']:.3f} | Semantic {hit['semantic_scaled']:.3f}")
        except Exception as exc:
            st.error(f"Retrieval unavailable: {exc}. Install requirements-rag.txt.")
