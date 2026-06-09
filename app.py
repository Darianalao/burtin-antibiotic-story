import streamlit as st
import pandas as pd
import altair as alt

st.set_page_config(page_title="The Gram Divide", layout="wide")

# Load data
url = "https://cdn.jsdelivr.net/npm/vega-datasets@1/data/burtin.json"
df = pd.read_json(url)

# Convert data from wide format to long format
long_df = df.melt(
    id_vars=["Bacteria", "Gram_Staining", "Genus"],
    value_vars=["Penicillin", "Streptomycin", "Neomycin"],
    var_name="Antibiotic",
    value_name="MIC"
)

# Sidebar filters
st.sidebar.header("Explore the Data")

selected_antibiotics = st.sidebar.multiselect(
    "Choose antibiotics",
    ["Penicillin", "Streptomycin", "Neomycin"],
    default=["Penicillin", "Streptomycin", "Neomycin"]
)

selected_gram = st.sidebar.multiselect(
    "Choose Gram staining",
    ["positive", "negative"],
    default=["positive", "negative"]
)

filtered = long_df[
    (long_df["Antibiotic"].isin(selected_antibiotics)) &
    (long_df["Gram_Staining"].isin(selected_gram))
]

# Title section
st.title("The Gram Divide")
st.subheader("Why antibiotic effectiveness changes across bacteria")

st.markdown("""
### Main Narrative

This data story explores one main idea:

### **Antibiotic effectiveness is not only about the drug. It also depends on the type of bacteria being treated.**

Burtin’s dataset measures **minimum inhibitory concentration**, or **MIC**, for three antibiotics:
Penicillin, Streptomycin, and Neomycin.

A **lower MIC** means the antibiotic was more effective because less of the drug was needed to stop bacterial growth.
A **higher MIC** means the bacteria were more resistant.
""")

st.divider()

if filtered.empty:
    st.error("Please select at least one antibiotic and one Gram staining type from the sidebar.")
    st.stop()

# ---------------- GRAPH 1 ----------------
st.header("1. First Look: Antibiotic Effectiveness Varies Widely")

st.markdown("""
The first step is to explore the full dataset.

Each circle represents one bacteria and antibiotic combination. This chart shows that effectiveness is not the same across all bacteria. Some bacteria were stopped with very small antibiotic concentrations, while others required much larger amounts.

This introduces the main question of the story: **what explains this difference?**
""")

legend_selection = alt.selection_point(fields=["Gram_Staining"], bind="legend")

chart1 = alt.Chart(filtered).mark_circle(size=230).encode(
    x=alt.X("Antibiotic:N", title="Antibiotic"),
    y=alt.Y("MIC:Q", title="MIC, lower is better"),
    color=alt.Color("Gram_Staining:N", title="Gram staining"),
    shape=alt.Shape("Gram_Staining:N", title="Gram staining"),
    opacity=alt.condition(legend_selection, alt.value(1), alt.value(0.18)),
    tooltip=["Bacteria", "Gram_Staining", "Antibiotic", "MIC"]
).add_params(
    legend_selection
).properties(
    title="MIC Values Across Antibiotics and Bacteria",
    height=500
)

st.altair_chart(chart1, use_container_width=True)

st.info("""
Storytelling features used: **highlighting** and **redundant encoding**.  
Gram staining is shown by both color and shape, so the viewer can identify the groups more easily.
""")

st.markdown("""
The chart reveals a wide spread of MIC values. This means antibiotic effectiveness changes greatly depending on the bacteria being tested.
The color and shape patterns suggest that Gram staining may be an important reason for this variation.
""")

st.divider()

# ---------------- GRAPH 2 ----------------
st.header("2. The Gram Divide Becomes Clear")

st.markdown("""
To test the main narrative, the next chart separates bacteria by Gram staining.

This chart uses **faceting**, which places Gram-positive and Gram-negative bacteria in separate panels. This creates a stronger visual hierarchy because the reader can compare the two groups side by side instead of trying to separate them in one crowded chart.
""")

avg_df = filtered.groupby(
    ["Gram_Staining", "Antibiotic"],
    as_index=False
)["MIC"].mean()

base_chart2 = alt.Chart(avg_df).mark_bar(size=60).encode(
    x=alt.X("Antibiotic:N", title="Antibiotic"),
    y=alt.Y("MIC:Q", title="Average MIC, lower is better"),
    color=alt.Color("Antibiotic:N", title="Antibiotic"),
    tooltip=["Gram_Staining", "Antibiotic", alt.Tooltip("MIC:Q", format=".2f")]
).properties(
    width=360,
    height=420
)

