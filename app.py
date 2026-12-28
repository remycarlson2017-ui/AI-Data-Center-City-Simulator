from io import BytesIO
import pandas as pd
import plotly.graph_objects as go
import requests
import streamlit as st
import us

st.set_page_config(page_title="City energy | Data center simulator",layout="wide")
st.caption("COMMUNITY IMPACT   /   AI DATA CENTERS")
st.title("What changes when a data center opens?")
st.write("Compare modeled community demand before and after adding facilities. Adjust the controls in the sidebar to explore another scenario.")
state_codes = {
    "AL": "01",  # Alabama
    "AK": "02",  # Alaska
    "AZ": "04",  # Arizona
    "AR": "05",  # Arkansas
    "CA": "06",  # California
    "CO": "08",  # Colorado
    "CT": "09",  # Connecticut
    "DE": "10",  # Delaware
    "DC": "11",  # Washington, D.C.
    "FL": "12",  # Florida
    "GA": "13",  # Georgia
    "HI": "15",  # Hawaii
    "ID": "16",  # Idaho
    "IL": "17",  # Illinois
    "IN": "18",  # Indiana
    "IA": "19",  # Iowa
    "KS": "20",  # Kansas
    "KY": "21",  # Kentucky
    "LA": "22",  # Louisiana
    "ME": "23",  # Maine
    "MD": "24",  # Maryland
    "MA": "25",  # Massachusetts
    "MI": "26",  # Michigan
    "MN": "27",  # Minnesota
    "MS": "28",  # Mississippi
    "MO": "29",  # Missouri
    "MT": "30",  # Montana
    "NE": "31",  # Nebraska
    "NV": "32",  # Nevada
    "NH": "33",  # New Hampshire
    "NJ": "34",  # New Jersey
    "NM": "35",  # New Mexico
    "NY": "36",  # New York
    "NC": "37",  # North Carolina
    "ND": "38",  # North Dakota
    "OH": "39",  # Ohio
    "OK": "40",  # Oklahoma
    "OR": "41",  # Oregon
    "PA": "42",  # Pennsylvania
    "RI": "44",  # Rhode Island
    "SC": "45",  # South Carolina
    "SD": "46",  # South Dakota
    "TN": "47",  # Tennessee
    "TX": "48",  # Texas
    "UT": "49",  # Utah
    "VT": "50",  # Vermont
    "VA": "51",  # Virginia
    "WA": "53",  # Washington
    "WV": "54",  # West Virginia
    "WI": "55",  # Wisconsin
    "WY": "56"   # Wyoming
}
water_intensity = {
    "Hospital": 55.71,
    "Hotel": 52.02,
    "School": 10.84,
    "Medical Office": 23.40,
    "Warehouse": 3.43,
    "Office": 14.48,
    "Retail": 5.24,
    "Senior Living": 56.41
}

# Total floor area by building type (ft^2)
# Hypothetical testing values

building_area = {
    "Hospital": 500000,
    "Hotel": 300000,
    "School": 800000,
    "Medical Office": 200000,
    "Warehouse": 400000,
    "Office": 600000,
    "Retail": 750000,
    "Senior Living": 150000
}

# Keep building_water as a dictionary to easily look up values by building type
building_water = {}

for building in water_intensity:
  annual_water = (water_intensity[building] * building_area[building])
  building_water[building] = annual_water

# Estimated buildings per 100,000 residents
# Placeholder values for model development

building_rates = {
    "Hospital": 2,
    "Hotel": 20,
    "School": 25,
    "Medical Office": 50,
    "Warehouse": 30,
    "Office": 150,
    "Retail": 200,
    "Senior Living": 10
}

