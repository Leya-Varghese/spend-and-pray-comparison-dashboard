"""Plotly comparison visuals: common zero-based axes, 2025/2026 boundary."""
import calendar
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from metrics import fmt

BEFORE = "#344f72"
AFTER = "#c69212"
COLORS = {2025: BEFORE, 2026: AFTER}

def comparison_chart(monthly, key, title, unit):
    fig = make_subplots(rows=1, cols=2, column_widths=[.69,.31], horizontal_spacing=.13, subplot_titles=("Monthly trend · 24 months", "Average month"))
    vals = monthly[key].dropna()
    upper = 108 if unit == "%" else max(float(vals.max())*1.22, 1) if not vals.empty else 1
    for i,year in enumerate((2025,2026)):
        rows=monthly[monthly.Year.eq(year)]
        x=[i*12+int(m)-1 for m in rows.Month]
        label=f"{year} · {'Before' if i==0 else 'After'}"
        series=rows[key]
        fig.add_trace(go.Scatter(x=x,y=series,mode="lines+markers",name=label,line=dict(color=COLORS[year],width=3),marker=dict(size=6),customdata=[f"{calendar.month_name[int(m)]} {year}" for m in rows.Month],hovertemplate="%{customdata}<br>%{y:,.2f}<extra></extra>"),row=1,col=1)
        mean=series.mean()
        if pd.notna(mean):
            fig.add_shape(type="line",x0=x[0],x1=x[-1],y0=mean,y1=mean,line=dict(color=COLORS[year],dash="dot",width=1.5),row=1,col=1)
            fig.add_trace(go.Bar(x=[str(year)],y=[mean],marker_color=COLORS[year],name=label,showlegend=False,text=[fmt(mean,unit)],textposition="outside",cliponaxis=False,hovertemplate=f"{label}: {fmt(mean,unit)}<extra></extra>"),row=1,col=2)
        else:
            fig.add_annotation(x=(x[0]+x[-1])/2,y=upper*.48,text="Not measured",showarrow=False,font=dict(color=COLORS[year],size=14),row=1,col=1)
            fig.add_annotation(x=str(year),y=upper*.1,text="N/A",showarrow=False,font=dict(color=COLORS[year],size=14),row=1,col=2)
    fig.add_vrect(x0=-.5,x1=11.5,fillcolor=BEFORE,opacity=.06,line_width=0,layer="below",row=1,col=1)
    fig.add_vrect(x0=11.5,x1=23.5,fillcolor=AFTER,opacity=.07,line_width=0,layer="below",row=1,col=1)
    fig.add_vline(x=11.5,line_dash="dash",line_color="#65758a",line_width=1.5,row=1,col=1)
    fig.update_xaxes(tickmode="array",tickvals=[0,3,6,9,12,15,18,21],ticktext=["Jan 25","Apr","Jul","Oct","Jan 26","Apr","Jul","Oct"],range=[-.5,23.5],row=1,col=1)
    fig.update_xaxes(type="category",categoryorder="array",categoryarray=["2025","2026"],row=1,col=2)
    for col in (1,2): fig.update_yaxes(range=[0,upper],gridcolor="#e7e5de",zeroline=True,zerolinecolor="#d3d4d2",ticksuffix="%" if unit=="%" else "x" if unit=="x" else "",tickprefix="$" if unit=="USD" else "",row=1,col=col)
    fig.update_layout(height=340,template="plotly_white",paper_bgcolor="#fffefa",plot_bgcolor="#fffefa",font=dict(family="Arial",color="#152139",size=12),margin=dict(l=52,r=20,t=65,b=45),legend=dict(orientation="h",x=0,y=1.19),bargap=.44,showlegend=True)
    return fig
