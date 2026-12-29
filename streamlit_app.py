import pandas as pd
from pathlib import Path
import streamlit as st
import plotly.graph_objects as go
import pycountry
red='#a50014'
ink='#201b1b'
palette=[red,'#c32938','#d85259','#ea8a87','#ffbcb2','#353133']
st.set_page_config(page_title="Netflix | Director’s Cut",layout="wide",initial_sidebar_state="expanded")
st.markdown("""<style>
.stMainBlockContainer{max-width:1640px;padding:3.6rem 2.2% 2rem}
[data-testid=stSidebar]{background:linear-gradient(150deg,#1d1012,#070607 55%);min-width:215px}
[data-testid=stSidebar] button[kind]{justify-content:start;font:bold 20px Georgia;border:0;color:#fff9ef;padding:12px 16px}
[data-testid=stSidebar] button[kind=secondary]{background:transparent}
[data-testid=stSidebar] button[kind]:hover{background:#701017}
.brand{font:900 40px/1.15 Arial,Helvetica,sans-serif;letter-spacing:1.5px;color:#ed1526;transform:scaleX(.89);transform-origin:left;white-space:nowrap}
.sub{font:600 11px Arial;letter-spacing:2.2px;color:white;margin-bottom:40px}
.hero{display:flex;align-items:center;gap:4%;font:bold clamp(27px,2.65vw,52px)/.98 Georgia;letter-spacing:-1px}
.hero img{width:58%;height:clamp(85px,8vw,140px);object-fit:cover;flex:1;min-width:0}
.strip{display:grid;grid-template-columns:repeat(5,1fr);border-block:2px solid #a50014;padding:22px 0;row-gap:18px}
.strip div{text-align:center;border-right:1px solid #aa9584;font:bold clamp(10px,1.02vw,18px) Georgia;letter-spacing:1px;text-transform:uppercase}
.strip div:last-child{border:0}
.strip strong{display:block;font:bold clamp(22px,3.06vw,63px) Georgia;color:#a50014;letter-spacing:-1px;text-transform:none;margin-top:8px}
.stMain h3{font:bold clamp(23px,2vw,36px) Georgia;letter-spacing:-.7px;padding:0}
.stMain hr{border-color:#a50014;margin:0}
.stMain [data-baseweb=select]>div{border:1px solid #39271d;background:transparent}
.budget{width:100%;border-collapse:collapse;margin-top:24px;font:18px Georgia}
.budget td,.budget th{padding:14px 4px;text-align:center;border-bottom:1px solid #d4c1b1}
.budget tr:nth-child(3){background:#fad7d5;font-weight:bold}
@media(max-width:1050px){.strip{grid-template-columns:repeat(3,1fr)}.hero{font-size:25px}}
@media(max-width:680px){.strip{grid-template-columns:repeat(2,1fr)}.strip div:last-child{grid-column:span 2}.budget{font-size:14px}}
.stApp{background:radial-gradient(ellipse at 98% 5%,#f6b9ad70,transparent 39%),radial-gradient(ellipse at 8% 62%,#e1b39c77,transparent 50%),linear-gradient(120deg,#fff8ef,#f7e8dc 75%,#f6d7cf);background-attachment:fixed}
[data-testid=stHeader]{background:transparent}
[data-testid=stSidebar]{background:radial-gradient(ellipse at top left,#513533,transparent 54%),linear-gradient(145deg,#1b1011,#120e10 55%,#432b2b);box-shadow:inset 0 0 18px #ffe3cf20,4px 0 22px #43162024;border:1px solid #ffffff47;border-radius:0 20px 20px 0}
[data-testid=stSidebar] button p{font:bold 19px Georgia}
[data-testid=stSidebar] button[kind=primary]{background:linear-gradient(120deg,#ba1025,#8b091bd9);box-shadow:inset 0 0 0 1px #ffaca170,0 5px 18px #96051d50}
.hero img{border:2px solid #fff9;border-radius:14px;box-shadow:0 5px 13px #45211536}
.strip{border-bottom:none;padding:13px 0 16px;gap:10px;margin-top:10px}
.strip div,.strip div:last-child,.stMain [data-testid=stColumn]:has(h3),.st-key-viewmix,.stMain [data-baseweb=select]>div,.stMain [data-testid=stMultiSelect] [data-baseweb=select],.stMain button[kind=primary]{
background:linear-gradient(140deg,#ffffff85,#fff9f337 58%,#ffffff64);border:1px solid #ffffffef;border-radius:18px;box-shadow:inset 0 1px 2px #fffc,0 7px 16px #6233251c;backdrop-filter:blur(16px);padding:14px;min-width:0}
.strip div,.strip div:last-child{padding:15px 2px;transition:transform .2s}
.strip div:hover{transform:translateY(-2px)}
.strip strong{font-size:clamp(20px,2.7vw,50px)}
.stMain [data-baseweb=select]>div,.stMain [data-testid=stMultiSelect] [data-baseweb=select],.stMain button[kind=primary]{padding:0;border-radius:10px;color:#251a19}
.stMain button[kind=primary]{padding:7px 10px}
.stMain button[kind=primary]:hover{background:#a50014;color:white}
.stMain hr{visibility:hidden}
.stMain h3{padding-bottom:6px}
.stMain [data-testid=stExpander]{margin-top:14px}
@media(max-width:760px){.strip{grid-template-columns:repeat(2,1fr)}.strip div:last-child{grid-column:span 2}.strip strong{font-size:23px}}
</style>""",unsafe_allow_html=True)
@st.cache_data
def load():
    def read(name):
        return pd.read_csv(Path(__file__).parent/'Dataset'/('netflix'+name+'.csv'),keep_default_na=False)
    d=read('')
    for k in d:
        if d[k].dtype.kind in 'OU': d[k]=d[k].str.strip()
    d['duplicate']=d.duplicated(subset=d.columns.drop('show_id'),keep=False)
    d['rating']=d.rating.mask(d.rating.str.fullmatch(r'\d+ min')|d.rating.eq(''),'Unrated')
    d['date']=pd.to_datetime(d.date_added,format='%B %d, %Y',errors='coerce')
    for name in ['_content_costs','_viewership']:
        d=d.merge(read(name).drop(columns=['type','release_year'],errors='ignore'),on='show_id',validate='1:1',suffixes=('','_extra'))
    assert len(d)==8807
    d['spend']=d.production_cost_million_usd+d.marketing_cost_million_usd
    d['profit']=d.estimated_revenue_million_usd-d.spend
    d['views']=d.total_views_millions
    d['minutes']=d.views*d.avg_watch_time_minutes
    for k,src in [('markets','country'),('genres','listed_in')]:
        d[k]=d[src].apply(lambda s:sorted({x.strip() for x in s.split(',') if x.strip()}))
    d['weight']=1/d.genres.str.len()
    return d