building_energy = {
    "Hospital": 7631000,
    "Hotel": 484000,
    "School": 293000,
    "Food Sales": 329000,
    "Food Service": 212000,
    "Retail": 205000,
    "Office": 234000,
    "Public Assembly": 179000,
    "Warehouse": 120000
}
building_rates_carbon = {
    "Hospital": 2,
    "Hotel": 20,
    "School": 25,
    "Food Sales": 30,
    "Food Service": 200,
    "Retail": 200,
    "Office": 150,
    "Public Assembly": 30,
    "Warehouse": 30
}
factors = {'AK': 0.367329987, 'AL': 0.322498732, 'AR': 0.450604557, 'AZ': 0.311476437, 'CA': 0.178482247, 'CO': 0.492157247, 'CT': 0.244153351, 'DC': 0.178760299, 'DE': 0.318963433, 'FL': 0.35681617, 'GA': 0.323788295, 'HI': 0.628284853, 'IA': 0.285848015, 'ID': 0.142106861, 'IL': 0.213961789, 'IN': 0.660970266, 'KS': 0.33028782, 'KY': 0.786986844, 'LA': 0.345367045, 'MA': 0.373029829, 'MD': 0.235878011, 'ME': 0.141440987, 'MI': 0.359776314, 'MN': 0.339080708, 'MO': 0.655049524, 'MS': 0.374819251, 'MT': 0.479069293, 'NC': 0.283022588, 'ND': 0.58439208, 'NE': 0.461826886, 'NH': 0.123764493, 'NJ': 0.212421843, 'NM': 0.349363194, 'NV': 0.291374131, 'NY': 0.210982141, 'OH': 0.482551068, 'OK': 0.293568157, 'OR': 0.165181105, 'PA': 0.292917706, 'RI': 0.380625687, 'SC': 0.252729422, 'SD': 0.151514367, 'TN': 0.298131296, 'TX': 0.348502729, 'UT': 0.640934637, 'VA': 0.243511517, 'VT': 0.019495854, 'WA': 0.120255956, 'WI': 0.524804558, 'WV': 0.886493217, 'WY': 0.825682356}

@st.cache_data(ttl=86400,show_spinner=False)
def lookup(city,state):
    url="https://api.census.gov/data/2024/acs/acs5"
    res=requests.get(url,params={"get":"NAME,B01003_001E,B11001_001E","for":"place:*",
        "in":"state:"+state_codes[state],"key":st.secrets["CENSUS_API_KEY"]},timeout=15)
    res.raise_for_status()
    matches=[r for r in res.json()[1:] if r[0].split(",")[0].casefold()
             in {city.casefold()+suffix for suffix in (""," city"," town"," village"," cdp"," borough")}]
    if len(matches)!=1:
        raise ValueError
    pop,homes=map(int,matches[0][1:3])
    res=requests.get("https://www.eia.gov/electricity/sales_revenue_price/xls/table_5A.xlsx",timeout=15)
    res.raise_for_status()
    df=pd.read_excel(BytesIO(res.content),header=None)
    row=df[df[0].astype(str).str.strip()==us.states.lookup(state).name].iloc[0]
    return pop,homes,float(row[2]),float(row[4])

states=sorted(set(state_codes)&set(factors))
with st.sidebar:
    st.header("01  Community")
    mode=st.radio("Data source",["Miami example","Census + EIA","Manual inputs"])
    if mode=="Miami example":
        city,state,pop,homes,kwh,bill="Miami","FL",459745,194821,1104.,156.09
    else:
        if mode=="Manual inputs":
            st.info("Enter all four values yourself. For automatic lookup select Census + EIA.")
        city=st.text_input("City",key="city_"+mode).strip()
        state=st.selectbox("State",states,index=states.index("FL"))
        if not city:
            st.stop()
        if mode=="Manual inputs":
            place=f"{state}_{city.casefold()}"
            pop=st.number_input("Residents",1,value=None,key="pop_"+place)
            homes=st.number_input("Households",1,value=None,key="homes_"+place)
            kwh=st.number_input("Monthly kWh per household",0.01,value=None,key="kwh_"+place)
            bill=st.number_input("Monthly electricity bill ($)",0.01,value=None,key="bill_"+place)
            if None in (pop,homes,kwh,bill):
                st.stop()
        else:
            try:
                with st.spinner("Looking up community data…"):
                    pop,homes,kwh,bill=lookup(city,state)
            except Exception:
                st.warning("Lookup unavailable. Check the city, Census secret and EIA availability, or choose Manual inputs.")
                st.stop()
    if not (pop>=homes>0 and kwh>0 and bill>0):
        st.error("Check population, household count and electricity inputs.")
        st.stop()
    st.header("02  Facilities")
    n=st.slider("Data centers",1,10,1)
    chicago = "https://www.databank.com/resources/blogs/how-chicago-data-centers-support-ai-and-machine-learning-projects/"
    polaris = "https://www.sec.gov/Archives/edgar/data/1144879/000114487926000048/apld-20260531.htm"
    examples = [
        (1, "Urban edge facility", "DataBank ORD1", "Chicago, IL · approximate", chicago),
        (2.7, "Suburban colocation facility", "DataBank ORD3", "Chicago area, IL", chicago),
        (8.75, "High-density colocation facility", "DataBank ORD4", "Chicago area, IL", chicago),
        (40, "Campus colocation building", "DataBank IAD3", "Ashburn, VA", "https://www.databank.com/data-centers/northern-virginia/ashburn-campus/iad3/"),
        (100, "AI computing building", "Polaris Forge 1, first building", "Ellendale, ND · approximate", polaris),
        (400, "Multi-building AI campus", "Polaris Forge 1", "Ellendale, ND · contracted", polaris),
        (910, "Gigawatt-scale AI development", "Riot Corsicana", "Corsicana, TX · leased capacity", "https://www.sec.gov/Archives/edgar/data/1167419/000110465926122368/riot-ex99d1.htm"),
    ]
    with st.expander("IT capacity examples"):
        st.caption("Compare IT power before cooling and overhead. These examples illustrate scale only. Contracted or leased capacity may not yet be operating.")
        for power,kind,name,detail,url in examples:
            st.markdown(f"**{power:g} MW · {kind}**  \n[{name}]({url})  \n{detail}")
    rows=[]
    for i in range(n):
        with st.expander(f"Facility {i+1}",expanded=i==0):
            mw=st.slider("IT capacity (MW)",1,1000,100,key=f"mw{i}")
            power,kind,name,detail,url = min(examples,key=lambda item: max(mw/item[0],item[0]/mw))
            st.caption(f"**{kind} reference**  \n{mw/power:.2f}× the {power:g} MW capacity of [{name}]({url})  \n{detail}")
            load=st.slider("Average IT load (%)",20,100,75,key=f"load{i}")
            pue=st.slider("Power usage effectiveness",1.,2.,1.4,.05,key=f"pue{i}",help="Facility energy divided by IT energy.")
            wue=st.slider("Water use (L/IT kWh)",0.,2.5,.36,.01,key=f"wue{i}")
            it=mw*1000*load/100*8760
            rows.append([i+1,mw,load,pue,wue,it*pue/1e6,it*wue/3.78541/365,it*pue*factors[state]/1000])
    st.header("03  Household bills")
    annual=st.selectbox("Assumed annual increase ($)",[0,72,144,216],index=3)
    st.caption("Independent of facility settings. $216 is a Maryland reference scenario. $72 and $144 are illustrative.")
