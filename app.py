import streamlit as st

st.set_page_config(page_title="Macro Calculator", layout="wide")

st.title("Kalori & Makro Hesaplayıcı")

warning_placeholder = st.empty()


col1, spacer, col2 = st.columns([1, 0.15, 1])

# ---------- SOL ----------
with col1:
    st.header("Girdiler")

    current_weight = st.number_input("Mevcut kilo (kg)", value=70.0, step=0.1, format="%g", key="cw")
    target_weight = st.number_input("Hedef kilo (kg)", value=60.0, step=0.1, format="%g", key="tw")
    multiplier = st.number_input("Kalori çarpanı", value=33.0, step=0.1, format="%g", key="mul")
    deficit = st.number_input("Kalori açığı", value=400.0, step=10.0, format="%.0f", key="def")

# ---------- BASE ----------
maintenance_cal = current_weight * multiplier
target_cal = maintenance_cal - deficit

if target_cal <= 0:
    st.error("Kalori negatif")
    st.stop()

# ---------- INPUT CHANGE DETECT ----------
if "prev_inputs" not in st.session_state:
    st.session_state.prev_inputs = (current_weight, target_weight, multiplier, deficit)

current_inputs = (current_weight, target_weight, multiplier, deficit)

if current_inputs != st.session_state.prev_inputs:
    st.session_state.protein_slider = 2.2
    st.session_state.fat_slider = 30
    st.session_state.prev_inputs = current_inputs

# ---------- SAĞ ----------
with col2:
    st.header("Sonuçlar")

    m1, m2 = st.columns(2)
    m1.metric("Koruma", f"{int(maintenance_cal)} kcal")
    m2.metric("Hedef", f"{int(target_cal)} kcal")

    st.markdown("---")

    top_left, top_right = st.columns([1, 1])

    # --- ORANLAR ---
    with top_right:
        st.markdown("**Oranlar**")

        if "protein_slider" not in st.session_state:
            st.session_state.protein_slider = 2.2

        if "fat_slider" not in st.session_state:
            st.session_state.fat_slider = 30

        protein_ratio = st.slider("Protein (g/kg)", 0.5, 3.0, key="protein_slider")
        fat_ratio = st.slider("Yağ (%)", 10, 50, key="fat_slider")

    # ---------- HESAP ----------
    protein_grams = target_weight * protein_ratio
    protein_cal = protein_grams * 4

    fat_cal = target_cal * (fat_ratio / 100)
    fat_grams = fat_cal / 9

    remaining_cal = target_cal - (protein_cal + fat_cal)
    carb_grams = remaining_cal / 4 if remaining_cal > 0 else 0

    def fmt(x):
        return int(x) if float(x).is_integer() else round(x, 1)

    # --- MAKROLAR ---
    with top_left:
        st.markdown("**Makrolar**")
        st.write(f"Protein: **{fmt(protein_grams)} g ({fmt(protein_cal)} kcal)**")
        st.write(f"Yağ: **{fmt(fat_grams)} g ({fmt(fat_cal)} kcal)**")
        st.write(f"Karbonhidrat: **{fmt(carb_grams)} g ({fmt(remaining_cal)} kcal)**")

    st.markdown("---")

# ---------- UYARILAR (TEK YER) ----------
warnings = []

if protein_ratio < 1:
    warnings.append("Protein 1 g/kg altı")

if fat_ratio < 20:
    warnings.append("Yağ %20 altı")

if carb_grams < current_weight:
    warnings.append("Carb kilo başına 1g altı")

if remaining_cal < 0:
    warnings.append("Protein + yağ fazla → düşür")

# ---------- ÜSTTE GÖSTER ----------
if warnings:
    with warning_placeholder.container():
        for w in warnings:
            st.warning(w, icon="⚠️")
else:
    warning_placeholder.empty()