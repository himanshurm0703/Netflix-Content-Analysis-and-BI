from pathlib import Path
import streamlit as st
import pandas as pd
import altair as alt

st.set_page_config(page_title="Netflix | Content analytics",layout="wide")
st.markdown("""<style>
.stApp, [data-testid=stHeader]{background:#101118;color:#f6f6fa}
.stMainBlockContainer{max-width:1460px;padding:3.8rem 4%}
h1,h2,h3,[data-testid=stMetricValue], [data-testid=stMetricLabel] p,label p,.stTabs button p{color:#fafafe!important}
[data-testid=stCaptionContainer] p{color:#bfc1d0}
[data-testid=stMetric]{background:linear-gradient(115deg,#20222e,#241922);border:1px solid #36313b;border-radius:14px;padding:15px}
[data-testid=stMetricValue]{font-size:clamp(21px,2.1vw,34px)}
[data-testid=stVerticalBlockBorderWrapper]{border-color:#353746}
.stTabs button[aria-selected=true] p{color:#ff6071!important}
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
    for col,(name,value) in zip(st.columns(len(items)),items): col.metric(name,value)
def plot(c,h=230):
    st.altair_chart(c.properties(height=h,background='#101118').configure_view(stroke=None).configure_axis(labelColor='#d5d6e3',titleColor='#bbbbcc',gridColor='#292b38',domain=False,labelLimit=235).configure_legend(labelColor='#eee',orient='top'),width='stretch')
def bars(s,label='Titles',color='#ff4056'):
    t=s.nlargest(6).rename_axis('Name').reset_index(name=label)
    if t.empty: return st.caption('No matching records.')
    base=alt.Chart(t).encode(y=alt.Y('Name:N',sort='-x',title=None),x=alt.X(label+':Q',title=label,scale=alt.Scale(domain=[0,t[label].max()*1.22 or 1])),tooltip=['Name:N',label+':Q'])
    plot(base.mark_bar(color=color,cornerRadiusEnd=4,size=19)+base.mark_text(align='left',dx=5,color='white').encode(text=alt.Text(label+':Q',format=',.0f')))
def reset():
    for k in ['Format','Country','Genre']:st.session_state[k]=[]
d=load()
st.markdown('<div style="font:bold 19px sans-serif;letter-spacing:3px;color:#ff4056">NETFLIX &nbsp; / &nbsp; CONTENT ANALYTICS</div>',unsafe_allow_html=True)
st.title('Catalog performance')
st.caption('Through 25 Sep 2021  ·  Financial and viewing figures are illustrative. All amounts in USD.')
cols=st.columns([2,3,3,1],vertical_alignment='bottom')
cols[3].button('Reset',on_click=reset,type='primary')
f=d
for col,k,key in zip(cols,['Format','Country','Genre'],['type','markets','genres']):
    sel=col.multiselect(k,sorted(d[key].explode().dropna().unique()),key=k,placeholder='All')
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
overview,content,finance=st.tabs(['Overview','Content & audience','Financials'])
with overview:
    cards([('Catalog titles',f'{len(f):,}'),('Additions YoY',pct(b-a,a)),('Estimated ROI',pct(f.profit.sum(),f.spend.sum())),('Avg. watch time',avg(f)),('Titles for review',len(review))])
    l,r=st.columns([1.5,1])
    with l:
        st.subheader('Monthly additions')
        trend['Month']='Jan Feb Mar Apr May Jun Jul Aug Sep'.split()
        plot(alt.Chart(trend.melt('Month',var_name='Year',value_name='Titles')).mark_line(point=True,strokeWidth=3).encode(x=alt.X('Month:N',sort=list(trend.Month),title=None),y='Titles:Q',color=alt.Color('Year:N',scale=alt.Scale(range=['#979fc3','#ff4056'])),tooltip=['Month','Year','Titles']))
        st.caption(f'Jan 1 – Sep 25 in both years · {b:,} additions in 2021 vs {a:,} in 2020.')
    with r:
        st.subheader('Top production countries')
        countries=f.markets.explode()
        if st.session_state.Country:countries=countries[countries.isin(st.session_state.Country)]
        bars(countries.value_counts())
    st.subheader('Format mix and returns')
    st.table(pd.DataFrame([{'Format':k,'Titles':len(x),'Share':pct(len(x),len(f)),'Estimated ROI':pct(x.profit.sum(),x.spend.sum())} for k,x in f.groupby('type')]).set_index('Format'))
    st.write(f'Losses on titles costing at least $100M total {money(-review.profit.sum())}, accounting for {pct(review.profit.sum(),loss.profit.sum())} of gross losses.')
with content:
    cards([('Movies',f'{len(movie):,}'),('TV shows',f'{len(tv):,}'),('Genre tags',g.genres.nunique()),('Global views',f'{f.views.sum()/1000:,.2f}B'),('TV watch time',avg(tv))])
    l,r=st.columns(2)
    with l:
        st.subheader('Leading genres');bars(g.genres.value_counts())
    with r:
        st.subheader('Maturity ratings');bars(f.rating.value_counts(),color='#b6a1ef')
    st.subheader('Engagement by format')
    st.table(pd.DataFrame([{'Format':k,'Titles':len(x),'Views (millions)':f'{x.views.sum():,}','Minutes per view':avg(x)} for k,x in f.groupby('type')]).set_index('Format'))
    st.caption('Watch time is weighted by views. Titles can have multiple genres and production countries.')
with finance:
    cards([('Total spend',money(f.spend.sum())),('Estimated profit',money(f.profit.sum())),('Estimated ROI',pct(f.profit.sum(),f.spend.sum())),('Profitable titles',pct((f.profit>0).sum(),len(f))),('Losses for review',money(-review.profit.sum()))])
    l,r=st.columns(2)
    with l:
        st.subheader('Acquisition shortlist')
        q=g[~g.duplicate].copy()
        q['cost']=q.weight*q.spend;q['gain']=q.weight*q.profit;q['hit']=q.profit>0
        t=q.groupby('genres').agg(Titles=('show_id','size'),Profitable=('hit','mean'),gain=('gain','sum'),cost=('cost','sum'))
        t['ROI']=t.gain/t.cost
        t=t[t.Titles>=100].nlargest(5,'ROI')[['Titles','Profitable','ROI']]
        for k in ['Profitable','ROI']:t[k]=t[k].map('{:.2%}'.format)
        if len(t):st.table(t.rename_axis('Genre'))
        else:st.caption('No genre has 100 qualifying titles.')
        st.caption('100+ titles per genre. Costs and profit split equally across tags. Flagged duplicates excluded.')
    with r:
        st.subheader('Largest high-cost losses');bars((-review.groupby('title').profit.sum()),'Loss (USD M)')
    st.subheader('Budget review thresholds')
    rows=[]
    for n in [90,100,110]:
        x=loss[loss.spend>=n]
        rows.append({'Minimum spend':f'${n}M','Titles':len(x),'Loss':money(-x.profit.sum()),'Loss share':pct(x.profit.sum(),loss.profit.sum())})
    st.table(pd.DataFrame(rows).set_index('Minimum spend'))
with st.expander('Explore matching titles'):
    search=st.text_input('Find a title')
    st.dataframe(f.loc[f.title.str.contains(search,case=False,regex=False),['title','type','release_year','rating','country','listed_in']],hide_index=True)
