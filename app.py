import streamlit as st
import json, os
import pandas as pd
from io import BytesIO
import qrcode
from ledger import ledger, add_trace, verify_ledger, validate_ledger_chain

BASE_DIR = os.path.dirname(__file__)
TRANS_PATH = os.path.join(BASE_DIR, "translations.json")

# Load translations
if os.path.exists(TRANS_PATH):
    with open(TRANS_PATH, "r", encoding="utf-8") as f:
        translations = json.load(f)
else:
    translations = {"en": {}}

# Helper to get translated strings
def get_txt(lang, key):
    return translations.get(lang, translations.get("en", {})).get(key, key)

# Preloaded users and products for demo
USERS = {
    "admin": {"password": "1234", "role": "admin", "name": "Administrator"},
    "farmer1": {"password": "1111", "role": "farmer", "name": "Farmer One"},
    "buyer1": {"password": "2222", "role": "buyer", "name": "Buyer Demo"}
}

SAMPLE_PRODUCTS = [
    {"id": "P001", "trace_id": "TRC001", "name": {"en":"Organic Onions","hi":"जैविक प्याज","ta":"செயற்கை இல்லாத வெங்காயம்"}, "producer":"Farmer Co-op 1", "cluster":"Maharashtra", "price":45, "qty":100},
    {"id": "P002", "trace_id": "TRC002", "name": {"en":"Turmeric Powder","hi":"हल्दी पाउडर","ta":"மஞ்சள் தூள்"}, "producer":"SHG Women's Group", "cluster":"Tamil Nadu", "price":220, "qty":50},
    {"id": "P003", "trace_id": "TRC003", "name": {"en":"Foxtail Millet","hi":"कंगनी बाजरा","ta":"திணை"}, "producer":"Agri Cluster A", "cluster":"Karnataka", "price":90, "qty":75},
    {"id": "P004", "trace_id": "TRC004", "name": {"en":"Fresh Ginger","hi":"ताज़ा अदरक","ta":"புதிய இஞ்சி"}, "producer":"Farmer Co-op 2", "cluster":"Kerala", "price":140, "qty":60}
]

# Initialize session state
if "lang" not in st.session_state: st.session_state.lang = "en"
if "user" not in st.session_state: st.session_state.user = None
if "products" not in st.session_state: st.session_state.products = SAMPLE_PRODUCTS.copy()

# Page config
st.set_page_config(page_title="AgriLink — Demo", layout="wide")

# Sidebar: language, login/logout
st.sidebar.title("🌾 AgriLink")
st.sidebar.caption(get_txt(st.session_state.lang, "home_elevator"))
st.sidebar.markdown("---")

# Language selector
lang_choice = st.sidebar.selectbox("🌐 Language", options=list(translations.keys()),
                                   index=list(translations.keys()).index(st.session_state.lang))
st.session_state.lang = lang_choice

# Authentication
if st.session_state.user is None:
    st.sidebar.subheader(get_txt(st.session_state.lang, "login"))
    username = st.sidebar.text_input(get_txt(st.session_state.lang, "username"))
    password = st.sidebar.text_input(get_txt(st.session_state.lang, "password"), type="password")
    if st.sidebar.button(get_txt(st.session_state.lang, "login")):
        user = USERS.get(username)
        if user and user["password"] == password:
            st.session_state.user = {"username": username, "role": user["role"], "name": user.get("name", username)}
            st.sidebar.success(f"{get_txt(st.session_state.lang, 'welcome')}, {st.session_state.user['name']}")
        else:
            st.sidebar.error("Invalid credentials (use demo credentials from README)")
    st.sidebar.markdown(get_txt(st.session_state.lang, "demo_note"))
else:
    st.sidebar.write(f"**{get_txt(st.session_state.lang, 'welcome')}, {st.session_state.user['name']}**")
    if st.sidebar.button(get_txt(st.session_state.lang, "logout")):
        st.session_state.user = None
        st.rerun()

# QR generator
def generate_qr(data):
    qr = qrcode.QRCode(version=1, box_size=5, border=2)
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    buf = BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf

# Marketplace
def show_marketplace():
    st.header(get_txt(st.session_state.lang, "marketplace"))
    products = st.session_state.products
    cols_per_row = 3
    for i in range(0, len(products), cols_per_row):
        cols = st.columns(cols_per_row)
        for j, prod in enumerate(products[i:i+cols_per_row]):
            col = cols[j]
            pname = prod["name"].get(st.session_state.lang, prod["name"].get("en", ""))
            with col:
                st.subheader(pname)
                st.write(f"👨‍🌾 {prod['producer']} · 📍 {prod['cluster']}")
                st.write(f"💰 ₹{prod['price']} | 📦 {prod['qty']}")
                b1, b2, b3 = st.columns([1, 1, 1])
                with b1:
                    if st.button(get_txt(st.session_state.lang, "verify_ledger"), key=f"v_{prod['id']}"):
                        ok = verify_ledger(prod["trace_id"])
                        if ok:
                            st.success(get_txt(st.session_state.lang, "verification_success"))
                        else:
                            st.error(get_txt(st.session_state.lang, "verification_failed"))
                with b2:
                    if st.session_state.user and st.session_state.user["role"] == "buyer":
                        if st.button(get_txt(st.session_state.lang, "buy_now"), key=f"buy_{prod['id']}"):
                            block_hash = add_trace({
                                "trace_id": prod["trace_id"],
                                "product_id": prod["id"],
                                "buyer": st.session_state.user["username"]
                            })
                            st.success(f"{get_txt(st.session_state.lang, 'block_added')} — {block_hash[:12]}")
                with b3:
                    if st.button("Show QR", key=f"qr_{prod['id']}"):
                        qr_buf = generate_qr(f"TraceID:{prod['trace_id']}")
                        st.image(qr_buf, caption="Blockchain Traceability QR", use_container_width=True)

# Farmer dashboard
def show_farmer_dashboard():
    st.header(get_txt(st.session_state.lang, "my_products"))
    myprods = [p for p in st.session_state.products if st.session_state.user["name"] in p.get("producer", "")]
    for p in myprods:
        pname = p["name"].get(st.session_state.lang, p["name"].get("en", ""))
        st.markdown(f"**{p['id']} — {pname}**")
        st.write(f"💰 ₹{p['price']} | 📦 {p['qty']} | 📍 {p['cluster']}")
        if st.button(get_txt(st.session_state.lang, "verify_ledger"), key=f"f_v_{p['id']}"):
            ok = verify_ledger(p["trace_id"])
            if ok:
                st.success(get_txt(st.session_state.lang, "verification_success"))
            else:
                st.error(get_txt(st.session_state.lang, "verification_failed"))
    st.markdown("---")
    st.subheader(get_txt(st.session_state.lang, "add_product"))
    new_name = st.text_input(get_txt(st.session_state.lang, "product_name"), key="new_name")
    new_price = st.number_input(get_txt(st.session_state.lang, "price"), min_value=1, value=50, step=1, key="new_price")
    new_qty = st.number_input(get_txt(st.session_state.lang, "qty"), min_value=1, value=10, step=1, key="new_qty")
    new_cluster = st.text_input(get_txt(st.session_state.lang, "cluster"), value="Unknown", key="new_cluster")
    if st.button(get_txt(st.session_state.lang, "submit")):
        new_id = f"P{len(st.session_state.products)+1:03d}"
        trace = f"TRC{len(st.session_state.products)+1:03d}"
        prod = {
            "id": new_id, "trace_id": trace,
            "name": {"en": new_name}, "producer": st.session_state.user["name"],
            "cluster": new_cluster, "price": new_price, "qty": new_qty
        }
        st.session_state.products.append(prod)
        block_hash = add_trace({
            "trace_id": trace,
            "product_id": new_id,
            "producer": st.session_state.user["username"]
        })
        st.success(get_txt(st.session_state.lang, "block_added") + " — " + (block_hash[:12] if block_hash else ""))
        st.rerun()

# Admin panel
def show_admin_panel():
    st.header(get_txt(st.session_state.lang, "admin_table"))

    # Blockchain integrity check
    valid, msg = validate_ledger_chain()
    if valid:
        st.success("✅ Blockchain integrity is intact.")
    else:
        st.error(f"❌ Blockchain integrity failed: {msg}")

    rows = []
    for p in st.session_state.products:
        rows.append({
            "ID": p["id"],
            get_txt(st.session_state.lang, "product_name"): p["name"].get(st.session_state.lang, p["name"].get("en", "")),
            get_txt(st.session_state.lang, "producer"): p["producer"],
            get_txt(st.session_state.lang, "cluster"): p["cluster"],
            get_txt(st.session_state.lang, "price"): p["price"],
            get_txt(st.session_state.lang, "qty"): p["qty"],
            get_txt(st.session_state.lang, "trace_id"): p["trace_id"]
        })
    st.dataframe(pd.DataFrame(rows), use_container_width=True)
    st.markdown("---")
    st.subheader("Ledger (recent blocks)")
    for block in reversed(ledger.chain[-6:]):
        st.write(f"Block {block['index']} — {int(block['timestamp'])} — {block.get('data',{})}")

# Routing
if st.session_state.user is None:
    st.info(get_txt(st.session_state.lang, "demo_note"))
    show_marketplace()
else:
    role = st.session_state.user["role"]
    if role == "admin":
        show_admin_panel()
    elif role == "farmer":
        show_farmer_dashboard()
    elif role == "buyer":
        show_marketplace()
    else:
        show_marketplace()