def pct(a,b): return f'{100*a/b:,.2f}%' if b else '—'
def avg(d): return f'{d.minutes.sum()/d.views.sum():.2f} min' if d.views.sum() else '—'
def money(n):return f'${n/1e6:,.2f}T' if abs(n)>=1e6 else f'${n/1000:,.2f}B' if abs(n)>=1000 else f'${n:,.0f}M'
def cards(items):
    st.markdown('<section class="strip">'+''.join(f'<div>{k}<strong>{v}</strong></div>' for k,v in items)+'</section>',unsafe_allow_html=True)
def plot(fig,h=285):
    fig.update_layout(height=h,margin=dict(t=8,b=8,l=5,r=12),paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)',font=dict(family='Georgia',size=15,color=ink),hoverlabel=dict(bgcolor=ink,font_color='white'))
    st.plotly_chart(fig,theme=None,config={'displayModeBar':False,'scrollZoom':False},width='stretch')
def bars(s,mode='count'):
    s=s.nlargest(5).sort_values()
    if s.empty:return st.caption('No matching titles.')
    labels=[f'{n:.2%}' if mode=='roi' else money(n) if mode=='loss' else f'{n:,.0f}' for n in s]
    fig=go.Figure(go.Bar(y=list(s.index),x=s.tolist(),orientation='h',marker_color=red,width=.06 if mode=='dots' else .63,text=labels,textposition='outside',cliponaxis=False,hovertemplate='%{y} · %{text}<extra></extra>'))
    if mode=='dots':fig.add_scatter(y=list(s.index),x=s.tolist(),mode='markers',marker=dict(size=13,color=red),hoverinfo='skip')
    fig.update_layout(showlegend=False,xaxis=dict(visible=False,range=[min(0,s.min()*1.5),max(.01,s.max()*1.38)]),yaxis=dict(type='category',automargin=True,ticklabelstandoff=9,tickfont_size=13))
    plot(fig)