df=pd.DataFrame(rows,columns=["Site","MW","Load %","PUE","WUE","GWh/year","gal/day","t CO₂/year"])
gallons=df["gal/day"].sum()
energy=df["GWh/year"].sum()
carbon=df["t CO₂/year"].sum()
def commercial(values,rates):
    return sum(v*round(rates[k]*(pop/100000)) for k,v in values.items())
use_miami_report = (mode != "Manual inputs" and state == "FL"
                    and city.strip().casefold() in ("miami", "miami city"))
if use_miami_report:
    # Miami Forever Carbon Neutral, p. 55. MWh to kWh.
    base = (2_100_317 + 3_330_062) * 1000
else:
    base = homes*kwh*12 + commercial(building_energy,building_rates_carbon)
water=homes*82*365+commercial(building_water,building_rates)
co2=base*factors[state]/1000
st.subheader(f"{city}, {state}")
st.caption(f"{pop:,} residents   •   {homes:,} households   •   {mode}   •   {n} proposed facilities")
if use_miami_report:
    st.markdown("#### Community baseline")
    st.caption("Miami reported 2,100.317 GWh of residential electricity and 3,330.062 GWh of commercial electricity in 2018. [City report, p. 55](https://www.miamigov.com/files/4e5f26f7-2622-4c90-834a-eaaa6aa3321e/Miami-Forever-Carbon-Neutral-FULL.pdf#page=55)")
    st.caption("Electricity and CO₂ increases use this historical electricity baseline. CO₂ uses the 2023 Florida grid factor. Water and bills are separate estimates. Choose Manual inputs to model electricity from household and building estimates.")
else:
    st.markdown("#### Current community estimates")
for col,label,value in zip(st.columns(4),
        ["Electricity (GWh/year)", "Water (gallons/day)", "CO₂ (metric tons/year)", "Household bill/month"],
        [f"{base/1e6:,.2f}", f"{water/365:,.0f}", f"{co2:,.0f}", f"${bill:,.2f}"]):
    col.metric(label,value)
st.markdown("#### Additional impact under this scenario")
for col,label,value in zip(st.columns(4),["Added electricity (GWh/year)","Added water (gallons/day)","Added CO₂ (metric tons/year)","Assumed bill change/month"],
                           [f"{energy:,.2f}",f"{gallons:,.0f}",f"{carbon:,.0f}",f"+${annual/12:.2f}"]):
    col.metric(label,value)