chart2 = base_chart2.facet(
    column=alt.Column("Gram_Staining:N", title="Gram staining")
).properties(
    title="Average MIC by Gram Type"
)

st.altair_chart(chart2)

st.success("""
Main insight: Gram-negative bacteria usually have higher MIC values, meaning they were harder to inhibit.
""")

st.markdown("""
This is the central point of the data story. The data suggests that bacterial type matters.
The strongest pattern is not just that one antibiotic is better than another, but that Gram-negative bacteria tend to resist treatment more strongly.
""")

st.divider()

# ---------------- GRAPH 3 ----------------
st.header("3. Even the Best Antibiotic Has Limits")

st.markdown("""
The next chart ranks the antibiotics by their median MIC.

The median is used because extreme resistance values can make the average misleading. This chart helps identify which antibiotic performed best overall while still staying connected to the main story.
""")

median_df = filtered.groupby(
    "Antibiotic",
    as_index=False
)["MIC"].median()

chart3_bars = alt.Chart(median_df).mark_bar(size=70).encode(
    x=alt.X("Antibiotic:N", sort="y", title="Antibiotic"),
    y=alt.Y("MIC:Q", title="Median MIC, lower is better"),
    color=alt.Color("Antibiotic:N", legend=None),
    tooltip=["Antibiotic", alt.Tooltip("MIC:Q", format=".2f")]
).properties(
    title="Overall Antibiotic Performance by Median MIC",
    height=420
)

chart3_text = alt.Chart(median_df).mark_text(
    dy=-10,
    fontSize=16
).encode(
    x=alt.X("Antibiotic:N", sort="y"),
    y="MIC:Q",
    text=alt.Text("MIC:Q", format=".2f")
)

st.altair_chart(chart3_bars + chart3_text, use_container_width=True)

st.warning("""
Neomycin has the lowest median MIC, making it the strongest overall antibiotic in this dataset.
""")

st.markdown("""
However, this does not end the story. Even if Neomycin performs best overall, some bacteria still show high resistance.
This supports the main narrative because antibiotic success depends on both the drug and the bacteria.
""")

st.divider()

# ---------------- GRAPH 4 ----------------
st.header("4. Resistant Bacteria Show Why the Divide Matters")

st.markdown("""
The final chart focuses on the most resistant bacteria and antibiotic combinations.

These are the cases where antibiotics performed the worst. This chart includes a reference line to guide interpretation and make the high-resistance cases easier to identify.
""")

top_resistant = filtered.sort_values("MIC", ascending=False).head(12)

outliers = alt.Chart(top_resistant).mark_bar(size=22).encode(
    x=alt.X("MIC:Q", title="MIC, lower is better"),
    y=alt.Y("Bacteria:N", sort="-x", title="Bacteria"),
    color=alt.Color("Gram_Staining:N", title="Gram staining"),
    tooltip=["Bacteria", "Gram_Staining", "Antibiotic", "MIC"]
).properties(
    title="Most Resistant Bacteria-Antibiotic Combinations",
    height=500
)

rule_data = pd.DataFrame({
    "MIC": [10],
    "label": ["High resistance threshold"]
})

rule = alt.Chart(rule_data).mark_rule(
    strokeDash=[6, 4],
    size=3
).encode(
    x="MIC:Q"
)

label = alt.Chart(rule_data).mark_text(
    align="left",
    dx=8,
    dy=-210,
    fontSize=14
).encode(
    x="MIC:Q",
    text="label:N"
)

chart4 = outliers + rule + label

st.altair_chart(chart4, use_container_width=True)

st.info("""
Storytelling feature used: **annotation**.  
The dashed reference line helps the viewer understand where resistance becomes especially high.
""")

st.markdown("""
This final view reinforces the story. The most resistant cases show that antibiotic effectiveness cannot be understood from one number alone.
The biological type of bacteria helps explain why some bacteria were much harder to treat.
""")

st.divider()

# Final conclusion
st.header("Conclusion")

st.markdown("""
Burtin’s antibiotic dataset shows that antibiotic effectiveness varies widely across bacteria.

The main narrative of this data story is that **Gram staining helps explain antibiotic resistance**.
Gram-negative bacteria generally required higher MIC values, which means they were harder to inhibit.
Neomycin was the strongest overall antibiotic, but the outlier chart shows that even strong antibiotics can struggle against resistant bacteria.

Using a magazine-style format allowed the story to build step by step:
first by showing variation, then revealing the Gram divide, then comparing antibiotics, and finally highlighting the most resistant cases.
""")