def donut(s,colors):
    s=s[s>0]
    fig=go.Figure(go.Pie(labels=[f'{k}  {n:,}' for k,n in s.items()],values=s.tolist(),hole=.62,sort=False,marker=dict(colors=colors,line=dict(color='#fff9ef',width=2)),textinfo='percent',textposition='inside',hovertemplate='%{label} · %{percent}<extra></extra>'))
    fig.add_annotation(x=.5,y=.5,text=f'<b>{s.sum():,}</b><br>Titles',font_size=16,showarrow=False)
    fig.update_layout(legend=dict(font_size=13),uniformtext=dict(minsize=11,mode='hide'))
    plot(fig)
def reset():
    for k in ['Format','Country','Genre','search']:st.session_state[k]=[] if k!='search' else ''
d=load()
pages=['Overview','Content','Financials']
if 'page' not in st.session_state: st.session_state.page=0
def navigate(i):st.session_state.page=i
i=st.session_state.page
with st.sidebar:
    st.markdown('<div class="brand">NETFLIX</div><div class="sub">CONTENT ANALYTICS</div>',unsafe_allow_html=True)
    for j,name in enumerate(pages):
        st.button(name,icon=':material/'+['home','movie','bar_chart'][j]+':',type='primary' if i==j else 'secondary',on_click=navigate,args=(j,),width='stretch')
    st.markdown('<div style="margin-top:24vh;border-top:2px solid #b81022;padding:14px 0;text-align:center;color:white;letter-spacing:2px;font:12px Arial">DATA THROUGH<br><br><b style="font:20px Georgia">25 Sep 2021</b></div>',unsafe_allow_html=True)
title=['Catalog<br>overview','Content &amp;<br>audience','Financial<br>performance'][i]
img=(Path(__file__).parent/('banner'+str(i)+'.txt')).read_text().strip()
left,right=st.columns([1.35,1],vertical_alignment='center')
left.markdown(f'<div class="hero">{title}<img alt="" src="data:image/webp;base64,{img}"></div>',unsafe_allow_html=True)
cols=right.columns([1,1,1,.8],vertical_alignment='bottom',gap='small')
cols[3].button('Reset',on_click=reset,type='primary')
f=d
for col,k,key in zip(cols,['Format','Country','Genre'],['type','markets','genres']):
    sel=col.multiselect(k,sorted(d[key].explode().dropna().unique()),key=k,placeholder=k,label_visibility='collapsed')
    if sel:f=f[f[key].isin(sel) if key=='type' else f[key].map(lambda x:bool(set(x)&set(sel)))]
if f.empty:
    st.info('No titles match these filters. Try Reset.');st.stop()
