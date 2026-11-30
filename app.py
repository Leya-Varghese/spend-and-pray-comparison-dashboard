import streamlit as st
import plotly.graph_objects as go
from metrics import KPIS, load_metrics, annual_values, fmt, change
from charts import comparison_chart, BEFORE, AFTER

st.set_page_config(page_title="Spend & Pray | Comparison Dashboard",page_icon="🌶️",layout="wide")
st.markdown('''<style>
:root {--navy:#152139; --gold:#d5a316; --ink:#17243c; --cream:#f5f3ee;}
.stApp {background:#f5f3ee; color:#17243c;}
.block-container {max-width:1440px; padding-top:2rem; padding-bottom:2.5rem;}
[data-testid="stHeader"] {background:#f5f3ee;}
[data-testid="stSidebar"] {background:#152139; color:#fff; border-right:1px solid #263955;}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] *,
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] *,
[data-testid="stSidebar"] [role="radiogroup"] label,
[data-testid="stSidebar"] [role="radiogroup"] p {color:#fff!important;}
[data-testid="stSidebar"] hr {border-color:#68748a; margin:1.5rem 0;}
[data-testid="stSidebar"] button {color:#fff;}
.sidebar-brand {font-family:Georgia,'Times New Roman',serif; font-size:2rem; font-weight:700; color:white; letter-spacing:-.04em; line-height:1.2; margin-top:.8rem;}
.sidebar-subtitle {font-size:.88rem; color:#dbe1ec; margin-top:.6rem; line-height:1.6;}
.sidebar-label {text-transform:uppercase; letter-spacing:.13em; font-size:.72rem; font-weight:700; color:#f3d077!important;}
.hero {position:relative; overflow:hidden; isolation:isolate; background:linear-gradient(135deg,#152139 0%,#223550 55%,#3b546d 100%); color:white; padding:clamp(24px,4vw,54px); border-radius:0 0 28px 28px; margin-bottom:16px; box-shadow:0 18px 38px rgba(21,33,57,.12);}
.hero::after {content:""; position:absolute; z-index:-1; width:410px; height:410px; right:-115px; top:-260px; border-radius:50%; border:1px solid rgba(255,255,255,.16); box-shadow:-12px 16px 0 #f5ce6c,-25px 29px 0 rgba(245,206,108,.45); pointer-events:none;}
.hero::before {content:"";position:absolute;z-index:-1; width:230px;height:230px;right:9%;bottom:-180px;border-radius:50%;border:1px solid rgba(245,206,108,.25);}
.hero h1 {font-family:Georgia,'Times New Roman',serif; font-size:clamp(2.8rem,5.2vw,5.2rem); font-weight:700; line-height:1.12; letter-spacing:-.045em; margin:18px 0 16px; color:#fff; padding:0;}
.hero p {margin:0; color:#e4ebf3; font-size:1.08rem; line-height:1.6; max-width:780px;}
.hero .gold-line {font-family:Georgia,'Times New Roman',serif; font-size:clamp(1.15rem,2vw,1.65rem); color:#f6cd69; margin-top:20px;}
.kicker {font-size:.76rem; font-weight:700; letter-spacing:.17em; text-transform:uppercase; color:#c5cddc;}
.period-strip {display:grid;grid-template-columns:1fr 1fr; gap:10px; margin:0 0 22px;}
.period-strip div {border-top:5px solid #344f72; border-radius:5px; padding-top:8px; font-size:.74rem; letter-spacing:.1em; text-transform:uppercase; color:#58677c;}
.period-strip div:last-child {border-top-color:#c69212;}
[data-testid="stMetric"] {background:#fffefa; border:1px solid #e2e0d8; border-top:3px solid #d0a12a; border-radius:9px; padding:16px; box-shadow:0 3px 12px rgba(21,33,57,.035);}
[data-testid="stMetricLabel"] {color:#58677c;}
[data-testid="stMetricValue"] {color:#152139; font-family:Georgia,'Times New Roman',serif; font-weight:700;}
[data-testid="stMain"] h2, [data-testid="stMain"] h3 {font-family:Georgia,'Times New Roman',serif; color:#152139; font-weight:700; letter-spacing:-.02em;}
.kpi-title {font-family:Georgia,'Times New Roman',serif; font-size:1.5rem; font-weight:700; color:#152139; margin-bottom:2px;}
[data-testid="stVerticalBlockBorderWrapper"] {border-color:#dddcd5;}
</style>''',unsafe_allow_html=True)

@st.cache_data(show_spinner=False)
def get_data():
    return load_metrics()

try:
    monthly, counts = get_data()
except Exception as e:
    st.error(f"Could not load the bundled research datasets: {e}")
    st.stop()
means=monthly.groupby("Year")[[k[0] for k in KPIS]].mean().T
annual=annual_values(monthly)

st.markdown('''<div class="hero"><div class="kicker">TEAM 8 • MARKETING ATTRIBUTION • 2025–2026</div><h1>Spend &amp; Pray</h1><p>Comparison dashboard · 2025 baseline vs. 2026 simulated future state</p><div class="gold-line">From marketing guesswork to measurable evidence.</div></div><div class="period-strip"><div>2025 · Original problem</div><div>2026 · Simulated improvements</div></div>''',unsafe_allow_html=True)
st.caption("Annual KPI summary and monthly comparison charts · Synthetic research data, not actual business outcomes.")

