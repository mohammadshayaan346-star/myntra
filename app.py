import streamlit as st
import pandas as pd
from pathlib import Path

st.set_page_config(page_title="Myntra StyleIQ", page_icon="👗", layout="wide")

DATA_PATH = Path(__file__).parent / "sample_products.csv"

@st.cache_data
def load_products():
    return pd.read_csv(DATA_PATH)

products = load_products()

st.markdown("""
<style>
.block-container {padding-top: 1.5rem; max-width: 1200px;}
.hero {padding: 28px; border-radius: 22px; background: linear-gradient(115deg,#ffe2f0,#fff0e8 55%,#eee8ff);}
.hero h1 {font-size: 2.6rem; margin: 0; color:#191326;}
.hero p {font-size:1.1rem; color:#51465c; margin-bottom:0;}
.pill {display:inline-block; padding:6px 12px; border-radius:20px; background:#fff; margin:4px; font-size:0.9rem;}
.product {padding:15px; border:1px solid #eee; border-radius:15px; margin-bottom:10px; background:white;}
.price {font-size:1.25rem; font-weight:700; color:#d62975;}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
  <div class="pill">✨ AI-INSPIRED PERSONAL STYLIST</div>
  <h1>StyleIQ</h1>
  <p>Your occasion, your budget, your style — one smarter outfit.</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.header("🧬 Your Fashion DNA")
    style = st.selectbox("Choose your style", ["Casual", "Streetwear", "Minimal", "Traditional", "Formal"])
    gender = st.selectbox("Shop for", ["All", "Men", "Women"])
    favourite_colour = st.selectbox("Favourite colour", ["Any", "Black", "White", "Blue", "Pink", "Beige", "Green"])
    budget = st.slider("Total outfit budget (₹)", 500, 10000, 2500, 100)
    st.caption("Demo profile: preferences stay in this session.")

st.subheader("🎯 What are you dressing for?")
occasion = st.selectbox("Select an occasion", [
    "College", "Interview", "Wedding", "Birthday party", "Festival", "Office", "Casual outing"
])
vibe = st.selectbox("Choose the look you want", ["Comfortable", "Trendy", "Elegant", "Bold"])

# Lightweight demo rules: real product ranking can later be connected to Myntra catalog/API.
occasion_map = {
    "College": ["Casual", "Streetwear", "Minimal"],
    "Interview": ["Formal", "Minimal"],
    "Wedding": ["Traditional", "Formal"],
    "Birthday party": ["Streetwear", "Casual", "Formal"],
    "Festival": ["Traditional", "Casual"],
    "Office": ["Formal", "Minimal"],
    "Casual outing": ["Casual", "Minimal", "Streetwear"],
}

def recommend_outfit():
    candidates = products.copy()
    if gender != "All":
        candidates = candidates[candidates["gender"].isin([gender, "All"])]
    candidates = candidates[
        candidates["style"].isin(occasion_map[occasion]) |
        (candidates["style"] == style)
    ]
    if favourite_colour != "Any":
        candidates = candidates[
            (candidates["colour"] == favourite_colour) | (candidates["colour"] == "Any")
        ]
    # Pick one item from each outfit category, keeping total under budget.
    category_order = ["Top", "Bottom", "Footwear", "Accessory"]
    chosen, total = [], 0
    for cat in category_order:
        pool = candidates[candidates["category"] == cat].sort_values("price")
        pool = pool[pool["price"] + total <= budget]
        if not pool.empty:
            # Prioritize the selected style, then affordability.
            pool = pool.assign(style_match=(pool["style"] == style).astype(int))
            item = pool.sort_values(["style_match", "price"], ascending=[False, True]).iloc[0]
            chosen.append(item)
            total += int(item["price"])
    return pd.DataFrame(chosen), total

if st.button("✨ Create my outfit", type="primary", use_container_width=True):
    outfit, total = recommend_outfit()
    st.session_state["outfit"] = outfit
    st.session_state["total"] = total

if "outfit" in st.session_state:
    outfit = st.session_state["outfit"]
    total = st.session_state["total"]
    st.divider()
    st.subheader("🪄 Your StyleIQ outfit")
    if outfit.empty:
        st.warning("No matching demo products found. Try a higher budget or choose Any colour.")
    else:
        cols = st.columns(len(outfit))
        for col, (_, item) in zip(cols, outfit.iterrows()):
            with col:
                st.markdown(f"""
                <div class="product">
                  <div style="font-size:2.4rem">{item['emoji']}</div>
                  <b>{item['name']}</b><br>
                  <span>{item['category']} · {item['colour']}</span>
                  <div class="price">₹{int(item['price'])}</div>
                  <small>{item['style']} style</small>
                </div>
                """, unsafe_allow_html=True)
        st.metric("Estimated outfit total", f"₹{total}", f"₹{max(0, budget-total)} left")
        st.success(f"Style note: A {vibe.lower()} {occasion.lower()} look in your {style.lower()} preference.")
        st.caption("Products and prices are fictional demo data, not live Myntra listings.")

st.divider()
st.subheader("💬 Ask your stylist")
question = st.text_input("Try: “I need a comfortable college look under ₹1500”")
if st.button("Ask StyleIQ"):
    if question.strip():
        q = question.lower()
        if "budget" in q or "under" in q or "cheap" in q:
            response = f"I’ll keep the outfit within your selected budget of ₹{budget}. Choose an occasion above and tap Create my outfit."
        elif "wedding" in q or "traditional" in q:
            response = "For a wedding, try a traditional or elegant look. Select Wedding as your occasion and StyleIQ will assemble a coordinated outfit."
        elif "college" in q:
            response = "For college, comfort and repeat-wear value matter. Try Casual or Streetwear with comfortable footwear."
        else:
            response = f"For a {vibe.lower()} look, I recommend starting with your {style.lower()} style and selecting the occasion. I can then build a budget-aware outfit."
        st.info(response)
    else:
        st.warning("Type a question first.")

with st.expander("ℹ️ About this hackathon prototype"):
    st.write("""
    **What works:** fashion preference inputs, occasion-based filtering, colour preference,
    budget-aware outfit assembly, and a simple stylist chat demo.

    **What is simulated:** product catalog, recommendation intelligence, and chatbot responses.
    This prototype does not connect to Myntra, use a real AI model, process body photos, or perform
    virtual try-on. Those integrations would require approved APIs, consent, and additional development.
    """)