movie=f[f.type=='Movie'];tv=f[f.type=='TV Show']
loss=f[f.profit<0];review=loss[loss.spend>=100]
g=f.explode('genres')
if st.session_state.Genre:g=g[g.genres.isin(st.session_state.Genre)]
dates=f.date.dropna()
trend=pd.DataFrame({str(y):dates[(dates.dt.year==y)&(dates.dt.strftime('%m%d')<='0925')].dt.month.value_counts().reindex(range(1,10),fill_value=0) for y in [2020,2021]})
a,b=trend.sum()
if i==0:
    cards([('Catalog titles',f'{len(f):,}'),('Additions YoY',('+' if b>a and a else '')+pct(b-a,a)),('Estimated ROI',pct(f.profit.sum(),f.spend.sum())),('Avg. watch time',avg(f)),('Titles for review',len(review))])
    countries=f.markets.explode()
    if st.session_state.Country:countries=countries[countries.isin(st.session_state.Country)]
    counts=countries.value_counts()
    l,r=st.columns(2)
    with l:
        st.subheader('Monthly additions')
        fig=go.Figure()
        for year,color in [('2021',red),('2020','#696464')]:
            fig.add_scatter(x='Jan Feb Mar Apr May Jun Jul Aug Sep'.split(),y=trend[year].tolist(),name=year,mode='lines+markers',line=dict(shape='spline',smoothing=.6,color=color,width=3,dash='solid' if year=='2021' else 'dash'),fill='tozeroy' if year=='2021' else None,fillgradient=dict(type='vertical',colorscale=[[0,'rgba(174,0,18,0)'],[1,'rgba(174,0,18,.32)']]) if year=='2021' else None)
        if b:fig.add_annotation(x=int(trend['2021'].idxmax())-1,y=int(trend['2021'].max()),text=str(trend['2021'].max()),bgcolor=red,font_color='white',ay=-23,ax=0)
        fig.update_layout(xaxis_automargin=True,yaxis_automargin=True,hovermode='x unified',legend=dict(orientation='h',x=.55,y=1.2),yaxis=dict(gridcolor='#d6cdbe',rangemode='tozero'),xaxis_showgrid=False)
        plot(fig)
        st.caption('January 1 – September 25 in both years')
    with r:
        st.subheader('Production by country')
        def iso(x):
            try:return pycountry.countries.lookup(x).alpha_3
            except LookupError:return {'Russia':'RUS','Turkey':'TUR','Palestine':'PSE','Vatican City':'VAT'}.get(x)
        m={iso(k):(k,v) for k,v in counts.items() if iso(k)}
        if m:
            fig=go.Figure(go.Choropleth(locations=list(m),z=[v for k,v in m.values()],text=[k for k,v in m.values()],colorscale=[[0,'#f9dbce'],[.1,'#e87773'],[.3,'#b7041e'],[1,'#70000d']],zmin=0,showscale=False,marker_line_color='white',marker_line_width=.45,hovertemplate='%{text}: %{z:,} titles<extra></extra>'))
            fig.update_geos(showframe=False,showcoastlines=False,showland=True,landcolor='#e5ded4',bgcolor='rgba(0,0,0,0)',projection_type='natural earth')
            plot(fig)
        st.caption('Darker red indicates more titles. Historical country labels are excluded from the map.')
    st.divider()
    l,r=st.columns(2)
    with l:
        st.subheader('Format mix')
        donut(pd.Series({'Movies':len(movie),'TV shows':len(tv)}),[red,'#373333'])
    with r:
        st.subheader('Top production countries')
        bars(counts)
    with st.expander('Format returns and review losses'):
        st.table(pd.DataFrame([{'Format':k,'Titles':len(x),'Share':pct(len(x),len(f)),'Estimated ROI':pct(x.profit.sum(),x.spend.sum())} for k,x in f.groupby('type')]).set_index('Format'))
        st.write(f'Losses on titles costing at least $100M total {money(-review.profit.sum())}, accounting for {pct(review.profit.sum(),loss.profit.sum())} of gross losses.')