with st.sidebar:
    st.markdown('''<div class="sidebar-brand">Spend &amp; Pray</div><div class="sidebar-subtitle">Comparison dashboard · Team 8<br>2025 – 2026</div>''',unsafe_allow_html=True)
    st.markdown("---")
    selection=st.radio("Choose a KPI",["All six KPIs"]+[k[1] for k in KPIS])
    st.markdown("---")
    st.markdown('''<div style="line-height:1.9;color:white"><span style="color:#8aa9cc!important">●</span> 2025 — Before<br><span style="color:#f5ce6c!important">●</span> 2026 — After</div>''',unsafe_allow_html=True)
    st.markdown("---")
    st.caption("Reading rule: simulated attribution is evidence of visibility, not proof of additional sales.")

st.subheader("At a Glance — Annual KPIs")
st.caption("2026 full-year results compared with 2025. Rates use annual totals, not averages of monthly percentages.")
summary_labels = {
    "Sales Revenue": "Annual Sales Revenue",
    "Total Orders": "Annual Total Orders",
    "Attributed %": "Annual Attribution Rate",
    "Unattributed %": "Annual Unattributed Rate",
    "Monthly ROAS": "Annual Budget-Based ROAS",
    "Known Source %": "Annual Known-Source Coverage",
}
for row in (KPIS[:3], KPIS[3:]):
    cols=st.columns(3)
    for col,(key,title,unit,direction,desc) in zip(cols,row):
        b,a=annual.loc[key,2025],annual.loc[key,2026]
        amount,rel=change(b,a,unit)
        with col:
            st.metric(summary_labels[key],fmt(a,unit))
            st.caption(f"2025: {fmt(b,unit)} · {amount}")

st.caption("Sales and order changes reflect natural simulation variation, not a proven effect of the solution.")

def takeaway(key):
    b,a=means.loc[key,2025],means.loc[key,2026]
    amount,rel=change(b,a,next(k[2] for k in KPIS if k[0]==key))
    return {
        "Sales Revenue": f"Monthly net revenue moves from {fmt(b,'USD')} to {fmt(a,'USD')} ({rel}); the simulation does not assume the tracking system increases sales.",
        "Total Orders": f"Monthly orders move from {fmt(b,'orders')} to {fmt(a,'orders')} ({rel}), keeping demand broadly comparable.",
        "Attributed %": f"Verified campaign coverage rises from {fmt(b,'%')} to {fmt(a,'%')}; roughly one in four orders can be linked to a specific campaign.",
        "Unattributed %": f"Orders without a verified match fall from {fmt(b,'%')} to {fmt(a,'%')}, but the remaining gap still requires attention.",
        "Monthly ROAS": f"The modeled monthly average of {fmt(a,'x')} makes tracked revenue per planned-budget proxy dollar visible for the first time; it is not profit or causal return.",
        "Known Source %": f"Verified campaign evidence plus classifiable survey responses identify the source of about half of orders ({fmt(a,'%')}); overlap is counted once.",
    }[key]

st.subheader("Before & after — Monthly KPI Comparison")
for key,title,unit,direction,desc in KPIS:
    if selection not in ("All six KPIs",title): continue
    b,a=means.loc[key,2025],means.loc[key,2026]
    amount,rel=change(b,a,unit)
    with st.container(border=True):
        st.markdown(f'<div class="kpi-title">{title}</div>',unsafe_allow_html=True)
        st.caption(f"{desc} · {direction} is better")
        st.caption(f"Change: {amount}  |  Relative change: {rel}")
        st.plotly_chart(comparison_chart(monthly,key,title,unit),use_container_width=True,theme=None,config={"displaylogo":False,"toImageButtonOptions":{"format":"png","filename":title.lower().replace(' ','_'),"scale":2}},key=key)
        st.markdown(f"**Takeaway:** {takeaway(key)}")

st.subheader("Feedback extends source visibility")
segments=[("Verified campaign only",counts['campaign_only'],BEFORE),("Campaign + feedback",counts['both'],"#89a4c0"),("Feedback only",counts['feedback_only'],AFTER),("Unknown source",counts['unknown'],"#c9cbd1")]
left,right=st.columns([1,1.25])
with left:
    fig=go.Figure(go.Pie(labels=[s[0] for s in segments],values=[s[1] for s in segments],hole=.63,sort=False,marker=dict(colors=[s[2] for s in segments]),textinfo="percent",hovertemplate="%{label}<br>%{value} orders<extra></extra>"))
    fig.add_annotation(text=f"<b>{annual.loc['Known Source %',2026]:.2f}%</b><br>known source",x=.5,y=.5,showarrow=False,font=dict(size=15))
    fig.update_layout(height=320,margin=dict(l=5,r=5,t=5,b=5),legend=dict(orientation="h",y=-.05),paper_bgcolor="#fffefa",font=dict(color="#152139",family="Arial"))
    st.plotly_chart(fig,use_container_width=True,theme=None,config={"displaylogo":False})
with right:
    st.markdown("**2026 annual population · distinct orders**")
    st.metric("Additional orders identified by feedback",counts['feedback_only'])
    st.caption(f"{counts['responded']} responses · {counts['classifiable']} classifiable · {counts['both']} also campaign-matched")
    st.caption("Annual coverage; each order counted once.")

st.caption("Spend & Pray · Team 8 · Saint Louis University")
