import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os
import json
from dotenv import load_dotenv
from google import genai

st.set_page_config(page_title="GenAI E-Commerce Intelligence", page_icon="📊", layout="wide")
# ================= GEMINI AI CONFIGURATION =================

load_dotenv()


GEMINI_MODEL = "gemini-3.5-flash-lite"


@st.cache_resource
def get_gemini_client():
    try:
        api_key = st.secrets["GEMINI_API_KEY"]
    except (KeyError, FileNotFoundError):
        api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        return None

    return genai.Client(api_key=api_key)


gemini_client = get_gemini_client()

# ============================================================
st.markdown("""
<style>
header[data-testid="stHeader"]{display:none}
.stApp{background:#020b18;color:#eaf2ff}
.block-container{max-width:100%!important;padding:.35rem .65rem .25rem!important;margin-top:0!important}
#MainMenu{visibility:hidden}
footer{visibility:hidden}
section[data-testid="stSidebar"]{background:#041426;border-right:1px solid #123653;min-width:220px;max-width:220px}
h1,h2,h3,h4,p,label{color:#eaf2ff}
h3{font-size:1rem!important}
[data-testid="stMetric"]{background:#0b1c30;border:1px solid #16415f;border-radius:9px;padding:9px;min-height:85px}
[data-testid="stMetricLabel"]{color:#a9c2dc!important;font-size:.72rem!important}
[data-testid="stMetricValue"]{color:#f4f8ff!important;font-size:1.35rem!important}
div[data-testid="stPlotlyChart"]{background:#061426;border:1px solid #123653;border-radius:9px;padding:2px}
div[data-testid="stVerticalBlock"]{gap:.4rem}
.stTextInput input,.stSelectbox div[data-baseweb="select"]>div,.stDateInput input{background:#0b1d32!important;color:#eaf2ff!important}
hr{border-color:#14324d!important}
/* FIX: Streamlit button text visibility */
.stButton > button {
    background-color: #172b49 !important;
    color: #ffffff !important;
    border: 1px solid #5141b8 !important;
}

.stButton > button p,
.stButton > button span,
.stButton > button div {
    color: #ffffff !important;
}

/* Input text and placeholder visibility */
.stTextInput input {
    color: #ffffff !important;
    background-color: #101b30 !important;
}

.stTextInput input::placeholder {
    color: #94a3b8 !important;
    opacity: 1 !important;
}
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_sales():
    d = pd.read_csv("sales_analysis.csv", parse_dates=["InvoiceDate"])
    d["InvoiceNo"] = d["InvoiceNo"].astype(str)
    d["StockCode"] = d["StockCode"].astype(str)
    return d

@st.cache_data
def load_transactions():
    d = pd.read_csv("transactions_cleaned.csv", parse_dates=["InvoiceDate"])
    d["InvoiceNo"] = d["InvoiceNo"].astype(str)
    d["StockCode"] = d["StockCode"].astype(str)
    return d

try:
    all_sales = load_sales()
    all_tx = load_transactions()
except Exception as e:
    st.error(f"Could not load project CSV files: {e}")
    st.stop()

# The UCI source has no formal category field; these groups are inferred from descriptions.
def category_from_description(value):
    s = str(value).upper()
    groups = {
        "Home Decor": ["HEART", "HOLDER", "CANDLE", "LANTERN", "FRAME", "MIRROR", "LIGHT"],
        "Kitchen & Dining": ["MUG", "CUP", "PLATE", "BOWL", "KITCHEN", "TEA", "COFFEE", "JUG"],
        "Bedding": ["PILLOW", "CUSHION", "BLANKET", "BED", "QUILT"],
        "Toys": ["TOY", "DOLL", "GAME", "PLAY"],
        "Stationery": ["PAPER", "PEN", "NOTEBOOK", "CARD", "PENCIL", "CRAFT"],
        "Garden": ["GARDEN", "PLANT", "BIRD", "FLOWER"],
        "Bathroom": ["BATH", "SOAP", "TOWEL", "SHOWER"],
        "Furniture": ["CHAIR", "TABLE", "STOOL", "SHELF", "STORAGE"]
    }
    for name, words in groups.items():
        if any(w in s for w in words):
            return name
    return "Other"

sales = all_sales.copy()
sales["ProductCategory"] = sales["Description"].apply(category_from_description)

# Sidebar filters
st.sidebar.markdown("## ⚙ Filters")
st.sidebar.caption("Refine dashboard data")
min_date, max_date = sales["InvoiceDate"].min().date(), sales["InvoiceDate"].max().date()
dates = st.sidebar.date_input("Date Range", (min_date, max_date), min_value=min_date, max_value=max_date, format="DD-MM-YYYY")
if not isinstance(dates, (tuple, list)) or len(dates) != 2:
    dates = (min_date, max_date)
country = st.sidebar.selectbox("Country", ["All"] + sorted(sales["Country"].dropna().unique()))
category = st.sidebar.selectbox("Product Category", ["All"] + sorted(sales["ProductCategory"].unique()))
stock = st.sidebar.selectbox("Stock Code", ["All"] + sorted(sales["StockCode"].dropna().unique()))
segment = st.sidebar.selectbox("Customer Segment", ["All", "New / Single Order", "Repeat Customer", "High Value Customer"])
status_filter = st.sidebar.selectbox("Order Status", ["All", "Completed", "Cancelled", "Possible Return"])
if st.sidebar.button("↻ Reset Filters", use_container_width=True):
    st.rerun()

df = sales[(sales["InvoiceDate"].dt.date >= dates[0]) & (sales["InvoiceDate"].dt.date <= dates[1])].copy()
tx = all_tx[(all_tx["InvoiceDate"].dt.date >= dates[0]) & (all_tx["InvoiceDate"].dt.date <= dates[1])].copy()
if country != "All":
    df = df[df["Country"] == country]
    tx = tx[tx["Country"] == country]
if category != "All":
    df = df[df["ProductCategory"] == category]
    tx = tx[tx["Description"].apply(category_from_description) == category]
if stock != "All":
    df = df[df["StockCode"] == stock]
    tx = tx[tx["StockCode"] == stock]

# Customer segments are calculated on the filtered sales population.
cust = df.dropna(subset=["CustomerID"]).groupby("CustomerID").agg(
    Orders=("InvoiceNo", "nunique"), Revenue=("Revenue", "sum")
).reset_index()
if not cust.empty:
    threshold = cust["Revenue"].quantile(.90)
    cust["Segment"] = "New / Single Order"
    cust.loc[cust["Orders"] >= 2, "Segment"] = "Repeat Customer"
    cust.loc[(cust["Orders"] >= 2) & (cust["Revenue"] >= threshold), "Segment"] = "High Value Customer"
    if segment != "All":
        df = df[df["CustomerID"].isin(cust.loc[cust["Segment"] == segment, "CustomerID"])]
        cust = cust[cust["Segment"] == segment].copy()

# Transaction statuses are inferred, not verified source labels.
tx["Status"] = "Completed"
tx.loc[tx["InvoiceNo"].str.startswith("C"), "Status"] = "Cancelled"
tx.loc[(tx["Quantity"] < 0) & (~tx["InvoiceNo"].str.startswith("C")), "Status"] = "Possible Return"
# Apply order status filter using transaction-level data
if status_filter != "All":
    df = tx[tx["Status"] == status_filter].copy()

    # Calculate signed transaction value
    df["Revenue"] = (df["Quantity"] * df["UnitPrice"]).abs()

    # Add inferred product category
    df["ProductCategory"] = df["Description"].apply(
        category_from_description
    )
def compact(fig, height=190, legend=False):
    fig.update_layout(height=height, margin=dict(l=7,r=7,t=25,b=7),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#d9e8f8",size=8), showlegend=legend,
        coloraxis_showscale=False)
    fig.update_xaxes(gridcolor="#142b42", zerolinecolor="#24435e")
    fig.update_yaxes(gridcolor="#142b42", zerolinecolor="#24435e")
    return fig


# Header
st.markdown(f"""
<div style="display:flex;align-items:center;justify-content:space-between;
gap:14px;padding:5px 7px 20px;border-bottom:1px solid #14324d;width:100%">

 <div style="display:flex;align-items:center;gap:14px;flex:1;min-width:0">

  <div style="width:145px;min-width:145px;height:55px;
  display:flex;align-items:center;justify-content:center;
  border:1px solid #174362;border-radius:9px;background:#0b1d32">
   <div style="font-size:25px;margin-right:7px">📊</div>
   <div style="line-height:1.2">
    <div style="font-size:16px;font-weight:800;color:#60a5fa">RETAIL</div>
    <div style="font-size:9px;color:#9bb3cc;letter-spacing:1px">INTELLIGENCE</div>
   </div>
  </div>

  <div style="flex:1;min-width:0">
   <div style="font-size:22px;font-weight:800;white-space:nowrap">
    GenAI-Powered
    <span style="background:linear-gradient(90deg,#c084fc,#60a5fa);
    -webkit-background-clip:text;color:transparent">
    Business Intelligence Copilot</span>
   </div>
   <div style="font-size:11px;color:#9bb3cc;margin-top:5px">
    E-Commerce Sales Analytics | UCI Online Retail Dataset
   </div>
  </div>

 </div>

 <div style="font-size:11px;color:#b8cce2;white-space:nowrap">
  ▣ Overview　 ♧ Sales　 ♢ Products　 ♙ Customers　 ◎ Geography　 ✧ AI Insights
 </div>

 <div style="border:1px solid #174362;background:#0b1d32;
 border-radius:7px;padding:9px;font-size:11px;white-space:nowrap">
  ▦ {dates[0]:%d %b %Y} – {dates[1]:%d %b %Y}
 </div>

</div>
""", unsafe_allow_html=True)

st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)


revenue = df["Revenue"].sum()
orders = df["InvoiceNo"].nunique()
customers = df["CustomerID"].nunique()
products = df["StockCode"].nunique()
invoice_revenue = df.groupby("InvoiceNo")["Revenue"].sum()
aov = invoice_revenue.mean() if len(invoice_revenue) else 0

# Main center dashboard and fixed right assistant column
st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

center, assistant = st.columns([3.85, 1.42], gap="small")
with center:
    kpis = st.columns(5, gap="small")
    if status_filter == "Cancelled":
        revenue_title = "Cancelled Transaction Value"
    elif status_filter == "Possible Return":
        revenue_title = "Possible Return Value"
    else:
        revenue_title = "Total Revenue"
    cards = [
       (f"💰 {revenue_title}", f"£{revenue:,.2f}", "#10b981"),
        ("🛒 Total Orders", f"{orders:,}", "#c084fc"),
        ("👥 Total Customers", f"{customers:,}", "#0ea5e9"),
        ("⬡ Total Products", f"{products:,}", "#f59e0b"),
        ("◉ Avg. Order Value", f"£{aov:,.2f}", "#d946ef")
    ]
    for col, (label, value, accent) in zip(kpis, cards):
        with col:
            st.markdown(f"""<div style="height:77px;background:#0b1c30;border:1px solid #16415f;border-top:2px solid {accent};border-radius:9px;padding:8px">
            <div style="font-size:10px;color:#a9c2dc">{label}</div><div style="font-size:20px;font-weight:800;margin-top:8px">{value}</div>
            <div style="font-size:9px;color:#20d6a0">● Filtered dataset</div></div>""", unsafe_allow_html=True)

    # Top analytics row
    st.markdown("<div style='height:25px'></div>", unsafe_allow_html=True)
    trend_col, map_col = st.columns([2.1, 1], gap="small")
    with trend_col:

        if "monthly_chart_limit" not in st.session_state:
            st.session_state["monthly_chart_limit"] = 12

        st.markdown(
            f"**📈 Sales & Orders Trend — Last {st.session_state['monthly_chart_limit']} Months**"
        )
        if not df.empty:
            t = df.copy()
            t["Month"] = t["InvoiceDate"].dt.to_period("M").dt.to_timestamp()
            m = (
                t.groupby("Month")
                .agg(Revenue=("Revenue", "sum"), Orders=("InvoiceNo", "nunique"))
                .reset_index()
                .sort_values("Month")
                .tail(st.session_state["monthly_chart_limit"])
            )
            fig = make_subplots(specs=[[{"secondary_y":True}]])
            fig.add_trace(go.Bar(x=m["Month"],y=m["Revenue"],name="Revenue",marker_color="#1687e8",opacity=.75),secondary_y=False)
            fig.add_trace(go.Scatter(x=m["Month"],y=m["Orders"],name="Orders",mode="lines+markers",line=dict(color="#a855f7",width=2),marker=dict(size=5)),secondary_y=True)
            compact(fig,190,True)
            fig.update_layout(legend=dict(orientation="h",y=1.12,x=.02))
            fig.update_yaxes(title_text="Revenue",title_font_size=8,secondary_y=False)
            fig.update_yaxes(title_text="Orders",title_font_size=8,secondary_y=True)
            st.plotly_chart(fig,use_container_width=True,config={"displayModeBar":False})
        else: st.info("No sales for selected filters.")
    with map_col:
                # Initialize AI-controlled country chart limit
        if "country_chart_limit" not in st.session_state:
            st.session_state["country_chart_limit"] = 10

        st.markdown(
            f"**🌍 Top {st.session_state['country_chart_limit']} Countries by Revenue**"
        )

        if not df.empty:
            geo = (
                df.groupby("Country", as_index=False)["Revenue"]
                .sum()
                .nlargest(
                    st.session_state["country_chart_limit"],
                    "Revenue"
                )
            )

            fig = px.choropleth(
                geo,
                locations="Country",
                locationmode="country names",
                color="Revenue",
                color_continuous_scale=[
                    "#0b2945",
                    "#0878c9",
                    "#22d3ee"
                ],
                hover_name="Country"
            )

            compact(fig, 190)

            fig.update_geos(
                bgcolor="rgba(0,0,0,0)",
                showframe=False,
                showcoastlines=False,
                countrycolor="#183a58"
            )

            st.plotly_chart(
                fig,
                use_container_width=True,
                config={"displayModeBar": False}
            )

        else:
            st.info("No country data.")
    # Middle row
    # AI-controlled product chart limit
    if "product_chart_limit" not in st.session_state:
        st.session_state["product_chart_limit"] = 10

    # AI-controlled country chart limit
    if "country_chart_limit" not in st.session_state:
        st.session_state["country_chart_limit"] = 10
        # AI-controlled monthly chart limit
    if "monthly_chart_limit" not in st.session_state:
        st.session_state["monthly_chart_limit"] = 12

    cat_col, prod_col, seg_col = st.columns([1.1,1.1,1],gap="small")
    with cat_col:
        st.markdown("**🛍️ Sales by Product Category**")
        if not df.empty:
            d = df.groupby("ProductCategory",as_index=False)["Revenue"].sum().nlargest(8,"Revenue").sort_values("Revenue")
            fig = px.bar(d,x="Revenue",y="ProductCategory",orientation="h",color="Revenue",color_continuous_scale=["#7c2d12","#f59e0b"])
            compact(fig,190); fig.update_layout(yaxis_title="",xaxis_title="")
            st.plotly_chart(fig,use_container_width=True,config={"displayModeBar":False})
        else: st.info("No category data.")
    with prod_col:
        st.markdown(f"**🏆 Top {st.session_state['product_chart_limit']} Products by Revenue**")
        if not df.empty:
            d = (
    df.groupby("Description", as_index=False)["Revenue"]
    .sum()
    .nlargest(st.session_state["product_chart_limit"], "Revenue")
    .sort_values("Revenue")
)
            fig = px.bar(d,x="Revenue",y="Description",orientation="h",color="Revenue",color_continuous_scale=["#047857","#34d399"])
            compact(fig,190); fig.update_layout(yaxis_title="",xaxis_title="")
            st.plotly_chart(fig,use_container_width=True,config={"displayModeBar":False})
        else: st.info("No product data.")
    with seg_col:
        st.markdown("**👥 Customer Segment Analysis**")
        if not cust.empty:
            d = cust["Segment"].value_counts().rename_axis("Segment").reset_index(name="Customers")
            fig = px.pie(d,names="Segment",values="Customers",hole=.62,color="Segment",
                color_discrete_map={"New / Single Order":"#0ea5e9","Repeat Customer":"#8b5cf6","High Value Customer":"#f59e0b"})
            compact(fig,190,True); fig.update_layout(legend=dict(font_size=8))
            st.plotly_chart(fig,use_container_width=True,config={"displayModeBar":False})
        else: st.info("No identified customers.")

    # Bottom row
    country_month_col, status_col = st.columns([1.8,1],gap="small")
    with country_month_col:
        st.markdown("**🌐 Monthly Revenue by Country (Top 5)**")
        if not df.empty:
            top5 = df.groupby("Country")["Revenue"].sum().nlargest(5).index
            d = df[df["Country"].isin(top5)].copy()
            d["Month"] = d["InvoiceDate"].dt.to_period("M").dt.to_timestamp()
            d = d.groupby(["Month","Country"],as_index=False)["Revenue"].sum()
            fig = px.line(d,x="Month",y="Revenue",color="Country",markers=True)
            compact(fig,175,True); fig.update_layout(legend=dict(orientation="h",y=1.15,font_size=8),xaxis_title="",yaxis_title="")
            st.plotly_chart(fig,use_container_width=True,config={"displayModeBar":False})
        else: st.info("No monthly country data.")
    with status_col:
        st.markdown("**📦 Order Status Distribution**")
        if not tx.empty:
            tx["Status"] = "Completed"
            tx.loc[tx["InvoiceNo"].str.startswith("C"),"Status"] = "Cancelled"
            tx.loc[(tx["Quantity"]<0)&(~tx["InvoiceNo"].str.startswith("C")),"Status"] = "Possible Return"
            d = tx.groupby("Status")["InvoiceNo"].nunique().reset_index(name="Orders")
            fig = px.pie(d,names="Status",values="Orders",hole=.62,color="Status",
                color_discrete_map={"Completed":"#10b981","Cancelled":"#ef4444","Possible Return":"#f59e0b"})
            compact(fig,175,True); fig.update_layout(legend=dict(font_size=8))
            st.plotly_chart(fig,use_container_width=True,config={"displayModeBar":False})
        else: st.info("No transaction status data.")


with assistant:
    st.markdown("""<div style="background:linear-gradient(145deg,#101b4b,#111b36);border:1px solid #5141b8;border-radius:10px;padding:11px">
    <div style="font-size:16px;font-weight:800;color:#d9d5ff">🤖 AI Business Assistant</div>
    <div style="font-size:10px;color:#a8b7d4">Powered by Gemini AI · Live business data</div>
    </div>""", unsafe_allow_html=True)

    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)

    # Build a compact summary from the currently filtered dashboard data
    ai_context = {
        "currency": "GBP (£)",
        "date_range": [
            str(dates[0]),
            str(dates[1])
        ],
        "filters": {
            "country": country,
            "category": category,
            "stock_code": stock,
            "customer_segment": segment,
            "order_status": status_filter
        },
        "kpis": {
            "revenue_gbp": round(float(revenue), 2),
            "orders": int(orders),
            "identified_customers": int(customers),
            "products": int(products),
            "average_order_value_gbp": round(float(aov), 2)
        },
        "top_countries": [],
        "top_products": [],
        "category_performance": [],
        "monthly_revenue": [],
        "customer_segments": {},
        "transaction_status": {}
    }

    if not df.empty:
        top_countries = (
            df.groupby("Country")["Revenue"]
            .sum()
            .nlargest(5)
        )
        ai_context["top_countries"] = [
            {"country": str(k), "revenue_gbp": round(float(v), 2)}
            for k, v in top_countries.items()
        ]

        top_products = (
            df.groupby("Description")["Revenue"]
            .sum()
            .nlargest(5)
        )
        ai_context["top_products"] = [
            {"product": str(k), "revenue_gbp": round(float(v), 2)}
            for k, v in top_products.items()
        ]

        category_sales = (
            df.groupby("ProductCategory")["Revenue"]
            .sum()
            .nlargest(8)
        )
        ai_context["category_performance"] = [
            {"category": str(k), "revenue_gbp": round(float(v), 2)}
            for k, v in category_sales.items()
        ]

        monthly_sales = df.copy()
        monthly_sales["Month"] = (
            monthly_sales["InvoiceDate"]
            .dt.to_period("M").astype(str)
        )
        monthly = (
            monthly_sales.groupby("Month")["Revenue"]
            .sum().sort_index()
        )
        ai_context["monthly_revenue"] = [
            {"month": str(k), "revenue_gbp": round(float(v), 2)}
            for k, v in monthly.items()
        ]
            # Revenue Anomaly Detection
    if len(monthly) >= 3:
        revenue_mean = monthly.mean()
        revenue_std = monthly.std()

        if revenue_std > 0:
            monthly_zscore = (
                (monthly - revenue_mean) / revenue_std
            )

            revenue_anomalies = monthly_zscore[
                monthly_zscore.abs() >= 2
            ]

            ai_context["revenue_anomalies"] = [
                {
                    "month": str(k),
                    "revenue_gbp": round(float(monthly[k]), 2),
                    "z_score": round(float(v), 2)
                }
                for k, v in revenue_anomalies.items()
            ]
        else:
            ai_context["revenue_anomalies"] = []
    else:
        ai_context["revenue_anomalies"] = []

    if not cust.empty and "Segment" in cust.columns:
        ai_context["customer_segments"] = {
            str(k): int(v)
            for k, v in cust["Segment"].value_counts().items()
        }

    if not tx.empty and "Status" in tx.columns:
        ai_context["transaction_status"] = {
            str(k): int(v)
            for k, v in tx.groupby("Status")["InvoiceNo"].nunique().items()
        }

    st.markdown("**Ask your business question**")

    prompts = [
        "Which products have the highest revenue?",
        "Which country contributes the most sales?",
        "How are monthly sales changing?"
    ]

    for i, prompt in enumerate(prompts):
        if st.button(prompt, key=f"prompt_{i}", use_container_width=True):
            st.session_state["copilot_question"] = prompt

    question = st.text_input(
        "Business question",
        key="copilot_question",
        placeholder="Ask about sales, customers, products..."
    )

    if st.button("✨ Ask Gemini", use_container_width=True):
        if not question.strip():
            st.warning("Please enter a business question.")

        elif gemini_client is None:
            st.error("Gemini API key not found. Check your .env file.")

        else:
  
            system_instruction = """
You are an expert e-commerce business intelligence analyst
and dashboard controller.

Use ONLY the dashboard data provided.

Return ONLY valid JSON in this exact format:
{
    "answer": "A concise answer to the user's question.",
    "action": "set_product_limit",
    "limit": 5
}

Rules:
1. Never invent figures or business facts.
2. Use GBP (£) for monetary values.
3. If the user asks to show Top N products, use:
   action = "set_product_limit"
   limit = N
4. If the user asks to show Top N countries, use:
   action = "set_country_limit"
   limit = N
5. If the user asks to show the last N months of sales,
   use:
   action = "set_monthly_limit"
   limit = N
6. Valid product limits are between 1 and 20.
7. Valid country limits are between 1 and 20.
8. Valid monthly limits are between 1 and 24.
9. If the user is not requesting a dashboard change, use:
   action = "none"
   limit = 10
10. Respect active dashboard filters.
11 Keep the answer concise.
12. Return JSON only. No Markdown or code fences.
13. Keep answers concise and use bullet points where useful.
14. If the user asks for business recommendations,
    provide 3 actionable recommendations.

15. Base every recommendation ONLY on the provided dashboard data.

16. Support each recommendation with relevant figures
    from the dashboard wherever available.

17. Explain the business opportunity or risk behind
    each recommendation. Never invent causes or predictions.
18. Never claim that a product is high-margin,
    profitable or high-profit unless profit or margin
    data is explicitly available.
19. Format business recommendations as:
    - Opportunity / Risk
    - Supporting Evidence
    - Recommended Action
    - Expected Business Benefit
20. Clearly distinguish observed facts from
    suggested actions and expected benefits.
21. If the user asks about revenue anomalies,
    unusual sales patterns or abnormal revenue,
    analyse the revenue_anomalies data provided.

22. Explain the affected month, revenue amount and
    z_score wherever available.

23. If no anomalies are detected, clearly state that
    no significant revenue anomalies were detected.

24. Never invent anomalies or assume their causes.
"""

            prompt_text = f"""
DASHBOARD DATA:
{json.dumps(ai_context, ensure_ascii=False, default=str)}

USER QUESTION:
{question}
"""

            try:
                with st.spinner("Gemini is analysing your business data..."):
                    response = gemini_client.models.generate_content(
                        model=GEMINI_MODEL,
                        contents=system_instruction + "\n\n" + prompt_text
                    )

                raw_response = response.text.strip()

                if raw_response.startswith("```"):
                    raw_response = raw_response.replace("```json", "").replace("```", "").strip()

                result = json.loads(raw_response)

                answer = result.get("answer", "No answer returned.")
                action = result.get("action", "none")
                limit = result.get("limit", 10)

                
                st.session_state["copilot_answer"] = answer

                if "recommendation" in question.lower():
                    st.session_state["ai_recommendations"] = answer

                if action == "set_product_limit":
                    limit = int(limit)

                    if 1 <= limit <= 20:
                        st.session_state["product_chart_limit"] = limit
                        st.rerun()
                    else:
                        st.warning("Please request between 1 and 20 products.")
                elif action == "set_country_limit":
                    limit = int(limit)

                    if 1 <= limit <= 20:
                        st.session_state["country_chart_limit"] = limit
                        st.rerun()
                    else:
                        st.warning("Please request between 1 and 20 countries.")
                elif action == "set_monthly_limit":
                    limit = int(limit)

                    if 1 <= limit <= 24:
                        st.session_state["monthly_chart_limit"] = limit
                        st.rerun()
                    else:
                        st.warning("Please request between 1 and 24 months.")
            except (json.JSONDecodeError, ValueError, TypeError):
                st.error("Gemini returned an invalid response.")

            except Exception as e:
                st.error(f"Gemini request failed: {e}")

    if st.session_state.get("copilot_answer"):
        st.markdown("**🤖 Gemini Business Insights**")
        st.markdown(st.session_state["copilot_answer"])
    if st.session_state.get("ai_recommendations"):
        st.markdown("---")
        st.markdown("### 💡 AI Business Recommendations")
        st.markdown(st.session_state["ai_recommendations"])

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    st.markdown("**Key Metrics Comparison**")

    if not df.empty:
        d = df.copy()
        d["Month"] = d["InvoiceDate"].dt.to_period("M").astype(str)
        monthly = d.groupby("Month")["Revenue"].sum().tail(2)

        if len(monthly) == 2:
            fig = px.bar(
                x=monthly.index,
                y=monthly.values,
                color=monthly.index,
                color_discrete_sequence=["#1687e8", "#ec4899"]
            )
            compact(fig, 125)
            fig.update_layout(
                showlegend=False,
                xaxis_title="",
                yaxis_title=""
            )
            st.plotly_chart(
                fig,
                use_container_width=True,
                config={"displayModeBar": False}
            )

            delta = (
                (monthly.iloc[-1] - monthly.iloc[-2])
                / abs(monthly.iloc[-2]) * 100
                if monthly.iloc[-2] else 0
            )
            st.caption(f"Latest month vs previous month: {delta:+.1f}%")



# Revenue Anomaly Visualization
st.markdown("---")
st.markdown("### 🚨 Revenue Anomaly Detection")
st.caption("Unusual monthly revenue patterns identified using statistical analysis.")

anomalies = ai_context.get("revenue_anomalies", [])

if anomalies:
    anomaly_df = pd.DataFrame(anomalies)
    anomaly_df["month"] = pd.to_datetime(anomaly_df["month"]).dt.strftime("%b %Y")

    fig = px.bar(
        anomaly_df,
        x="month",
        y="revenue_gbp",
        hover_data=["z_score"],
        text="revenue_gbp",
        color_discrete_sequence=["#ef4444"]
    )

    fig.update_traces(
    texttemplate="£%{y:,.0f}",
    textposition="outside",
    width=0.10
    )

    fig.update_layout(
        height=300,
        template="plotly_dark",
        xaxis_title="Month",
        yaxis_title="Revenue (£)",
        showlegend=False
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displayModeBar": False}
    )

    st.caption("Anomaly threshold: Z-score ≥ +2 or ≤ -2.")

else:
    st.success("No significant revenue anomalies detected in the selected data.")

st.markdown("<hr>",unsafe_allow_html=True)
footer=st.columns(7)
for c,label in zip(footer,["✧ Key Insights","▤ Detailed Analysis","♙ Customer Insights","◎ Geographic Insights","♢ Product Insights","▣ Executive Summary","⇩ Export Report"]):
    with c: st.button(label,use_container_width=True,key="footer_"+label)

st.caption("UCI Online Retail dataset. Product categories are inferred from descriptions. Order statuses are inferred from cancellation invoice prefixes and negative quantities. Revenue uses the positive-sales analysis file.")