import streamlit as st
import pandas as pd
from gtts import gTTS

# MUST BE FIRST STREAMLIT CALL
st.set_page_config(page_title="Kisan AI Saathi", layout="wide")

DATA_PATH = "data/mandi_prices.csv"

# LOAD DATA
@st.cache_data
def load_df():
    df = pd.read_csv(DATA_PATH)
    df.columns = [c.lower().replace("_x0020_", "_") for c in df.columns]
    df["state"] = df["state"].str.strip()
    df["commodity"] = df["commodity"].str.strip()
    return df

df = load_df()

# VOICE
def speak(text, lang="en"):
    try:
        tts = gTTS(text=text, lang=lang)
        tts.save("output.mp3")
        st.audio("output.mp3")
    except:
        st.warning("Voice error")

# AI LOGIC
def ai_advice(df, crop, state):
    filtered = df[
        (df["state"].str.lower() == state.lower()) &
        (df["commodity"].str.contains(crop, case=False, na=False))
    ]

    if filtered.empty:
        return "AI: Not enough data."

    avg = filtered["modal_price"].mean()

    if avg > 3000:
        return f"AI: {crop} has high demand in {state}."
    elif avg > 1500:
        return f"AI: {crop} has moderate demand in {state}."
    else:
        return f"AI: {crop} has low demand in {state}."

# BEST MANDI
def best_mandi(df, crop, state):
    filtered = df[
        (df["state"].str.lower() == state.lower()) &
        (df["commodity"].str.contains(crop, case=False, na=False))
    ]

    if filtered.empty:
        return "No data found"

    row = filtered.sort_values("modal_price", ascending=False).iloc[0]

    return f"Sell {crop} at {row['market']}, {row['district']} for ₹{int(row['modal_price'])}"

# CROP SUGGESTION
def suggest_crop(df, state):
    filtered = df[df["state"].str.lower() == state.lower()]

    if filtered.empty:
        return pd.DataFrame()

    result = (
        filtered.groupby("commodity")["modal_price"]
        .mean()
        .sort_values(ascending=False)
        .reset_index()
        .head(5)
    )
    return result

# UI
st.title("🌾 Kisan AI Saathi")

tab1, tab2 = st.tabs(["📍 Best Mandi", "🌱 Crop Advice"])

# TAB 1
with tab1:
    crop = st.selectbox("Select Crop", sorted(df["commodity"].dropna().unique()))
    state = st.selectbox("Select State", sorted(df["state"].dropna().unique()))

    language = st.selectbox("Language", ["English", "Hindi", "Tamil"])
    lang_map = {"English": "en", "Hindi": "hi", "Tamil": "ta"}

    if st.button("Get Best Mandi"):
        result = best_mandi(df, crop, state)
        st.success(result)

        advice = ai_advice(df, crop, state)
        st.info(advice)

        speak(result, lang_map[language])

# TAB 2
with tab2:
    state2 = st.selectbox("Select State", sorted(df["state"].dropna().unique()), key="s2")

    if st.button("Suggest Crops"):
        result = suggest_crop(df, state2)

        if result.empty:
            st.warning("No data")
        else:
            st.dataframe(result)
            msg = f"AI suggests growing {result.iloc[0]['commodity']} in {state2}"
            st.success(msg)
            speak(msg)