elif i==1:
    cards([('Movies',f'{len(movie):,}'),('TV shows',f'{len(tv):,}'),('Genre tags',g.genres.nunique()),('Global views',f'{f.views.sum()/1000:,.2f}B'),('TV watch time',avg(tv))])
    l,r=st.columns(2)
    with l:
        st.subheader('Leading genres')
        s=g.genres.value_counts().head(6)
        plot(go.Figure(go.Treemap(labels=s.index.tolist(),values=s.tolist(),parents=['']*len(s),marker_colors=palette[:5]+['#f5aaa5'],texttemplate='%{label}<br>%{value:,}',textfont_size=20,tiling_pad=2,pathbar_visible=False)))
    with r:
        st.subheader('Maturity ratings')
        s=f.rating.value_counts()
        top=s.head(5).copy()
        if len(s)>5:top.loc['Other']=s.iloc[5:].sum()
        donut(top,palette)
    st.divider()
    for col,k,label in zip(st.columns(2),['cast','director'],['Top actors','Top directors']):
        with col:
            st.subheader(label)
            s=f[k].str.split(',').explode().str.strip()
            bars(s[s!=''].value_counts(),'dots' if k=='director' else 'count')
    with st.container(key='viewmix'):
        st.subheader('Global views by format')
        fig=go.Figure()
        for name,x,color in [('Movies',movie,red),('TV shows',tv,'#f3adae')]:
            n=x.views.sum()
            if n:fig.add_bar(y=['Views'],x=[n],orientation='h',marker_color=color,text=[name+' '+pct(n,f.views.sum())],textposition='inside',insidetextanchor='middle',name=name)
        fig.update_layout(barmode='stack',showlegend=False,xaxis_visible=False,yaxis_visible=False)
        plot(fig,75)
    with st.expander('Engagement by format'):
        st.table(pd.DataFrame([{'Format':k,'Titles':len(x),'Views (millions)':f'{x.views.sum():,}','Minutes per view':avg(x)} for k,x in f.groupby('type')]).set_index('Format'))
        st.caption('Watch time is weighted by views. Titles can have multiple genres and production countries.')
else:
    cards([('Total spend',money(f.spend.sum())),('Estimated profit',money(f.profit.sum())),('Estimated ROI',pct(f.profit.sum(),f.spend.sum())),('Profitable titles',pct((f.profit>0).sum(),len(f))),('Losses for review',money(-review.profit.sum()))])
    l,r=st.columns(2)
    with l:
        st.subheader('Profitability')
        donut(pd.Series({'Profitable':(f.profit>0).sum(),'Loss-making':len(loss),'Break-even':(f.profit==0).sum()}),[red,'#393636','#aaa'])
    with r:
        st.subheader('Allocated ROI by genre')
        q=g[~g.duplicate].copy()
        q['cost']=q.weight*q.spend;q['gain']=q.weight*q.profit;q['hit']=q.profit>0
        t=q.groupby('genres').agg(Titles=('show_id','size'),Profitable=('hit','mean'),gain=('gain','sum'),cost=('cost','sum'))
        t['ROI']=t.gain/t.cost
        t=t[t.Titles>=100].nlargest(5,'ROI')[['Titles','Profitable','ROI']]
        bars(t.ROI,'roi')
    st.divider()
    l,r=st.columns(2)
    with l:
        st.subheader('Largest high-cost losses')
        bars(-review.groupby('title').profit.sum(),'loss')
    with r:
        st.subheader('Budget review thresholds')
        rows=[]
        for n in [90,100,110]:
            x=loss[loss.spend>=n]
            rows.append({'Minimum spend':f'${n}M','Titles':len(x),'Loss':money(-x.profit.sum()),'Loss share':pct(x.profit.sum(),loss.profit.sum())})
        st.markdown('<table class="budget"><tr>'+''.join(f'<th>{k}</th>' for k in rows[0])+'</tr>'+''.join('<tr>'+''.join(f'<td>{v}</td>' for v in row.values())+'</tr>' for row in rows)+'</table>',unsafe_allow_html=True)
    with st.expander('Acquisition shortlist'):
        for k in ['Profitable','ROI']:t[k]=t[k].map('{:.2%}'.format)
        if len(t):st.table(t.rename_axis('Genre'))
        else:st.caption('No genre has 100 qualifying titles.')
        st.caption('100+ titles per genre. Costs and profit split equally across tags. Flagged duplicates excluded.')
with st.expander('Explore matching titles'):
    search=st.text_input('Find a title',key='search')
    st.dataframe(f.loc[f.title.str.contains(search,case=False,regex=False),['title','type','release_year','rating','country','listed_in']],hide_index=True)
st.caption('Financial and viewing figures are illustrative. All amounts in USD.')
