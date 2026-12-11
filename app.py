import streamlit as st
import sqlite3
import hashlib
import hmac
import secrets
import os
import smtplib
import re
from email.message import EmailMessage
from datetime import datetime, timedelta
import extra_streamlit_components as stx
import pandas as pd
import plotly.express as px
import io
import folium
from streamlit_folium import st_folium
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from urllib.parse import urlparse

# -------------------- PAGE CONFIG & THEME --------------------
st.set_page_config(page_title="SHOPHUB", page_icon="🛍️", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Outfit:wght@500;600;700;800&display=swap');
:root { --ink:#171936; --muted:#747796; --purple:#6755d9; --pink:#f06b91; --line:#e8e7f4; }
.stApp { background:linear-gradient(180deg,#f7f6ff 0%,#ffffff 54%,#f7f5ff 100%); color:var(--ink); font-family:'DM Sans',sans-serif; }
[data-testid="stHeader"] { background:rgba(247,246,255,.94); }
.block-container { padding-top:1rem; padding-bottom:3rem; max-width:1480px; }
h1,h2,h3 { color:var(--ink); font-family:'Outfit',sans-serif; letter-spacing:-.45px; }
h1 { font-weight:800; }
p, label, .stMarkdown { color:inherit; }
/* Premium ShopHub header and hero */
.shop-topline { display:flex; align-items:center; justify-content:space-between; gap:16px; padding:13px 18px; border:1px solid #e8e6f6; border-radius:18px; background:rgba(255,255,255,.92); box-shadow:0 8px 28px rgba(39,32,90,.06); margin-bottom:15px; }
.shop-brand { font:800 25px 'Outfit',sans-serif; letter-spacing:1.5px; color:#28244f; }
.shop-brand span { color:#8b65ed; }
.shop-tagline { color:#777894; font-size:12px; }
.hero-wrap { position:relative; overflow:hidden; border-radius:24px; padding:36px 38px; min-height:290px; color:white; background:radial-gradient(circle at 76% 45%,rgba(38,210,255,.52),transparent 22%),radial-gradient(circle at 90% 15%,rgba(255,91,185,.45),transparent 28%),linear-gradient(115deg,#101438 0%,#22205f 52%,#542b9e 100%); box-shadow:0 18px 42px rgba(43,33,112,.2); margin:10px 0 20px; }
.hero-wrap:after { content:'✦'; position:absolute; right:9%; top:15%; font-size:150px; color:rgba(255,255,255,.08); }
.hero-kicker { color:#8feaff; font-size:12px; font-weight:800; letter-spacing:2px; text-transform:uppercase; }
.hero-title { font:800 clamp(30px,4vw,49px)/1.06 'Outfit',sans-serif; color:#fff; max-width:570px; margin:12px 0; }
.hero-title span { background:linear-gradient(90deg,#ff7c9e,#67dcff); -webkit-background-clip:text; background-clip:text; color:transparent; }
.hero-copy { color:#e3e5ff; max-width:480px; font-size:14px; line-height:1.65; }
.hero-orbit { position:absolute; right:8%; top:18%; width:250px; height:190px; border:1px solid rgba(127,232,255,.6); border-radius:48%; transform:rotate(-15deg); box-shadow:0 0 35px rgba(70,214,255,.28),inset 0 0 30px rgba(70,214,255,.13); }
.hero-orbit:before,.hero-orbit:after { content:''; position:absolute; inset:18px 28px; border:1px solid rgba(255,128,207,.65); border-radius:48%; transform:rotate(32deg); }
.hero-orbit:after { inset:42px 5px; border-color:rgba(131,230,255,.45); transform:rotate(-35deg); }
.section-kicker { color:#77789a; font-size:11px; font-weight:800; letter-spacing:1.7px; text-transform:uppercase; margin:20px 0 5px; }
.category-chip { text-align:center; padding:13px 5px; border-radius:16px; background:white; border:1px solid #eceaf7; box-shadow:0 5px 18px rgba(39,32,90,.045); font-size:13px; font-weight:700; color:#34345f; }
.collection-card { border-radius:18px; padding:17px 16px; min-height:112px; border:1px solid rgba(255,255,255,.7); box-shadow:0 7px 20px rgba(50,42,100,.07); }
.collection-card b { display:block; font:700 17px 'Outfit',sans-serif; margin-bottom:5px; color:#282744; }
.collection-card small { color:#65647d; }
/* Buttons, forms and cards */
div.stButton > button, div.stDownloadButton > button, div.stLinkButton > a { border-radius:12px; border:1px solid #6d5add; background:linear-gradient(100deg,#6855dc,#8870eb); color:#fff; font-weight:700; min-height:2.65rem; transition:.15s ease; }
div.stButton > button:hover, div.stDownloadButton > button:hover, div.stLinkButton > a:hover { background:#5142bd; border-color:#5142bd; color:#fff; }
[data-testid="stMetric"] { background:#fff; padding:15px; border-radius:15px; border:1px solid var(--line); box-shadow:0 5px 18px rgba(39,32,90,.04); }
.product-card { background:#fff; border:1px solid #eceaf6; border-radius:17px; padding:12px; margin-bottom:10px; box-shadow:0 6px 20px rgba(39,32,90,.055); }
.product-card img { border-radius:12px; }
div[data-testid="stExpander"] { background:#fff; border:1px solid var(--line); border-radius:14px; }
[data-testid="stTextInput"] input,[data-testid="stSelectbox"] > div,[data-testid="stNumberInput"] input,[data-testid="stTextArea"] textarea { border-radius:11px; }
/* Large one-line navigation */
div[data-testid="stRadio"] > div[role="radiogroup"] { display:flex!important; flex-direction:row!important; flex-wrap:nowrap!important; align-items:center!important; gap:.55rem!important; width:100%; overflow-x:auto; padding:.4rem .1rem .7rem; }
div[data-testid="stRadio"] > div[role="radiogroup"] > label { flex:0 0 auto!important; white-space:nowrap!important; background:#fff; border:1px solid #e5e2f4; border-radius:13px; padding:.72rem 1.15rem!important; min-height:3rem; font-size:1rem!important; }
div[data-testid="stRadio"] > div[role="radiogroup"] > label:has(input:checked) { background:#29245e; border-color:#29245e; color:#fff; }
div[data-testid="stRadio"] > div[role="radiogroup"] label p { font-size:1rem!important; font-weight:750!important; }
hr { border-color:#e9e6f5; }
@media(max-width:700px) { .hero-wrap{padding:25px 22px;min-height:250px}.hero-orbit{right:-85px;opacity:.6}.shop-topline{padding:10px 12px}.shop-brand{font-size:21px} }
</style>
""", unsafe_allow_html=True)

DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "shophub.db")
ORDER_STATUSES = ["Order Placed", "Order Confirmed", "Shipped", "Out for Delivery", "Delivered", "Cancelled"]

# -------------------- DATABASE --------------------
def db():
    return sqlite3.connect(DB_FILE, check_same_thread=False)

def hash_password(password, salt=None):
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 260_000)
    return salt.hex() + "$" + digest.hex()

def verify_password(password, stored):
    try:
        salt_hex, digest_hex = stored.split("$", 1)
        expected = bytes.fromhex(digest_hex)
        actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), 260_000)
        return hmac.compare_digest(actual, expected)
    except Exception:
        return False

def init_db():
    with db() as con:
        cur = con.cursor()
        cur.execute("""CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('admin','customer')),
            created_at TEXT NOT NULL
        )""")
        cur.execute("""CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL, gender TEXT NOT NULL, category TEXT NOT NULL,
            color TEXT NOT NULL, price REAL NOT NULL, image_url TEXT NOT NULL,
            product_url TEXT DEFAULT '', description TEXT DEFAULT '', active INTEGER DEFAULT 1
        )""")
        cur.execute("""CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER NOT NULL, product_id INTEGER NOT NULL,
            product_name TEXT NOT NULL, product_image TEXT NOT NULL,
            quantity INTEGER NOT NULL, unit_price REAL NOT NULL,
            status TEXT NOT NULL, created_at TEXT NOT NULL,
            FOREIGN KEY(customer_id) REFERENCES users(id)
        )""")
        # Additive analytics/auth tables. Existing customer, product and order data is preserved.
        cur.execute("""CREATE TABLE IF NOT EXISTS visitor_sessions (
            visitor_id TEXT PRIMARY KEY, first_seen TEXT NOT NULL, last_seen TEXT NOT NULL,
            user_id INTEGER, username TEXT DEFAULT ''
        )""")
        visitor_cols = {row[1] for row in cur.execute("PRAGMA table_info(visitor_sessions)").fetchall()}
        if "user_id" not in visitor_cols:
            cur.execute("ALTER TABLE visitor_sessions ADD COLUMN user_id INTEGER")
        if "username" not in visitor_cols:
            cur.execute("ALTER TABLE visitor_sessions ADD COLUMN username TEXT DEFAULT ''")
        cur.execute("""CREATE TABLE IF NOT EXISTS login_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
            username TEXT NOT NULL, role TEXT NOT NULL, logged_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )""")
        cur.execute("""CREATE TABLE IF NOT EXISTS auth_tokens (
            token_hash TEXT PRIMARY KEY, user_id INTEGER NOT NULL,
            expires_at TEXT NOT NULL, created_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )""")
        # Migrate older databases safely: add columns only when they are missing.
        auth_cols = {row[1] for row in cur.execute("PRAGMA table_info(auth_tokens)").fetchall()}
        if "created_at" not in auth_cols:
            cur.execute("ALTER TABLE auth_tokens ADD COLUMN created_at TEXT")

        # Additive customer profile and delivery fields; existing records remain intact.
        user_cols = {row[1] for row in cur.execute("PRAGMA table_info(users)").fetchall()}
        for col, definition in {"email": "TEXT", "phone": "TEXT", "address": "TEXT", "city": "TEXT", "pincode": "TEXT", "latitude": "REAL", "longitude": "REAL", "full_name": "TEXT", "house_flat": "TEXT", "street_area": "TEXT", "state": "TEXT"}.items():
            if col not in user_cols:
                cur.execute(f"ALTER TABLE users ADD COLUMN {col} {definition}")
        order_cols = {row[1] for row in cur.execute("PRAGMA table_info(orders)").fetchall()}
        for col, definition in {"delivery_address": "TEXT", "delivery_city": "TEXT", "delivery_pincode": "TEXT", "delivery_phone": "TEXT", "delivery_latitude": "REAL", "delivery_longitude": "REAL", "delivery_name": "TEXT", "delivery_house_flat": "TEXT", "delivery_street_area": "TEXT", "delivery_state": "TEXT"}.items():
            if col not in order_cols:
                cur.execute(f"ALTER TABLE orders ADD COLUMN {col} {definition}")
        cur.execute("CREATE TABLE IF NOT EXISTS password_reset_codes (email TEXT PRIMARY KEY, code_hash TEXT NOT NULL, expires_at TEXT NOT NULL, attempts INTEGER DEFAULT 0)")
        # Additive ShopHub feature tables and columns. Existing records are never reset.
        cur.execute("CREATE TABLE IF NOT EXISTS wishlist (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, product_id INTEGER NOT NULL, created_at TEXT NOT NULL, UNIQUE(user_id,product_id))")
        cur.execute("CREATE TABLE IF NOT EXISTS product_reviews (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, product_id INTEGER NOT NULL, rating INTEGER NOT NULL CHECK(rating BETWEEN 1 AND 5), review TEXT DEFAULT '', created_at TEXT NOT NULL, UNIQUE(user_id,product_id))")
        cur.execute("CREATE TABLE IF NOT EXISTS coupons (code TEXT PRIMARY KEY, discount_pct REAL NOT NULL, max_discount REAL DEFAULT 500, active INTEGER DEFAULT 1)")
        cur.execute("INSERT OR IGNORE INTO coupons(code,discount_pct,max_discount,active) VALUES('SHOP10',10,500,1)")
        order_cols_now = {row[1] for row in cur.execute("PRAGMA table_info(orders)").fetchall()}
        for col, definition in {"discount_amount": "REAL DEFAULT 0", "coupon_code": "TEXT DEFAULT ''"}.items():
            if col not in order_cols_now: cur.execute(f"ALTER TABLE orders ADD COLUMN {col} {definition}")
        product_cols_now = {row[1] for row in cur.execute("PRAGMA table_info(products)").fetchall()}
        if "stock" not in product_cols_now: cur.execute("ALTER TABLE products ADD COLUMN stock INTEGER DEFAULT 100")
        # A partial unique index prevents duplicate registered mobile numbers while
        # allowing legacy accounts with an empty phone number to remain untouched.
        cur.execute("CREATE UNIQUE INDEX IF NOT EXISTS ux_users_customer_phone ON users(phone) WHERE role='customer' AND phone IS NOT NULL AND trim(phone)<>''")

        product_cols = {row[1] for row in cur.execute("PRAGMA table_info(products)").fetchall()}
        if "product_url" not in product_cols:
            cur.execute("ALTER TABLE products ADD COLUMN product_url TEXT DEFAULT ''")
        if "description" not in product_cols:
            cur.execute("ALTER TABLE products ADD COLUMN description TEXT DEFAULT ''")
        if "active" not in product_cols:
            cur.execute("ALTER TABLE products ADD COLUMN active INTEGER DEFAULT 1")
        count = cur.execute("SELECT COUNT(*) FROM products").fetchone()[0]
        if count == 0:
            seed_products = [
                ("Classic White T-Shirt","Men","T-Shirts","White",499,"https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=700","A classic everyday white T-shirt."),
                ("Black Casual T-Shirt","Men","T-Shirts","Black",599,"https://images.unsplash.com/photo-1503342217505-b0a15ec3261c?w=700","A casual black T-shirt."),
                ("Blue Denim Jeans","Men","Jeans","Blue",999,"https://images.unsplash.com/photo-1542272604-787c3835535d?w=700","Everyday denim jeans."),
                ("Casual Sneakers","Men","Shoes","White",1499,"https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=700","Casual sneakers."),
                ("Formal Shirt","Men","Shirts","Blue",899,"https://images.unsplash.com/photo-1596755094514-f87e34085b2c?w=700","A smart formal shirt."),
                ("Men's Watch","Men","Accessories","Black",1299,"https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=700","Classic wrist watch."),
                ("Hoodie","Men","Hoodies","Grey",1199,"https://images.unsplash.com/photo-1556821840-3a63f95609a7?w=700","Comfortable hoodie."),
                ("Leather Wallet","Men","Accessories","Brown",699,"https://images.unsplash.com/photo-1627123424574-724758594e93?w=700","Everyday wallet."),
                ("Women's Pink Kurti","Women","Kurtis","Pink",799,"https://images.unsplash.com/photo-1583391733956-6c4b6c6b6b6b?w=700","Pink kurti."),
                ("Floral Dress","Women","Dresses","Pink",1299,"https://images.unsplash.com/photo-1496747611176-843222e1e57c?w=700","Floral dress."),
                ("Women's Handbag","Women","Bags","Brown",1499,"https://images.unsplash.com/photo-1584917865442-de89df76afd3?w=700","Women's handbag."),
                ("Women's Sneakers","Women","Shoes","White",1599,"https://images.unsplash.com/photo-1543163521-1bf539c55dd2?w=700","Women's sneakers."),
                ("Blue Denim Jacket","Women","Jackets","Blue",1799,"https://images.unsplash.com/photo-1544441893-675973e31985?w=700","Denim jacket."),
                ("Sunglasses","Women","Accessories","Black",599,"https://images.unsplash.com/photo-1511499767150-a48a237f0083?w=700","Black sunglasses."),
                ("Women's Heels","Women","Shoes","Black",1299,"https://images.unsplash.com/photo-1543163521-1bf539c55dd2?w=700","Women's heels."),
                ("Women's Watch","Women","Accessories","Gold",999,"https://images.unsplash.com/photo-1524805444758-089113d48a6d?w=700","Gold-tone watch."),
                ("Black Top","Women","Tops","Black",699,"https://images.unsplash.com/photo-1551232864-3f0890e580d9?w=700","Black women's top."),
                ("Backpack","Unisex","Bags","Black",999,"https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=700","Everyday backpack."),
                ("Sports Shoes","Unisex","Shoes","Black",1999,"https://images.unsplash.com/photo-1460353581641-37baddabf0b8?w=700","Sports shoes."),
                ("Perfume","Unisex","Beauty","Other",899,"https://images.unsplash.com/photo-1541643600914-78b084683601?w=700","Perfume."),
                ("Makeup Kit","Women","Beauty","Other",999,"https://images.unsplash.com/photo-1596462502278-27bfdc403348?w=700","Makeup kit."),
                ("Silver Earrings","Women","Jewellery","Silver",499,"https://images.unsplash.com/photo-1535632066927-ab7c9ab60908?w=700","Silver earrings."),
                ("Winter Sweater","Women","Sweaters","Grey",1099,"https://images.unsplash.com/photo-1434389677669-e08b4cac3105?w=700","Warm sweater."),
                ("Men's Sandals","Men","Shoes","Brown",799,"https://images.unsplash.com/photo-1603487742131-4160ec999306?w=700","Men's sandals."),
                ("Women's Palazzo","Women","Bottomwear","Black",699,"https://images.unsplash.com/photo-1506629905607-d6b1e2f0c4b4?w=700","Black palazzo."),
                ("Travel Bag","Unisex","Bags","Blue",1499,"https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=700","Travel bag."),
                ("Casual Shorts","Men","Bottomwear","Blue",599,"https://images.unsplash.com/photo-1591195853828-11db59a44f6b?w=700","Casual shorts."),
                ("Women's Crop Top","Women","Tops","White",499,"https://images.unsplash.com/photo-1503342217505-b0a15ec3261c?w=700","White crop top."),
                ("Leather Belt","Men","Accessories","Brown",499,"https://images.unsplash.com/photo-1624222247344-550fb8f4b8f1?w=700","Leather belt."),
                ("Yoga Leggings","Women","Bottomwear","Black",899,"https://images.unsplash.com/photo-1506629905607-d6b1e2f0c4b4?w=700","Yoga leggings."),
                ("Black Crop Top","Women","Tops","Black",699,"https://images.unsplash.com/photo-1551232864-3f0890e580d9?w=700","Black crop top sample.")
            ]
            cur.executemany("""INSERT INTO products
                (name,gender,category,color,price,image_url,description)
                VALUES (?,?,?,?,?,?,?)""", seed_products)
        con.commit()

def query(sql, params=(), one=False):
    with db() as con:
        cur = con.cursor()
        cur.execute(sql, params)
        rows = cur.fetchall()
        con.commit()
    return (rows[0] if rows else None) if one else rows

init_db()

# -------------------- SESSION, COOKIES & ANALYTICS --------------------
for key, default in {
    "user": None, "page": "Shop", "selected_product_id": None,
    "checkout_product_id": None, "checkout_from_cart": False, "cart": [], "auth_token": None
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

cookie_manager = stx.CookieManager(key="shophub_cookie_manager")
now = datetime.now()

# CookieManager loads browser cookies asynchronously. Wait for its first
# response before deciding that this visitor is logged out; otherwise a page
# refresh can briefly show the login screen before the saved token is read.
_browser_cookies = cookie_manager.get_all()
if _browser_cookies is None:
    st.info("SHOPHUB is loading your saved login...")
    st.stop()

# Count unique browser visitors (not Streamlit reruns).
visitor_id = cookie_manager.get(cookie="shophub_visitor")
if not visitor_id:
    visitor_id = secrets.token_urlsafe(24)
    cookie_manager.set("shophub_visitor", visitor_id, expires_at=now + timedelta(days=365), key="shophub_visitor_set")
with db() as con:
    con.execute("""INSERT INTO visitor_sessions(visitor_id,first_seen,last_seen)
                   VALUES(?,?,?) ON CONFLICT(visitor_id) DO UPDATE SET last_seen=excluded.last_seen""",
                (visitor_id, now.isoformat(timespec="seconds"), now.isoformat(timespec="seconds")))
    con.commit()

# Restore a customer's/admin's login from the secure random browser token.
if not st.session_state.user:
    saved_token = _browser_cookies.get("shophub_auth")
    if saved_token:
        token_hash = hashlib.sha256(saved_token.encode()).hexdigest()
        token_row = query("""SELECT u.id,u.username,u.role,a.expires_at
                             FROM auth_tokens a JOIN users u ON u.id=a.user_id
                             WHERE a.token_hash=?""", (token_hash,), one=True)
        if token_row and token_row[3] > now.isoformat():
            st.session_state.user = {"id": token_row[0], "username": token_row[1], "role": token_row[2]}
            st.session_state.auth_token = saved_token
            query("UPDATE visitor_sessions SET user_id=?,username=? WHERE visitor_id=?",
                  (token_row[0], token_row[1], visitor_id))
        elif token_row:
            query("DELETE FROM auth_tokens WHERE token_hash=?", (token_hash,))
            cookie_manager.delete("shophub_auth")

def money(value):
    return f"₹{float(value):,.0f}"

def valid_http_url(value):
    if not value:
        return True
    parsed = urlparse(value.strip())
    return parsed.scheme in ("http", "https") and bool(parsed.netloc)

def get_product(product_id):
    if not product_id:
        return None
    return query("SELECT id,name,gender,category,color,price,image_url,product_url,description FROM products WHERE id=? AND active=1", (product_id,), one=True)

def place_order(product, quantity=1, delivery=None, discount_amount=0, coupon_code=""):
    user = st.session_state.user
    if not user or user["role"] != "customer":
        st.error("Please log in as a customer first.")
        return False
    if delivery is None:
        delivery = query("SELECT address,city,pincode,phone,latitude,longitude,full_name,house_flat,street_area,state FROM users WHERE id=?", (user["id"],), one=True)
    delivery = tuple(delivery or ("", "", "", "", None, None, "", "", "", ""))
    if len(delivery) < 10:
        extra = query("SELECT full_name,house_flat,street_area,state FROM users WHERE id=?", (user["id"],), one=True) or ("", "", "", "")
        delivery = delivery[:6] + tuple(extra)
    with db() as con:
        con.execute("BEGIN IMMEDIATE")
        current = con.execute("SELECT stock FROM products WHERE id=? AND active=1", (product[0],)).fetchone()
        if not current or int(current[0] or 0) < int(quantity):
            con.rollback()
            st.error(f"Only {int(current[0] or 0) if current else 0} item(s) are currently in stock.")
            return False
        con.execute("UPDATE products SET stock=stock-? WHERE id=?", (int(quantity), product[0]))
        con.execute("""INSERT INTO orders
            (customer_id,product_id,product_name,product_image,quantity,unit_price,status,created_at,delivery_address,delivery_city,delivery_pincode,delivery_phone,delivery_latitude,delivery_longitude,discount_amount,coupon_code,delivery_name,delivery_house_flat,delivery_street_area,delivery_state)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (user["id"], product[0], product[1], product[6], int(quantity), product[5],
             "Order Placed", datetime.now().strftime("%d-%m-%Y %I:%M %p"),
             delivery[0] or "", delivery[1] or "", delivery[2] or "", delivery[3] or "", delivery[4], delivery[5], float(discount_amount or 0), coupon_code or "",
             delivery[6] or "", delivery[7] or "", delivery[8] or "", delivery[9] or ""))
        con.commit()
    return True

def make_invoice_pdf(order):
    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    pdf.setTitle(f"SHOPHUB Invoice {order[0]}")
    pdf.setFont("Helvetica-Bold", 20); pdf.drawString(50, 790, "SHOPHUB - ORDER INVOICE")
    pdf.setFont("Helvetica", 11)
    lines = [f"Invoice / Order ID: #{order[0]}", f"Order date: {order[7]}", f"Customer: {st.session_state.user['username']}",
             f"Product: {order[2]}", f"Quantity: {order[4]}", f"Unit price: {money(order[5])}",
             f"Discount: {money(order[14] or 0)}", f"Total: {money(max(0, order[5]*order[4]-(order[14] or 0)))}",
             f"Status: {order[6]}",
             f"Delivery name: {order[16] or st.session_state.user['username']}"]
    lines.extend([line for line in (
        f"House / Flat: {order[17]}" if order[17] else "",
        f"Street / Area: {order[18]}" if order[18] else "",
        f"Delivery address: {order[8]}" if order[8] else "",
        f"City: {order[9] or ''} | State: {order[19] or ''} | PIN: {order[10] or ''}",
        f"Mobile: {order[11] or ''}",
    ) if line])
    lines.extend(["", "This is a demo invoice. No payment gateway is connected."])
    y=750
    for line in lines:
        pdf.drawString(50,y,line[:110]); y-=27
    pdf.save(); buffer.seek(0); return buffer.getvalue()

def show_location_picker(map_key, lat=None, lon=None):
    """Keep the customer's clicked map pin across Streamlit reruns."""
    lat_key, lon_key, chosen_key = f"{map_key}_lat", f"{map_key}_lon", f"{map_key}_chosen"
    if lat_key not in st.session_state:
        st.session_state[lat_key] = float(lat) if lat is not None else 18.5204
        st.session_state[lon_key] = float(lon) if lon is not None else 73.8567
        st.session_state[chosen_key] = lat is not None and lon is not None
    elif lat is not None and lon is not None and not st.session_state.get(chosen_key, False):
        st.session_state[lat_key], st.session_state[lon_key] = float(lat), float(lon)
        st.session_state[chosen_key] = True

    current_lat = float(st.session_state[lat_key])
    current_lon = float(st.session_state[lon_key])
    st.caption("नकाशावर तुमच्या घराच्या/डिलिव्हरीच्या ठिकाणी click करा. Pin निवडल्यानंतर खाली coordinates दिसतील.")
    fmap = folium.Map(location=[current_lat, current_lon], zoom_start=15, control_scale=True)
    folium.Marker([current_lat, current_lon], tooltip="Selected delivery location").add_to(fmap)
    result = st_folium(fmap, height=330, width=None, key=map_key, returned_objects=["last_clicked"])
    clicked = (result or {}).get("last_clicked")
    if clicked and clicked.get("lat") is not None and clicked.get("lng") is not None:
        st.session_state[lat_key] = float(clicked["lat"])
        st.session_state[lon_key] = float(clicked["lng"])
        st.session_state[chosen_key] = True

    selected_lat = float(st.session_state[lat_key])
    selected_lon = float(st.session_state[lon_key])
    if st.session_state.get(chosen_key):
        st.success(f"Delivery pin selected: {selected_lat:.6f}, {selected_lon:.6f}")
    else:
        st.warning("Please click your exact delivery location on the map before saving the address or placing an order.")
    return selected_lat, selected_lon


def show_saved_location(lat, lon, map_key):
    """Read-only map used for saved order locations in customer/admin pages."""
    if lat is None or lon is None:
        st.info("Map location was not selected for this order.")
        return
    fmap = folium.Map(location=[float(lat), float(lon)], zoom_start=15, control_scale=True)
    folium.Marker([float(lat), float(lon)], tooltip="Delivery location").add_to(fmap)
    st_folium(fmap, height=260, width=None, key=map_key, returned_objects=[])

def update_order_status(order_id, new_status):
    """Update status and keep inventory correct when an order is cancelled/reopened."""
    with db() as con:
        con.execute("BEGIN IMMEDIATE")
        row = con.execute("SELECT product_id,quantity,status FROM orders WHERE id=?", (order_id,)).fetchone()
        if not row:
            con.rollback(); return False
        product_id, quantity, old_status = row
        if old_status != "Cancelled" and new_status == "Cancelled":
            con.execute("UPDATE products SET stock=COALESCE(stock,0)+? WHERE id=?", (quantity,product_id))
        elif old_status == "Cancelled" and new_status != "Cancelled":
            stock_row = con.execute("SELECT stock FROM products WHERE id=?", (product_id,)).fetchone()
            if not stock_row or int(stock_row[0] or 0) < int(quantity):
                con.rollback(); return False
            con.execute("UPDATE products SET stock=stock-? WHERE id=?", (quantity,product_id))
        con.execute("UPDATE orders SET status=? WHERE id=?", (new_status,order_id))
        con.commit()
    return True

def send_reset_code(email, code):
    try:
        cfg = st.secrets["email"]
        msg = EmailMessage()
        msg["Subject"] = "SHOPHUB password reset code"
        msg["From"] = cfg["sender"]
        msg["To"] = email
        msg.set_content(f"Your SHOPHUB password reset code is {code}. It expires in 10 minutes. If you did not request this, ignore this email.")
        with smtplib.SMTP(cfg.get("smtp_server", "smtp.gmail.com"), int(cfg.get("smtp_port", 587))) as server:
            server.starttls()
            server.login(cfg["sender"], cfg["app_password"])
            server.send_message(msg)
        return True
    except Exception:
        return False

def save_login(user_row):
    token = secrets.token_urlsafe(36)
    expiry = datetime.now() + timedelta(days=3650)
    token_hash = hashlib.sha256(token.encode()).hexdigest()
    query("INSERT INTO auth_tokens(token_hash,user_id,expires_at,created_at) VALUES(?,?,?,?)",
          (token_hash, user_row[0], expiry.isoformat(timespec="seconds"), datetime.now().isoformat(timespec="seconds")))
    cookie_manager.set("shophub_auth", token, expires_at=expiry, key="shophub_auth_set")
    query("INSERT INTO login_events(user_id,username,role,logged_at) VALUES(?,?,?,?)",
          (user_row[0], user_row[1], user_row[3], datetime.now().isoformat(timespec="seconds")))
    st.session_state.user = {"id": user_row[0], "username": user_row[1], "role": user_row[3]}
    st.session_state.auth_token = token
    query("UPDATE visitor_sessions SET user_id=?,username=? WHERE visitor_id=?",
          (user_row[0], user_row[1], visitor_id))
    st.session_state.page = "Admin Dashboard" if user_row[3] == "admin" else "Shop"

# Customer storefront and admin portal are separate URLs. Admin portal: /?portal=admin
admin_portal = st.query_params.get("portal", "customer") == "admin"

if admin_portal:
    st.markdown('<div class="shop-topline"><div><div class="shop-brand">✦ SHOP<span>HUB</span></div><div class="shop-tagline">PRIVATE ADMINISTRATION PORTAL</div></div><div>🔐 &nbsp; Store control centre</div></div>', unsafe_allow_html=True)
else:
    st.markdown('<div class="shop-topline"><div><div class="shop-brand">✦ SHOP<span>HUB</span></div><div class="shop-tagline">DISCOVER MORE. LOVE EVERY FIND.</div></div><div style="font-size:19px">♡ &nbsp; ♙ &nbsp; 🛒</div></div>', unsafe_allow_html=True)

# Logout revokes the saved token, so the browser must log in again.
if st.session_state.user:
    top_user_col, top_logout_col = st.columns([8, 1.25])
    with top_user_col:
        st.caption(f"Signed in as **{st.session_state.user['username']}**")
    with top_logout_col:
        logout_clicked = st.button("Log out", key="top_logout", use_container_width=True)
    if logout_clicked:
        if st.session_state.auth_token:
            query("DELETE FROM auth_tokens WHERE token_hash=?",
                  (hashlib.sha256(st.session_state.auth_token.encode()).hexdigest(),))
        cookie_manager.delete("shophub_auth")
        st.session_state.user = None
        st.session_state.auth_token = None
        st.session_state.page = "Shop"
        st.session_state.selected_product_id = None
        st.session_state.checkout_product_id = None
        st.session_state.cart = []
        st.rerun()

admin_count = query("SELECT COUNT(*) FROM users WHERE role='admin'", one=True)[0]

# First-time admin creation is ONLY available on the separate admin portal.
if admin_portal and admin_count == 0 and not st.session_state.user:
    st.subheader("Create the first Admin account")
    st.warning("This one-time setup is available only in the private admin portal.")
    with st.form("first_admin_form"):
        admin_name = st.text_input("Admin Username")
        admin_pass = st.text_input("Admin Password", type="password")
        admin_confirm = st.text_input("Confirm Password", type="password")
        submitted = st.form_submit_button("Create Admin Account", type="primary")
    if submitted:
        if len(admin_name.strip()) < 3 or len(admin_pass) < 8:
            st.error("Username needs 3+ characters and password needs 8+ characters.")
        elif admin_pass != admin_confirm:
            st.error("Passwords do not match.")
        else:
            try:
                query("INSERT INTO users(username,password_hash,role,created_at) VALUES (?,?,?,?)",
                      (admin_name.strip(), hash_password(admin_pass), "admin", datetime.now().isoformat()))
                st.success("Admin account created. Please log in.")
                st.rerun()
            except sqlite3.IntegrityError:
                st.error("This username is already taken.")
    st.stop()

# Role-specific authentication: customer portal never offers admin login.
if not st.session_state.user:
    if admin_portal:
        st.subheader("🔐 Admin Login")
        admin_login_tab, admin_forgot_tab = st.tabs(["Admin Login", "Forgot Admin Password"])
        with admin_login_tab:
            with st.form("admin_login_form"):
                login_name = st.text_input("Admin Username")
                login_pass = st.text_input("Admin Password", type="password")
                login_submit = st.form_submit_button("Admin Login", type="primary", use_container_width=True)
            if login_submit:
                row = query("SELECT id,username,password_hash,role FROM users WHERE username=? AND role='admin'",
                            (login_name.strip(),), one=True)
                if row and verify_password(login_pass, row[2]):
                    save_login(row)
                    st.rerun()
                else:
                    st.error("Invalid admin username or password.")
        with admin_forgot_tab:
            st.caption("A one-time code will be sent to the recovery email configured by the app owner in Streamlit Secrets.")
            recovery_email = ""
            try:
                recovery_email = str(st.secrets["email"]["admin_recovery_email"]).strip().lower()
            except Exception:
                pass
            if not recovery_email:
                st.warning("Admin email recovery is not configured yet. Add email.admin_recovery_email in Streamlit Secrets, along with sender and app_password.")
            with st.form("admin_send_otp_form"):
                reset_admin_name = st.text_input("Admin Username", key="admin_reset_username_input")
                send_admin_otp = st.form_submit_button("Send OTP", type="primary", use_container_width=True)
            if send_admin_otp:
                admin_row = query("SELECT id FROM users WHERE username=? AND role='admin'", (reset_admin_name.strip(),), one=True)
                if not admin_row:
                    st.error("Admin username not found.")
                elif not recovery_email:
                    st.error("Email recovery is not configured. Please add the required settings in Streamlit Secrets.")
                else:
                    otp = f"{secrets.randbelow(1000000):06d}"
                    if send_reset_code(recovery_email, otp):
                        reset_key = "admin:" + reset_admin_name.strip().lower()
                        query("INSERT OR REPLACE INTO password_reset_codes(email,code_hash,expires_at,attempts) VALUES(?,?,?,0)",
                              (reset_key, hashlib.sha256(otp.encode()).hexdigest(), (datetime.now()+timedelta(minutes=10)).isoformat()))
                        st.session_state.admin_reset_username = reset_admin_name.strip()
                        st.session_state.admin_reset_key = reset_key
                        st.success("OTP sent to the configured admin recovery email. It expires in 10 minutes.")
                    else:
                        st.error("OTP could not be sent. Please check the email settings in Streamlit Secrets.")
            if st.session_state.get("admin_reset_key"):
                with st.form("admin_reset_password_form"):
                    admin_otp = st.text_input("6-digit OTP", max_chars=6)
                    admin_new_pass = st.text_input("New Admin Password", type="password")
                    admin_confirm_pass = st.text_input("Confirm New Password", type="password")
                    reset_admin_submit = st.form_submit_button("Reset Admin Password", type="primary", use_container_width=True)
                if reset_admin_submit:
                    reset_key = st.session_state.get("admin_reset_key", "")
                    reset_row = query("SELECT code_hash,expires_at,attempts FROM password_reset_codes WHERE email=?", (reset_key,), one=True)
                    if not reset_row or datetime.fromisoformat(reset_row[1]) < datetime.now() or reset_row[2] >= 5:
                        st.error("OTP expired or too many attempts. Please request a new OTP.")
                    elif not hmac.compare_digest(hashlib.sha256(admin_otp.strip().encode()).hexdigest(), reset_row[0]):
                        query("UPDATE password_reset_codes SET attempts=attempts+1 WHERE email=?", (reset_key,))
                        st.error("Incorrect OTP.")
                    elif len(admin_new_pass) < 8 or admin_new_pass != admin_confirm_pass:
                        st.error("Password must be at least 8 characters and both passwords must match.")
                    else:
                        admin_username = st.session_state.get("admin_reset_username", "")
                        query("UPDATE users SET password_hash=? WHERE username=? AND role='admin'", (hash_password(admin_new_pass), admin_username))
                        query("DELETE FROM auth_tokens WHERE user_id=(SELECT id FROM users WHERE username=? AND role='admin')", (admin_username,))
                        query("DELETE FROM password_reset_codes WHERE email=?", (reset_key,))
                        st.session_state.pop("admin_reset_key", None)
                        st.session_state.pop("admin_reset_username", None)
                        st.success("Admin password updated successfully. Please log in with your new password.")
    else:
        st.subheader("Welcome to SHOPHUB")
        st.caption("Enter any username and password to open the customer shopping page.")
        with st.form("customer_login_form"):
            login_name = st.text_input("Username")
            login_pass = st.text_input("Password", type="password")
            login_submit = st.form_submit_button("Login", type="primary", use_container_width=True)
        if login_submit:
            clean_username = login_name.strip()
            if not clean_username or not login_pass:
                st.error("Please enter both username and password.")
            else:
                # Never allow the customer portal to impersonate an administrator.
                admin_match = query("SELECT id FROM users WHERE username=? AND role='admin'", (clean_username,), one=True)
                if admin_match:
                    st.error("This username is reserved for the Admin portal. Please use another username.")
                else:
                    customer_row = query("SELECT id,username,password_hash,role FROM users WHERE username=? AND role='customer'", (clean_username,), one=True)
                    if not customer_row:
                        try:
                            query("INSERT INTO users(username,password_hash,role,created_at) VALUES (?,?,?,?)",
                                  (clean_username, hash_password(login_pass), "customer", datetime.now().isoformat()))
                            customer_row = query("SELECT id,username,password_hash,role FROM users WHERE username=? AND role='customer'", (clean_username,), one=True)
                        except sqlite3.IntegrityError:
                            customer_row = None
                    if customer_row:
                        # Demo-mode customer access: password is accepted as entered, as requested.
                        save_login(customer_row)
                        st.rerun()
                    else:
                        st.error("Could not create or open this customer account. Please try another username.")
    st.stop()

# Enforce portal role on every rerun, not just by hiding navigation.
role = st.session_state.user["role"]
if admin_portal and role != "admin":
    st.error("This account is not authorized for the admin portal.")
    st.stop()
if not admin_portal and role != "customer":
    st.error("Please open the private admin portal to access this account.")
    st.stop()

if role == "admin":
    nav_options = ["Admin Dashboard", "Manage Products", "Manage Orders", "Manage Customers"]
else:
    nav_options = ["Shop", "Product Details", "My Cart", "Wishlist", "My Orders"]
    if st.session_state.page == "Checkout":
        nav_options.append("Checkout")
    if not st.session_state.selected_product_id:
        nav_options.remove("Product Details")
default_page = st.session_state.get("page", "Shop")

if default_page not in nav_options:
    default_page = nav_options[0]

# Use a page-specific widget key so programmatic navigation (for example,
# Wishlist -> Checkout) cannot be overridden by an older radio selection.
page_widget_key = f"top_navigation_{default_page.replace(' ', '_')}"
page = st.radio(
    "Navigation",
    nav_options,
    index=nav_options.index(default_page),
    horizontal=True,
    label_visibility="collapsed",
    key=page_widget_key
)

st.session_state.page = page
st.markdown("---")

# -------------------- CUSTOMER: SHOP --------------------
if page == "Shop" and role == "customer":
    all_products = query("SELECT id,name,gender,category,color,price,image_url,product_url,description FROM products WHERE active=1 ORDER BY id DESC")
    st.markdown("""<div class="hero-wrap"><div class="hero-kicker">THE NEW WAY TO SHOP</div><div class="hero-title">Your World of Shopping<br><span>Starts Here.</span></div><div class="hero-copy">Explore fresh finds, discover your favourites and shop smarter — all in one place. Your next favourite thing is waiting.</div><div class="hero-orbit"></div></div>""", unsafe_allow_html=True)

    st.markdown('<div class="section-kicker">Explore categories</div>', unsafe_allow_html=True)
    category_icons = {"T-Shirts":"👕", "Shirts":"👔", "Tops":"✨", "Shoes":"👟", "Bags":"👜", "Accessories":"⌚", "Beauty":"💄", "Dresses":"👗", "Jeans":"👖", "Bottomwear":"🩳", "Kurtis":"🌸", "Jewellery":"💎"}
    category_names = sorted({p[3] for p in all_products})
    category_cols = st.columns(min(6, max(1, len(category_names))))
    for ci, category_name in enumerate(category_names[:6]):
        with category_cols[ci]:
            st.markdown(f'<div class="category-chip">{category_icons.get(category_name,"🛍️")}<br>{category_name}</div>', unsafe_allow_html=True)

    st.markdown('<div class="section-kicker">Curated collections</div>', unsafe_allow_html=True)
    collection_cols = st.columns(3)
    collection_data = [("Tech & Everyday","Smart picks for daily life","linear-gradient(120deg,#d9e9ff,#eff0ff)"),("Glow & Style","Little things. Big energy.","linear-gradient(120deg,#ffe0eb,#fff0f3)"),("Home & Lifestyle","Make your space yours","linear-gradient(120deg,#e2f3e9,#f6f5e8)")]
    for cc, item in zip(collection_cols, collection_data):
        with cc:
            st.markdown(f'<div class="collection-card" style="background:{item[2]}"><b>{item[0]}</b><small>{item[1]}</small></div>', unsafe_allow_html=True)

    st.markdown('<div class="section-kicker">Find something you love</div>', unsafe_allow_html=True)
    search = st.text_input("🔍 Search products", placeholder="Search crop tops, shirts, shoes...")
    c1, c2, c3, c4 = st.columns(4)
    genders = ["All"] + sorted({p[2] for p in all_products})
    categories = ["All"] + sorted({p[3] for p in all_products})
    colors = ["All"] + sorted({p[4] for p in all_products})
    with c1: gender_filter = st.selectbox("Gender", genders)
    with c2: category_filter = st.selectbox("Category", categories)
    with c3: color_filter = st.selectbox("Color", colors)
    with c4: max_price = st.slider("Maximum price", 100, 10000, 10000, 100)
    sort = st.selectbox("Sort by", ["Recommended", "Price: Low to High", "Price: High to Low"])
    filtered = []
    for p in all_products:
        if search and search.lower() not in (p[1] + " " + p[3] + " " + p[8]).lower(): continue
        if gender_filter != "All" and p[2] != gender_filter: continue
        if category_filter != "All" and p[3] != category_filter: continue
        if color_filter != "All" and p[4] != color_filter: continue
        if p[5] > max_price: continue
        filtered.append(p)
    if sort == "Price: Low to High": filtered.sort(key=lambda x: x[5])
    elif sort == "Price: High to Low": filtered.sort(key=lambda x: x[5], reverse=True)
    st.markdown(f"<div class='section-kicker'>{len(filtered)} PRODUCTS FOUND · HANDPICKED FOR YOU</div>", unsafe_allow_html=True)
    if not filtered:
        st.warning("No products found. Try changing your filters.")
    else:
        cols = st.columns(4)
        for index, p in enumerate(filtered):
            with cols[index % 4]:
                st.markdown('<div class="product-card">', unsafe_allow_html=True)
                st.image(p[6], use_container_width=True)
                st.markdown(f"**{p[1]}**")
                st.caption(f"{p[2]} • {p[3]} • {p[4]}")
                st.markdown(f"### {money(p[5])}")
                stock_now = query("SELECT stock FROM products WHERE id=?", (p[0],), one=True)
                st.caption(f"In stock: {int(stock_now[0] or 0) if stock_now else 0}")
                if st.button("View Details", key=f"view_{p[0]}", use_container_width=True):
                    st.session_state.selected_product_id = p[0]
                    st.session_state.page = "Product Details"
                    st.rerun()
                if st.button("Add to Cart", key=f"cart_{p[0]}", use_container_width=True):
                    st.session_state.cart.append(p[0])
                    st.success("Added to cart.")
                if st.button("♡ Wishlist", key=f"wish_{p[0]}", use_container_width=True):
                    query("INSERT OR IGNORE INTO wishlist(user_id,product_id,created_at) VALUES(?,?,?)", (st.session_state.user["id"],p[0],datetime.now().isoformat()))
                    st.success("Added to wishlist.")
                if p[7] and valid_http_url(p[7]):
                    st.link_button("Visit Store", p[7], key=f"visit_{p[0]}", use_container_width=True)
                st.markdown("</div>", unsafe_allow_html=True)

# Product details are a separate page and always load by the exact database product ID.
if page == "Product Details" and role == "customer":
    selected = get_product(st.session_state.selected_product_id)
    if not selected:
        st.info("Select a product from Shop first.")
    else:
        st.subheader("Product Details")
        left, right = st.columns([1, 1.35])
        with left:
            st.image(selected[6], use_container_width=True)
        with right:
            st.title(selected[1])
            st.caption(f"Product ID: SH-{selected[0]:04d} • {selected[2]} • {selected[3]}")
            st.markdown(f"## {money(selected[5])}")
            st.write(f"**Colour:** {selected[4]}")
            st.write(selected[8] or "Product details are not available.")
            if st.button("Add to Cart", key=f"detail_cart_{selected[0]}"):
                st.session_state.cart.append(selected[0])
                st.success("Added to cart.")
            if st.button("♡ Add to Wishlist", key=f"detail_wish_{selected[0]}"):
                query("INSERT OR IGNORE INTO wishlist(user_id,product_id,created_at) VALUES(?,?,?)", (st.session_state.user["id"],selected[0],datetime.now().isoformat()))
                st.success("Added to wishlist.")
            review_rows = query("SELECT r.rating,r.review,u.username,r.created_at FROM product_reviews r JOIN users u ON u.id=r.user_id WHERE r.product_id=? ORDER BY r.id DESC", (selected[0],))
            if review_rows:
                avg_rating = sum(r[0] for r in review_rows)/len(review_rows)
                st.write(f"⭐ {avg_rating:.1f}/5 from {len(review_rows)} review(s)")
                for rv in review_rows[:5]: st.caption(f"⭐ {rv[0]}/5 • {rv[1]} — {rv[2]}")
            with st.form(f"review_form_{selected[0]}"):
                review_rating = st.select_slider("Your rating", options=[1,2,3,4,5], value=5)
                review_text = st.text_area("Write a review (optional)")
                review_submit = st.form_submit_button("Submit / Update Review")
            if review_submit:
                query("INSERT INTO product_reviews(user_id,product_id,rating,review,created_at) VALUES(?,?,?,?,?) ON CONFLICT(user_id,product_id) DO UPDATE SET rating=excluded.rating,review=excluded.review,created_at=excluded.created_at", (st.session_state.user["id"],selected[0],int(review_rating),review_text.strip(),datetime.now().isoformat()))
                st.success("Your review was saved.")
                st.rerun()
            stock_now = query("SELECT stock FROM products WHERE id=?", (selected[0],), one=True)
            if st.button("Buy Now", key=f"detail_buy_{selected[0]}", type="primary", disabled=not stock_now or int(stock_now[0] or 0) < 1):
                st.session_state.checkout_product_id = selected[0]
                st.session_state.checkout_from_cart = False
                st.session_state.page = "Checkout"
                st.rerun()
            if selected[7] and valid_http_url(selected[7]):
                st.link_button("Visit exact product on store", selected[7])
            else:
                st.warning("This product does not have an external store URL yet. Add its exact URL from the Admin portal.")
            if st.button("Back to Shop"):
                st.session_state.page = "Shop"
                st.rerun()

# -------------------- CUSTOMER: CHECKOUT --------------------

# -------------------- CUSTOMER: CHECKOUT --------------------
if page == "Checkout" and role == "customer":
    st.subheader("Checkout")
    st.caption("Review your product and enter your delivery details.")

    product_id = st.session_state.checkout_product_id
    product = get_product(product_id) if product_id else None

    if not product:
        st.warning("No selected product. Please go back to Shop and select a product.")
        if st.button("Back to Shop", key="checkout_back_to_shop"):
            st.session_state.page = "Shop"
            st.rerun()
    else:
        profile = query(
            "SELECT address, phone, house_flat, city, pincode FROM users WHERE id=?",
            (st.session_state.user["id"],),
            one=True
        ) or ("", "", "", "", "")

        saved_phone = re.sub(r"\D", "", str(profile[1] or ""))
        if len(saved_phone) == 12 and saved_phone.startswith("91"):
            saved_phone = saved_phone[-10:]

        st.markdown("### Your Product")
        product_col, details_col = st.columns([1, 2.2], gap="large")

        with product_col:
            st.image(product[6], use_container_width=True)

        with details_col:
            st.markdown(f"#### {product[1]}")
            st.caption(f"Product ID: SH-{product[0]:04d}")
            st.markdown(f"## {money(product[5])}")

            quantity = st.number_input(
                "Quantity",
                min_value=1,
                max_value=10,
                value=1,
                key=f"checkout_quantity_{product[0]}"
            )

            coupon_input = st.text_input(
                "Coupon code (optional)",
                key="checkout_coupon"
            )

        st.divider()
        st.markdown("### 🚚 Delivery Details")

        with st.form("checkout_address_form", clear_on_submit=False):
            phone = st.text_input(
                "Mobile Number *",
                value=saved_phone,
                placeholder="Enter 10-digit mobile number"
            )
            address = st.text_area(
                "Delivery Address *",
                value=profile[0] or "",
                placeholder="Enter your complete delivery address",
                height=90
            )
            house_flat = st.text_input(
                "House / Flat *",
                value=profile[2] or "",
                placeholder="Enter house or flat number"
            )
            city = st.text_input(
                "City *",
                value=profile[3] or "",
                placeholder="Enter your city"
            )
            pincode = st.text_input(
                "PIN Code *",
                value=profile[4] or "",
                max_chars=6,
                placeholder="Enter 6-digit PIN code"
            )
            place = st.form_submit_button(
                "Place Order",
                type="primary",
                use_container_width=True
            )

        st.caption("* All five delivery fields are required.")

        if place:
            clean_phone = re.sub(r"\D", "", phone)
            clean_pin = re.sub(r"\D", "", pincode)

            if not re.fullmatch(r"[6-9][0-9]{9}", clean_phone):
                st.error("Please enter a valid 10-digit mobile number.")
            elif not address.strip():
                st.error("Please enter your delivery address.")
            elif not house_flat.strip():
                st.error("Please enter your House / Flat number.")
            elif not city.strip():
                st.error("Please enter your city.")
            elif not re.fullmatch(r"[0-9]{6}", clean_pin):
                st.error("Please enter a valid 6-digit PIN code.")
            else:
                discount_value = 0.0
                coupon_used = ""

                if coupon_input.strip():
                    coupon_row = query(
                        "SELECT discount_pct,max_discount FROM coupons WHERE code=? AND active=1",
                        (coupon_input.strip().upper(),),
                        one=True
                    )
                    if not coupon_row:
                        st.error("Invalid or inactive coupon code.")
                        st.stop()

                    discount_value = min(
                        product[5] * int(quantity) * float(coupon_row[0]) / 100.0,
                        float(coupon_row[1] or 0)
                    )
                    coupon_used = coupon_input.strip().upper()

                try:
                    query(
                        """UPDATE users
                           SET phone=?, address=?, house_flat=?, city=?, pincode=?
                           WHERE id=?""",
                        (
                            clean_phone,
                            address.strip(),
                            house_flat.strip(),
                            city.strip(),
                            clean_pin,
                            st.session_state.user["id"]
                        )
                    )
                except sqlite3.IntegrityError:
                    st.error("This mobile number is already linked to another customer account.")
                    st.stop()

                # Keep the original database columns for compatibility with existing orders.
                delivery = (
                    address.strip(),
                    city.strip(),
                    clean_pin,
                    clean_phone,
                    None,
                    None,
                    "",
                    house_flat.strip(),
                    "",
                    ""
                )

                if place_order(
                    product,
                    int(quantity),
                    delivery,
                    discount_value,
                    coupon_used
                ):
                    if (
                        st.session_state.get("checkout_from_cart")
                        and product_id in st.session_state.cart
                    ):
                        st.session_state.cart.remove(product_id)

                    st.session_state.checkout_from_cart = False
                    st.session_state.checkout_product_id = None
                    st.session_state.page = "My Orders"
                    st.session_state.order_success_notice = "Order Placed Successfully! Your order has been confirmed."
                    st.rerun()


# -------------------- CUSTOMER: CART --------------------
if page == "My Cart" and role == "customer":
    st.subheader("🛒 My Shopping Cart")
    if not st.session_state.cart:
        st.info("Your cart is empty.")
    else:
        total = 0
        for idx, product_id in enumerate(list(st.session_state.cart)):
            p = get_product(product_id)
            if not p: continue
            col1, col2, col3 = st.columns([1, 3, 1])
            with col1: st.image(p[6], width=110)
            with col2:
                st.markdown(f"**{p[1]}**")
                st.caption(f"Product ID: SH-{p[0]:04d} • {p[4]}")
                st.write(money(p[5]))
            with col3:
                if st.button("Remove", key=f"remove_cart_{idx}"):
                    st.session_state.cart.pop(idx)
                    st.rerun()
            total += p[5]
        st.divider()
        st.markdown(f"## Cart Total: {money(total)}")
        st.info("Delivery mobile number and address are collected securely on the Checkout page.")
        if st.button("Continue to Checkout", type="primary", use_container_width=True):
            st.session_state.checkout_product_id = st.session_state.cart[0]
            st.session_state.checkout_from_cart = True
            st.session_state.page = "Checkout"
            st.rerun()

# -------------------- CUSTOMER: WISHLIST --------------------

# -------------------- CUSTOMER: WISHLIST --------------------
if page == "Wishlist" and role == "customer":
    st.subheader("♡ My Wishlist")

    wish_rows = query(
        "SELECT p.id,p.name,p.price,p.image_url,p.category "
        "FROM wishlist w JOIN products p ON p.id=w.product_id "
        "WHERE w.user_id=? AND p.active=1 ORDER BY w.id DESC",
        (st.session_state.user["id"],)
    )

    if not wish_rows:
        st.info("Your wishlist is empty. Add products using the Wishlist button in Shop.")

    for wp in wish_rows:
        a, b, c = st.columns([1, 3, 1])

        with a:
            st.image(wp[3], width=100)

        with b:
            st.write(f"**{wp[1]}**")
            st.caption(f"{wp[4]} • {money(wp[2])}")

        with c:
            if st.button("Remove", key=f"wish_remove_{wp[0]}"):
                query(
                    "DELETE FROM wishlist WHERE user_id=? AND product_id=?",
                    (st.session_state.user["id"], wp[0])
                )
                st.rerun()

            if st.button("Buy", key=f"wish_buy_{wp[0]}"):
                st.session_state.checkout_product_id = wp[0]
                st.session_state.checkout_from_cart = False
                st.session_state.page = "Checkout"
                st.rerun()


# -------------------- CUSTOMER: ORDERS --------------------
if page == "My Orders" and role == "customer":
    st.subheader("📦 My Orders & Delivery Tracking")
    order_notice = st.session_state.pop("order_success_notice", None)
    if order_notice:
        st.success(order_notice)
    orders = query("""SELECT id,product_id,product_name,product_image,quantity,unit_price,status,created_at,delivery_address,delivery_city,delivery_pincode,delivery_phone,delivery_latitude,delivery_longitude,discount_amount,coupon_code,delivery_name,delivery_house_flat,delivery_street_area,delivery_state
                      FROM orders WHERE customer_id=? ORDER BY id DESC""", (st.session_state.user["id"],))
    if not orders: st.info("You have not placed any orders yet.")
    for order in orders:
        with st.container(border=True):
            c1,c2 = st.columns([1,3])
            with c1: st.image(order[3], use_container_width=True)
            with c2:
                st.markdown(f"**{order[2]}**")
                st.caption(f"Order #{order[0]} • Product ID: SH-{order[1]:04d}")
                st.write(f"Quantity: {order[4]} • Total: {money(order[5]*order[4])}")
                st.write(f"Ordered: {order[7]}")
                st.write(f"Delivery name: {order[16] or st.session_state.user['username']}")
                delivery_parts = [str(value).strip() for value in (order[17], order[18], order[8], order[9], order[19], order[10]) if value and str(value).strip()]
                st.write(f"Delivery address: {' • '.join(delivery_parts) if delivery_parts else 'Not provided'}")
                st.write(f"Contact: {order[11] or 'Not provided'}")
                st.download_button("Download PDF Invoice", data=make_invoice_pdf(order), file_name=f"SHOPHUB_Invoice_{order[0]}.pdf", mime="application/pdf", key=f"invoice_{order[0]}")
                st.markdown(f"**Current status: {order[6]}**")
                if order[6] == "Cancelled": st.warning("This order was cancelled.")
                else:
                    stages = ORDER_STATUSES[:5]
                    current_index = stages.index(order[6]) if order[6] in stages else 0
                    st.progress((current_index+1)/len(stages), text=f"{order[6]} ({current_index+1}/{len(stages)})")
                    if order[6] in ["Order Placed", "Order Confirmed"]:
                        if st.button("Cancel Order", key=f"cancel_order_{order[0]}"):
                            if update_order_status(order[0], "Cancelled"):
                                st.success("Order cancelled. Stock was returned to inventory; order history is retained.")
                                st.rerun()
                            else:
                                st.error("Could not cancel this order. Please refresh and try again.")
                show_saved_location(order[12], order[13], f"customer_order_location_{order[0]}")

# -------------------- ADMIN DASHBOARD --------------------
if page == "Admin Dashboard" and role == "admin":
    st.subheader("📊 SHOPHUB Business Analytics")
    st.caption("Private overview of store traffic, customers, orders and product performance")
    total_visitors = query("SELECT COUNT(*) FROM visitor_sessions", one=True)[0]
    total_customers = query("SELECT COUNT(*) FROM users WHERE role='customer'", one=True)[0]
    total_logins = query("SELECT COUNT(*) FROM login_events", one=True)[0]
    total_orders = query("SELECT COUNT(*) FROM orders", one=True)[0]
    active_products = query("SELECT COUNT(*) FROM products WHERE active=1", one=True)[0]
    delivered = query("SELECT COUNT(*) FROM orders WHERE status='Delivered'", one=True)[0]
    k1,k2,k3 = st.columns(3)
    k1.metric("Unique Visitors", f"{total_visitors:,}")
    k2.metric("Registered Customers", f"{total_customers:,}")
    k3.metric("Total Login Events", f"{total_logins:,}")
    k4,k5,k6 = st.columns(3)
    k4.metric("Total Orders", f"{total_orders:,}")
    k5.metric("Active Products", f"{active_products:,}")
    k6.metric("Delivered Orders", f"{delivered:,}")

    st.markdown("### Monthly Visitors & Orders")
    visitor_rows = query("SELECT first_seen FROM visitor_sessions ORDER BY first_seen")
    order_rows = query("SELECT created_at FROM orders ORDER BY id")
    monthly = {}
    for (stamp,) in visitor_rows:
        try:
            dt = datetime.fromisoformat(stamp)
            key = dt.strftime("%Y-%m")
            monthly.setdefault(key, {"Month": key, "Visitors": 0, "Orders": 0})["Visitors"] += 1
        except Exception:
            pass
    for (stamp,) in order_rows:
        dt = None
        for fmt in ("%d-%m-%Y %I:%M %p", "%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S"):
            try:
                dt = datetime.strptime(stamp, fmt)
                break
            except Exception:
                continue
        if dt:
            key = dt.strftime("%Y-%m")
            monthly.setdefault(key, {"Month": key, "Visitors": 0, "Orders": 0})["Orders"] += 1
    if monthly:
        chart_df = pd.DataFrame([monthly[k] for k in sorted(monthly)])
        # Fixed-height Plotly column chart: no inner scrolling or zoom/pan controls.
        monthly_long = chart_df.melt(
            id_vars="Month",
            value_vars=["Visitors", "Orders"],
            var_name="Metric",
            value_name="Count"
        )
        monthly_fig = px.bar(
            monthly_long,
            x="Month",
            y="Count",
            color="Metric",
            barmode="group",
            text="Count",
            color_discrete_map={"Visitors": "#55c7b5", "Orders": "#8b7cf6"}
        )
        monthly_fig.update_traces(textposition="outside", cliponaxis=False)
        monthly_fig.update_layout(
            height=360,
            autosize=True,
            margin=dict(t=25, b=35, l=15, r=15),
            xaxis_title="Month",
            yaxis_title="Count",
            legend_title_text="",
            bargap=0.28,
            dragmode=False
        )
        monthly_fig.update_xaxes(type="category", fixedrange=True, automargin=True)
        monthly_fig.update_yaxes(fixedrange=True, rangemode="tozero")
        st.plotly_chart(
            monthly_fig,
            use_container_width=True,
            config={"displayModeBar": False, "scrollZoom": False, "responsive": True},
            key="monthly_visitors_column_chart"
        )
    else:
        st.info("Monthly analytics will appear as visitors and orders are recorded.")

    left, right = st.columns(2)
    with left:
        st.markdown("### Order Status")
        status_rows = query("SELECT status,COUNT(*) FROM orders GROUP BY status")
        if status_rows:
            status_df = pd.DataFrame(status_rows, columns=["Status", "Orders"])
            fig = px.pie(status_df, names="Status", values="Orders", hole=0.58,
                         color_discrete_sequence=["#8b7cf6", "#55c7b5", "#f4b860", "#79a9ed", "#e58ba8", "#9aa3b2"])
            fig.update_layout(margin=dict(t=10,b=10,l=10,r=10), legend_title_text="Status")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No orders yet.")
    with right:
        st.markdown("### Best-selling Products")
        best = query("""SELECT product_name,SUM(quantity) AS units
                        FROM orders GROUP BY product_name ORDER BY units DESC LIMIT 7""")
        if best:
            best_df = pd.DataFrame(best, columns=["Product", "Units Sold"])
            st.bar_chart(best_df.set_index("Product"), horizontal=True, use_container_width=True)
        else:
            st.info("Best sellers will appear after orders are placed.")

    st.markdown("### Orders by City")
    city_rows = query("SELECT COALESCE(NULLIF(delivery_city,''),'Not provided'),COUNT(*) FROM orders GROUP BY COALESCE(NULLIF(delivery_city,''),'Not provided') ORDER BY COUNT(*) DESC")
    if city_rows:
        city_df = pd.DataFrame(city_rows, columns=["City", "Orders"])
        city_fig = px.bar(city_df, x="City", y="Orders", text="Orders", color="City", color_discrete_sequence=["#8b7cf6", "#55c7b5", "#f4b860", "#79a9ed"])
        city_fig.update_layout(height=320, showlegend=False, margin=dict(t=20,b=20,l=10,r=10))
        st.plotly_chart(city_fig, use_container_width=True, config={"displayModeBar":False})
    else:
        st.info("City-wise orders will appear after checkout.")

    st.markdown("### Website Visitors")
    visit_rows = query("SELECT COALESCE(NULLIF(username,''),'Guest visitor'),first_seen,last_seen FROM visitor_sessions ORDER BY last_seen DESC LIMIT 100")
    if visit_rows:
        st.dataframe(pd.DataFrame(visit_rows, columns=["Visitor Username", "First Visit", "Last Visit"]),
                     use_container_width=True, hide_index=True)
    else:
        st.info("Visitor records will appear here as people visit the website.")

    st.markdown("### Customer Accounts & Login History")
    customers = query("""SELECT u.username,u.phone,u.created_at,COUNT(l.id) AS logins,MAX(l.logged_at) AS last_login
                         FROM users u LEFT JOIN login_events l ON l.user_id=u.id
                         WHERE u.role='customer' GROUP BY u.id ORDER BY u.created_at DESC""")
    if customers:
        st.dataframe(pd.DataFrame(customers, columns=["Customer Username", "Mobile Number", "Registered At", "Login Count", "Last Login"]),
                     use_container_width=True, hide_index=True)
    else:
        st.info("No customer accounts yet.")

    st.markdown("### Recent Orders & Delivery Status")
    recent = query("""SELECT o.id,u.username,o.product_name,o.quantity,o.unit_price,o.status,o.created_at
                      FROM orders o JOIN users u ON u.id=o.customer_id ORDER BY o.id DESC LIMIT 15""")
    if recent:
        recent_df = pd.DataFrame(recent, columns=["Order ID", "Customer", "Product", "Qty", "Unit Price", "Status", "Date"])
        recent_df["Total"] = recent_df["Qty"] * recent_df["Unit Price"]
        st.dataframe(recent_df, use_container_width=True, hide_index=True)
    else:
        st.info("No customer orders yet.")

    st.markdown("### Export Store Data")
    export_orders = query("SELECT id,customer_id,product_name,quantity,unit_price,status,created_at,delivery_name,delivery_phone,delivery_house_flat,delivery_street_area,delivery_address,delivery_city,delivery_state,delivery_pincode,delivery_latitude,delivery_longitude FROM orders ORDER BY id DESC")
    export_products = query("SELECT id,name,gender,category,color,price,stock,active FROM products ORDER BY id")
    if export_orders:
        orders_df = pd.DataFrame(export_orders, columns=["Order ID","Customer ID","Product","Quantity","Unit Price","Status","Created At","Delivery Name","Mobile","House / Flat","Street / Area","Additional Address","City","State","PIN","Latitude","Longitude"])
        st.download_button("Download Orders CSV", orders_df.to_csv(index=False).encode("utf-8-sig"), "shophub_orders.csv", "text/csv")
        excel_buffer = io.BytesIO()
        with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
            orders_df.to_excel(writer,index=False,sheet_name="Orders")
            pd.DataFrame(export_products,columns=["Product ID","Name","Gender","Category","Colour","Price","Stock","Active"]).to_excel(writer,index=False,sheet_name="Products")
        st.download_button("Download Orders + Products Excel", excel_buffer.getvalue(), "shophub_admin_report.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

# -------------------- ADMIN: MANAGE PRODUCTS --------------------
if page == "Manage Products" and role == "admin":
    st.subheader("🧾 Manage Products")
    with st.expander("➕ Add a new product", expanded=True):
        with st.form("add_product_form"):
            name = st.text_input("Product name")
            gender = st.selectbox("Gender", ["Men", "Women", "Unisex"])
            category = st.text_input("Category", placeholder="e.g. Tops, Shoes, Bags")
            color = st.selectbox("Colour", ["Black","White","Blue","Pink","Grey","Brown","Gold","Silver","Other"])
            price = st.number_input("Price (₹)", min_value=1.0, value=499.0, step=50.0)
            stock = st.number_input("Opening stock", min_value=0, value=50, step=1)
            image_url = st.text_input("Image URL (https://...)")
            product_url = st.text_input("Exact external product URL (optional)")
            description = st.text_area("Description")
            add_submit = st.form_submit_button("Add Product")
        if add_submit:
            if not name.strip() or not category.strip() or not image_url.strip():
                st.error("Please enter product name, category and image URL.")
            elif not valid_http_url(image_url) or not valid_http_url(product_url):
                st.error("Please use valid http/https URLs.")
            else:
                query("""INSERT INTO products(name,gender,category,color,price,image_url,product_url,description,stock)
                          VALUES (?,?,?,?,?,?,?,?,?)""",
                      (name.strip(),gender,category.strip(),color,price,image_url.strip(),product_url.strip(),description.strip(),int(stock)))
                st.success("Product added.")
                st.rerun()
    products_admin = query("SELECT id,name,price,category,color,active,product_url,stock FROM products ORDER BY id DESC")
    low_stock = query("SELECT COUNT(*) FROM products WHERE active=1 AND COALESCE(stock,0)<=5", one=True)[0]
    st.metric("Low Stock Products (5 or fewer)", low_stock)
    st.markdown("### Product Catalogue")
    for p in products_admin:
        with st.expander(f"SH-{p[0]:04d} • {p[1]} • {money(p[2])}"):
            st.write(f"Category: {p[3]} | Colour: {p[4]} | Active: {'Yes' if p[5] else 'No'} | Stock: {int(p[7] or 0)}")
            with st.form(f"stock_form_{p[0]}"):
                new_stock = st.number_input("Update stock quantity", min_value=0, value=int(p[7] or 0), step=1)
                save_stock = st.form_submit_button("Save Stock")
            if save_stock:
                query("UPDATE products SET stock=? WHERE id=?", (int(new_stock),p[0])); st.success("Stock updated."); st.rerun()
            with st.form(f"store_url_form_{p[0]}"):
                updated_url = st.text_input("Exact Visit Store URL", value=p[6] or "", key=f"store_url_{p[0]}")
                save_url = st.form_submit_button("Save Product Link")
            if save_url:
                if valid_http_url(updated_url):
                    query("UPDATE products SET product_url=? WHERE id=?", (updated_url.strip(), p[0]))
                    st.success("Product link saved.")
                    st.rerun()
                else:
                    st.error("Please enter a valid http/https product URL.")
            if p[5]:
                if st.button("Deactivate product", key=f"deactivate_{p[0]}"):
                    query("UPDATE products SET active=0 WHERE id=?", (p[0],))
                    st.rerun()
            else:
                if st.button("Reactivate product", key=f"reactivate_{p[0]}"):
                    query("UPDATE products SET active=1 WHERE id=?", (p[0],))
                    st.rerun()

# -------------------- ADMIN: MANAGE ORDERS --------------------
if page == "Manage Orders" and role == "admin":
    st.subheader("🚚 Manage Customer Orders")
    all_orders = query("""SELECT o.id,u.username,o.product_name,o.quantity,o.unit_price,o.status,o.created_at,
                          o.delivery_address,o.delivery_city,o.delivery_pincode,o.delivery_phone,o.delivery_latitude,o.delivery_longitude,o.delivery_name,o.delivery_house_flat,o.delivery_street_area,o.delivery_state
                          FROM orders o JOIN users u ON o.customer_id=u.id ORDER BY o.id DESC""")
    if not all_orders:
        st.info("No orders received yet.")
    for order in all_orders:
        with st.expander(f"Order #{order[0]} • {order[1]} • {order[2]} • {order[5]}"):
            st.write(f"Customer: {order[1]}")
            st.write(f"Product: {order[2]} | Quantity: {order[3]} | Total: {money(order[4]*order[3])}")
            st.write(f"Order date: {order[6]}")
            st.write(f"Delivery name: {order[13] or order[1]}")
            delivery_parts = [str(value).strip() for value in (order[14], order[15], order[7], order[8], order[16], order[9]) if value and str(value).strip()]
            st.write(f"Delivery address: {' • '.join(delivery_parts) if delivery_parts else 'Not provided'}")
            st.write(f"Customer phone: {order[10] or 'Not provided'}")
            st.caption(f"Delivery coordinates: {f'{order[11]:.6f}, {order[12]:.6f}' if order[11] is not None and order[12] is not None else 'Not selected'}")
            show_saved_location(order[11], order[12], f"admin_order_location_{order[0]}")
            status_index = ORDER_STATUSES.index(order[5]) if order[5] in ORDER_STATUSES else 0
            new_status = st.selectbox("Update delivery status", ORDER_STATUSES,
                                      index=status_index,
                                      key=f"status_{order[0]}")
            if st.button("Save Status", key=f"save_status_{order[0]}"):
                if update_order_status(order[0], new_status):
                    st.success("Order status updated.")
                    st.rerun()
                else:
                    st.error("Not enough stock to reopen this cancelled order.")

# -------------------- ADMIN: MANAGE CUSTOMERS --------------------
if page == "Manage Customers" and role == "admin":
    st.subheader("👥 Customer Accounts & Checkout Contact Details")
    st.caption("Customer accounts are preserved. Mobile numbers are collected at checkout.")
    customer_rows = query("SELECT id,username,phone,created_at FROM users WHERE role='customer' ORDER BY id DESC")
    for customer in customer_rows:
        with st.expander(f"{customer[1]} • {customer[2] or 'Mobile number not linked'}"):
            st.write(f"Customer ID: {customer[0]} • Registered: {customer[3]}")
            with st.form(f"customer_mobile_form_{customer[0]}"):
                mobile_value = st.text_input("Customer mobile number", value=customer[2] or "")
                save_mobile = st.form_submit_button("Save Mobile Number")
            if save_mobile:
                if not re.fullmatch(r"[0-9+() -]{10,16}", mobile_value.strip()):
                    st.error("Enter a valid mobile number (10-16 characters).")
                elif query("SELECT id FROM users WHERE role='customer' AND phone=? AND id!=?", (mobile_value.strip(),customer[0]), one=True):
                    st.error("This mobile number is already linked to another account.")
                else:
                    query("UPDATE users SET phone=? WHERE id=? AND role='customer'", (mobile_value.strip(),customer[0]))
                    st.success("Mobile number saved. This mobile number is saved for checkout contact.")
                    st.rerun()

st.divider()
st.caption("SHOPHUB Demo • Orders and status are managed in-app. No payment gateway or courier API/live tracking is connected.")


# -------------------- SHOPHUB STOREFRONT FOOTER --------------------
if role == "customer":
    st.markdown("<div style='margin-top:34px;padding:22px 18px;border-radius:18px;background:linear-gradient(110deg,#17183f,#34236e);color:white;text-align:center'><div style='font:800 22px Outfit,sans-serif;letter-spacing:2px;color:white'>✦ SHOPHUB</div><div style='color:#d8d7f3;font-size:12px;margin-top:7px'>Discover more. Love every find. &nbsp; • &nbsp; Secure shopping &nbsp; • &nbsp; Easy returns</div><div style='color:#aaa9d1;font-size:11px;margin-top:13px'>SHOPHUB Demo Store · Customer support · Privacy · Terms</div></div>", unsafe_allow_html=True)
