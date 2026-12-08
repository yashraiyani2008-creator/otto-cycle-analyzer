import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(page_title="Otto Cycle Live Analyzer", page_icon="⚙️", layout="wide")
st.title("⚙️ Air-Standard Otto Cycle Analyzer")
st.caption("Interactive ET Mini Project | Change inputs to update calculations and graphs")
st.info("Ideal air-standard model with constant specific heats. This is an educational model, not a real-engine prediction.")

with st.sidebar:
    st.header("Input parameters")
    gamma=st.number_input("Specific heat ratio γ",1.01,1.67,1.40,0.01)
    R=st.number_input("Gas constant R (kJ/kg·K)",0.05,1.0,0.287,0.001,format="%.3f")
    T1=st.number_input("Initial temperature T1 (K)",150.0,1000.0,300.0,10.0)
    P1=st.number_input("Initial pressure P1 (kPa)",10.0,2000.0,100.0,10.0)
    qin=st.number_input("Heat supplied qin (kJ/kg)",50.0,3000.0,1000.0,50.0)
    st.divider()
    st.subheader("Compression ratio range")
    rmin=st.number_input("Minimum ratio",2.0,20.0,6.0,1.0)
    rmax=st.number_input("Maximum ratio",3.0,30.0,14.0,1.0)
    step=st.number_input("Interval",0.1,5.0,1.0,0.1)
    selected_r=st.number_input("Selected ratio for details",2.0,30.0,10.0,0.5)

if rmax<=rmin:
    st.error("Maximum ratio must be greater than minimum ratio."); st.stop()
cv=R/(gamma-1)
if cv<=0:
    st.error("Invalid air properties."); st.stop()

def calc(r):
    T2=T1*r**(gamma-1)
    T3=T2+qin/cv
    T4=T3/r**(gamma-1)
    eta=100*(1-1/r**(gamma-1))
    qout=cv*(T4-T1)
    wnet=qin-qout
    v1=R*T1/P1
    v2=v1/r
    mep=wnet/(v1-v2)
    return {"Compression ratio":r,"T1 (K)":T1,"T2 (K)":T2,"T3 (K)":T3,"T4 (K)":T4,
            "Thermal efficiency (%)":eta,"Heat supplied (kJ/kg)":qin,
            "Heat rejected (kJ/kg)":qout,"Net work (kJ/kg)":wnet,
            "MEP (kPa)":mep,"v1 (m³/kg)":v1,"v2 (m³/kg)":v2}

ratios=np.arange(rmin,rmax+step*0.5,step)
if len(ratios)>200:
    st.error("Too many ratios; increase the interval."); st.stop()
df=pd.DataFrame([calc(float(r)) for r in ratios])
s=calc(float(selected_r))
a,b,c,d=st.columns(4)
a.metric("Compression ratio",f"{selected_r:.2f}:1")
b.metric("Thermal efficiency",f"{s['Thermal efficiency (%)']:.2f}%")
c.metric("MEP",f"{s['MEP (kPa)']:.2f} kPa")
d.metric("Net work",f"{s['Net work (kJ/kg)']:.2f} kJ/kg")

left,right=st.columns(2)
with left:
    st.subheader("Thermal efficiency vs compression ratio")
    fig,ax=plt.subplots()
    ax.plot(df["Compression ratio"],df["Thermal efficiency (%)"],marker="o")
    ax.scatter([selected_r],[s["Thermal efficiency (%)"]],marker="*",s=160)
    ax.set_xlabel("Compression ratio"); ax.set_ylabel("Thermal efficiency (%)"); ax.grid(True,alpha=.3)
    st.pyplot(fig); plt.close(fig)
with right:
    st.subheader("MEP vs compression ratio")
    fig,ax=plt.subplots()
    ax.plot(df["Compression ratio"],df["MEP (kPa)"],marker="s")
    ax.scatter([selected_r],[s["MEP (kPa)"]],marker="*",s=160)
    ax.set_xlabel("Compression ratio"); ax.set_ylabel("MEP (kPa)"); ax.grid(True,alpha=.3)
    st.pyplot(fig); plt.close(fig)

st.subheader("State temperatures at selected ratio")
st.dataframe(pd.DataFrame({"State":["1","2","3","4"],"Temperature (K)":[T1,s["T2 (K)"],s["T3 (K)"],s["T4 (K)"]]}),hide_index=True,use_container_width=True)
st.subheader("Results for all compression ratios")
cols=["Compression ratio","Thermal efficiency (%)","Heat rejected (kJ/kg)","Net work (kJ/kg)","MEP (kPa)","T2 (K)","T3 (K)","T4 (K)"]
st.dataframe(df[cols].round(3),hide_index=True,use_container_width=True)
st.download_button("Download results as CSV",df.to_csv(index=False).encode(), "otto_cycle_live_results.csv","text/csv")
with st.expander("Equations used"):
    st.latex(r"c_v=\\frac{R}{\\gamma-1}")
    st.latex(r"T_2=T_1r^{\\gamma-1},\\quad T_3=T_2+\\frac{q_{in}}{c_v}")
    st.latex(r"T_4=\\frac{T_3}{r^{\\gamma-1}},\\quad \\eta_{th}=1-\\frac{1}{r^{\\gamma-1}}")
    st.latex(r"q_{out}=c_v(T_4-T_1),\\quad W_{net}=q_{in}-q_{out}")
    st.latex(r"MEP=\\frac{W_{net}}{v_1-v_2}")
st.caption("Unit note: kJ/m³ is numerically equal to kPa. Idealized model; real engines have additional losses and variable specific heats.")
