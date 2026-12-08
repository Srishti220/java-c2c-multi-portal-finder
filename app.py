import pandas as pd
import streamlit as st
from io import BytesIO
from lead_sources import search_all_portals, PORTALS, DEFAULT_KEYWORDS

st.set_page_config(page_title="Multi-Portal Java C2C Lead Finder", page_icon="🔎", layout="wide")
st.title("🔎 Multi-Portal Java C2C Lead Finder")
st.caption("Search publicly indexed recruiter posts and job listings across multiple job portals")

with st.sidebar:
    st.header("Search settings")
    hours = st.selectbox("Posted within", [24, 12, 6, 48, 72], index=0,
                         format_func=lambda x: f"Last {x} hours")
    location = st.text_input("Location", "United States")
    keyword_text = st.text_area("Keywords (comma separated)", ", ".join(DEFAULT_KEYWORDS), height=120)
    selected = st.multiselect("Job portals", list(PORTALS.keys()), default=list(PORTALS.keys()))
    max_results = st.slider("Maximum results per portal", 5, 50, 20, 5)
    run = st.button("Search all selected portals", type="primary", use_container_width=True)

st.markdown("### Search coverage")
st.write("LinkedIn · Indeed · Dice · ZipRecruiter · Glassdoor · Monster · CareerBuilder · SimplyHired · Wellfound · Greenhouse · Lever · Ashby")
st.caption("Search requires Java Developer plus at least one of your selected keyword terms. Results are sourced from public search indexes.")

if "results" not in st.session_state:
    st.session_state.results = []
if "errors" not in st.session_state:
    st.session_state.errors = []

if run:
    terms = [x.strip() for x in keyword_text.split(",") if x.strip()]
    if not selected:
        st.warning("Select at least one portal.")
    elif not terms:
        st.warning("Enter at least one keyword.")
    else:
        try:
            with st.spinner(f"Searching {len(selected)} portals…"):
                rows, errors = search_all_portals(
                    hours=hours, max_results=max_results, keywords=terms,
                    location=location, selected_portals=selected
                )
            st.session_state.results = rows
            st.session_state.errors = errors
        except Exception as exc:
            st.error(f"Search failed: {exc}")
            st.session_state.results = []

for message in st.session_state.errors:
    st.warning(message)

rows = st.session_state.results
if rows:
    df = pd.DataFrame(rows)
    a, b, c = st.columns(3)
    a.metric("Unique results", len(df))
    b.metric("Portals represented", df["portal"].nunique())
    c.metric("Visible emails", int(df["emails"].fillna("").astype(str).str.len().gt(0).sum()))

    portal_filter = st.multiselect("Filter by portal", sorted(df["portal"].unique()))
    if portal_filter:
        df = df[df["portal"].isin(portal_filter)]
    query_filter = st.text_input("Search within results", placeholder="Recruiter, C2C, company, location…")
    if query_filter:
        mask = df.astype(str).apply(lambda col: col.str.contains(query_filter, case=False, na=False)).any(axis=1)
        df = df[mask]

    st.dataframe(
        df[["published", "portal", "title", "company", "location", "date_verified", "emails", "snippet", "url"]],
        use_container_width=True, hide_index=True,
        column_config={"url": st.column_config.LinkColumn("Open original listing")}
    )
    st.download_button("Download CSV", df.to_csv(index=False).encode("utf-8-sig"),
                       "java_c2c_multi_portal_leads.csv", "text/csv")
    excel = BytesIO()
    df.to_excel(excel, index=False)
    st.download_button("Download Excel", excel.getvalue(), "java_c2c_multi_portal_leads.xlsx",
                       "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
else:
    st.info("Choose your portals and click **Search all selected portals** to find public results.")

st.divider()
st.caption("Coverage note: this is a public-index search, not a direct authenticated feed from each portal. It cannot guarantee all listings, exact rolling 24-hour coverage, or recruiter contact details. Some portals restrict automated access or provide data only through approved partners. Always verify the original listing and respect each site's terms.")
