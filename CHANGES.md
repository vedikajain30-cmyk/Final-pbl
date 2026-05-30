# LocalStock Dashboard — Improvisation Log (v2.0)

## New Pages Added

### 🔍 Data Explorer (`page_explorer.py`)
- **Interactive multi-filter panel**: filter by City, Gender, Age Group, Income Range, Occupation, Payment Method, Interest Status, and Persona all at once.
- **Live KPI delta cards**: all key metrics (Interest Rate, UPI %, App Willingness %, Udhaar %) update in real-time as filters change and show delta vs the overall baseline.
- **Filtered charts**: Occupation breakdown, Spend Distribution, Interest by Age, and Category Penetration — all scoped to the current filter selection.
- **Raw data preview table** for the filtered segment (first 300 rows shown).
- **Download filtered data as CSV** button — export any custom segment.

### 📈 Deep Insights (`page_insights.py`)
Three tabs:
1. **Correlation Heatmap** — Pearson correlation between all 32 encoded features; annotated cells; table of top 10 correlated pairs.
2. **Compare Two Groups** — Pick any categorical variable (Gender, Income Pattern, App Willingness, etc.) and compare two of its values side-by-side across 6 key metrics with a grouped bar chart.
3. **Interest Drivers** — Grouped bar chart + sortable table showing the mean encoded value per feature for Interested vs Not Interested respondents — instantly reveals which features drive conversion.

---

## Improvements to Existing Pages

### 📊 Executive Overview (`page_overview.py`)
- **Auto-Generated Key Insights banner**: three insight pills automatically computed — best city, best occupation, and UPI uplift vs cash users.
- **Two new charts**: Interest Rate by Discount Sensitivity and Interest Rate by Shopping Frequency.
- **Export section**: Download the full raw CSV or a plain-text executive summary report directly from the dashboard.

### 🗺️ City & Market Targeting (`page_city_targeting.py`)
- **Live city search box**: type any city name to filter the market opportunity scatter plot instantly.

### `app.py` — Main App
- **Dark / Light mode toggle button** in the sidebar — switches the entire sidebar and metric card backgrounds.
- **KPI metric cards** now have a coloured top border (blue) and a hover shadow — better visual hierarchy.
- **Two new navigation items**: Data Explorer and Deep Insights added to the sidebar.
- Version bumped to **v2.0** in sidebar caption.

### `requirements.txt`
- Added `streamlit>=1.32.0` version floor (needed for `st.container(border=True)` used in existing pages).

---

## How to Run

```bash
pip install -r requirements.txt
streamlit run app.py
```