st.divider()
blue,orange="#24476B","#E78125"
def chart(title,unit,before,extra,money=False):
    st.markdown("**"+title+"**")
    fig=go.Figure()
    x=["Before","After"]
    if money:
        fig.add_bar(x=x,y=[before,before+extra],marker_color=[blue,orange],hovertemplate="%{x}: $%{y:,.2f}<extra></extra>")
    else:
        for name,ys,color in [("Community",[before,before],blue),("Facilities",[0,extra],orange)]:
            fig.add_bar(name=name,x=x,y=ys,marker_color=color,hovertemplate=name+" · %{y:,.2f} "+unit+"<extra></extra>")
    for label,val in zip(x,[before,before+extra]):
        fig.add_annotation(x=label,y=val,text=("$" if money else "")+f"{val:,.2f}",showarrow=False,yshift=12)
    fig.update_yaxes(title=unit,range=[0,1.23*(before+extra)])
    render(fig)
def render(fig):
    fig.update_layout(height=310,barmode="stack",showlegend=False,bargap=.42,margin=dict(l=5,r=5,t=10,b=5))
    st.plotly_chart(fig,width="stretch",config={"displayModeBar":False})
st.subheader("Community resource use and emissions")
st.caption("Blue shows existing demand. Orange shows the additional impact of the proposed facilities.")
a,b=st.columns(2)
with a:
    chart("Annual electricity","GWh/year",base/1e6,energy)
with b:
    chart("Annual electricity emissions","Metric tons CO₂/year",co2,carbon)
a,b=st.columns(2)
with a:
    chart("Daily water","Million gal/day",water/365e6,gallons/1e6)
with b:
    chart("Annual water","Million gal/year",water/1e6,gallons*365/1e6)

st.divider()
st.subheader("Household electricity bill")
a,b=st.columns([3,2],gap="large")
with a:
    chart("Monthly bill before and after","USD/month",bill,annual/12,True)
with b:
    st.metric("Assumed annual increase per household",f"${annual:,.0f}")
    st.write("The orange bar shows the full monthly bill under your selected cost scenario.")
    st.caption("This assumption is independent of facility size and count. It is not a local rate forecast.")

st.divider()
st.subheader("Percentage increase")
st.caption("Each bar compares the increase with its own baseline. The bill reflects your selected cost scenario.")
rates=[energy*1e6/base,gallons*365/water,carbon/co2,annual/12/bill]
fig=go.Figure(go.Bar(y=["Electricity","Water","CO₂ emissions","Household bill"],x=rates,
    orientation="h",marker_color="#C84D46",cliponaxis=False,
    text=[f"{r:,.2%}" for r in rates],textposition="outside",
    hovertemplate="%{y}: %{x:,.2%}<extra></extra>"))
fig.update_yaxes(autorange="reversed",automargin=True)
fig.update_xaxes(tickformat=".1%",range=[0,max(rates)*1.25],nticks=5)
fig.update_layout(height=310,bargap=.42,margin=dict(l=5,r=75,t=10,b=5))
st.plotly_chart(fig,width="stretch",config={"displayModeBar":False})
st.divider()
with st.expander("Facility results and download"):
    st.dataframe(df.round(2),hide_index=True)
    st.download_button("Download facility results",df.to_csv(index=False),"facilities.csv","text/csv")
with st.expander("Methods, Sources, and Limitations"):
    if not use_miami_report:
        st.write(f"Baseline inputs per household per month: {kwh:,.2f} kWh and USD {bill:.2f}. State grid factor: {factors[state]:.5f} kg CO₂/kWh.")
    st.markdown("""
The Miami example uses saved 2024 ACS estimates and rounded Florida electricity inputs. Live lookup combines [Census ACS 2024](https://api.census.gov/data/2024/acs/acs5.html) place estimates with [EIA Table 5A](https://www.eia.gov/electricity/sales_revenue_price/xls/table_5A.xlsx) state averages.

Outside the Miami report, modeled electricity includes households and selected commercial buildings. Building counts per 100,000 residents, floor areas and 82 gallons per household per day are illustrative assumptions. Industrial uses are omitted.

IT energy equals capacity in kW × average load fraction × 8,760 hours. Multiply by PUE for facility electricity or WUE for direct water in liters. Water excludes power generation.

[NPR's report](https://www.wyomingpublicmedia.org/2026-10-04/how-much-are-ai-data-centers-adding-to-your-electricity-bill) describes a Maryland projection of up to $216/year. The bill chart adds one twelfth of the annual scenario, independently of facility count or capacity.

#### Carbon emissions limitations

The simulator estimates CO₂ from electricity use by applying the same [EPA eGRID 2023](https://www.epa.gov/egrid) state average to the community and the proposed data centers. That’s why a 10% increase in electricity use always produces a 10% increase in modeled CO₂ emissions.

Actual emissions could be higher or lower. The power plants that meet extra demand can vary by location and time of day. The model also excludes emissions from backup generators, facility construction and equipment manufacturing.
""")
