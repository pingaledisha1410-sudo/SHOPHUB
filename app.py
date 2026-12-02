import streamlit as st
import sqlite3
import hashlib
import hmac
import secrets
import os
from datetime import datetime
from urllib.parse import urlparse

# -------------------- PAGE CONFIG & THEME --------------------
st.set_page_config(page_title="SHOPHUB", page_icon="🛍️", layout="wide")

st.markdown("""
<style>
.stApp { background: #f7f8fc; color: #24243a; }
[data-testid="stSidebar"] { background: #ffffff; border-right: 1px solid #ececf4; }
h1, h2, h3 { color: #292746; }
div.stButton > button, div.stDownloadButton > button {
    border-radius: 10px; border: 1px solid #d9d5f2;
    background: #eeeaff; color: #3f367d; font-weight: 600;
}
div.stButton > button:hover { background: #ded8ff; border-color: #a99dec; color: #30266d; }
[data-testid="stMetric"] {
    background: #ffffff; padding: 14px; border-radius: 12px;
    border: 1px solid #ececf4;
}
.product-card {
    background: #ffffff; border: 1px solid #ececf4; border-radius: 14px;
    padding: 12px; margin-bottom: 8px;
}
div[data-testid="stExpander"] { background: #ffffff; border-radius: 12px; }
.small-note { color: #6b6884; font-size: 0.88rem; }
</style>
""", unsafe_allow_html=True)

DB_FILE = "shophub.db"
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

# -------------------- SESSION STATE --------------------
for key, default in {
    "user": None, "page": "Shop", "selected_product_id": None,
    "checkout_product_id": None, "cart": []
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

def money(value):
    return f"₹{float(value):,.0f}"

def valid_http_url(value):
    if not value:
        return True
    parsed = urlparse(value.strip())
    return parsed.scheme in ("http", "https") and bool(parsed.netloc)

def get_product(product_id):
    return query("SELECT id,name,gender,category,color,price,image_url,product_url,description FROM products WHERE id=? AND active=1", (product_id,), one=True)

def place_order(product, quantity=1):
    user = st.session_state.user
    if not user:
        st.error("Please log in as a customer first.")
        return
    query("""INSERT INTO orders
        (customer_id,product_id,product_name,product_image,quantity,unit_price,status,created_at)
        VALUES (?,?,?,?,?,?,?,?)""",
        (user["id"], product[0], product[1], product[6], quantity, product[5],
         "Order Placed", datetime.now().strftime("%d-%m-%Y %I:%M %p")))

# -------------------- HEADER --------------------
st.title("🛍️ SHOPHUB")
st.caption("Discover products • Shop smart • Track your orders")

if st.session_state.user:
    current_user = st.session_state.user
    st.sidebar.success(f"Logged in: {current_user['username']} ({current_user['role'].title()})")
    if st.sidebar.button("Log out", use_container_width=True):
        st.session_state.user = None
        st.session_state.page = "Shop"
        st.session_state.selected_product_id = None
        st.session_state.checkout_product_id = None
        st.session_state.cart = []
        st.rerun()

# -------------------- FIRST RUN: CREATE ADMIN --------------------
admin_count = query("SELECT COUNT(*) FROM users WHERE role='admin'", one=True)[0]
if admin_count == 0:
    st.info("Welcome! First, create your private Admin account. This setup appears only once.")
    with st.form("first_admin_form"):
        admin_name = st.text_input("Choose Admin Username")
        admin_pass = st.text_input("Choose Admin Password", type="password")
        admin_confirm = st.text_input("Confirm Admin Password", type="password")
        submitted = st.form_submit_button("Create Admin Account")
    if submitted:
        if len(admin_name.strip()) < 3:
            st.error("Username must contain at least 3 characters.")
        elif len(admin_pass) < 8:
            st.error("Password must contain at least 8 characters.")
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

# -------------------- AUTH --------------------
if not st.session_state.user:
    login_tab, signup_tab = st.tabs(["🔐 Login", "✨ Customer Sign Up"])
    with login_tab:
        with st.form("login_form"):
            login_name = st.text_input("Username")
            login_pass = st.text_input("Password", type="password")
            login_submit = st.form_submit_button("Login", use_container_width=True)
        if login_submit:
            user_row = query("SELECT id,username,password_hash,role FROM users WHERE username=?",
                             (login_name.strip(),), one=True)
            if user_row and verify_password(login_pass, user_row[2]):
                st.session_state.user = {"id": user_row[0], "username": user_row[1], "role": user_row[3]}
                st.session_state.page = "Admin Dashboard" if user_row[3] == "admin" else "Shop"
                st.rerun()
            else:
                st.error("Incorrect username or password.")
    with signup_tab:
        with st.form("signup_form"):
            new_name = st.text_input("Create Username")
            new_pass = st.text_input("Create Password", type="password")
            confirm_pass = st.text_input("Confirm Password", type="password")
            signup_submit = st.form_submit_button("Create Customer Account", use_container_width=True)
        if signup_submit:
            if len(new_name.strip()) < 3:
                st.error("Username must contain at least 3 characters.")
            elif len(new_pass) < 8:
                st.error("Password must contain at least 8 characters.")
            elif new_pass != confirm_pass:
                st.error("Passwords do not match.")
            else:
                try:
                    query("INSERT INTO users(username,password_hash,role,created_at) VALUES (?,?,?,?)",
                          (new_name.strip(), hash_password(new_pass), "customer", datetime.now().isoformat()))
                    st.success("Account created. Please log in.")
                except sqlite3.IntegrityError:
                    st.error("This username is already taken.")
    st.stop()

# -------------------- NAVIGATION --------------------
role = st.session_state.user["role"]
if role == "admin":
    nav_options = ["Admin Dashboard", "Manage Products", "Manage Orders"]
else:
    nav_options = ["Shop", "My Cart", "My Orders", "My Profile"]
    # Keep the selected checkout page available after Streamlit reruns.
    if st.session_state.page == "Checkout":
        nav_options.append("Checkout")

default_page = st.session_state.page if st.session_state.page in nav_options else nav_options[0]
page = st.sidebar.radio("Navigation", nav_options, index=nav_options.index(default_page))
st.session_state.page = page

# -------------------- CUSTOMER: SHOP --------------------
if page == "Shop" and role == "customer":
    st.subheader("Find your next favourite")
    search = st.text_input("🔍 Search products", placeholder="Search crop tops, shirts, shoes...")
    c1, c2, c3, c4 = st.columns(4)
    all_products = query("SELECT id,name,gender,category,color,price,image_url,product_url,description FROM products WHERE active=1 ORDER BY id DESC")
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
    st.write(f"**{len(filtered)} products found**")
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
                if st.button("View Details", key=f"view_{p[0]}", use_container_width=True):
                    st.session_state.selected_product_id = p[0]
                    st.rerun()
                if st.button("Add to Cart", key=f"cart_{p[0]}", use_container_width=True):
                    st.session_state.cart.append(p[0])
                    st.success("Added to cart.")
                st.markdown("</div>", unsafe_allow_html=True)

    selected_id = st.session_state.selected_product_id
    if selected_id:
        selected = get_product(selected_id)
        if selected:
            st.divider()
            st.subheader("Product Details")
            left, right = st.columns([1, 1.4])
            with left: st.image(selected[6], use_container_width=True)
            with right:
                st.title(selected[1])
                st.caption(f"Product ID: SH-{selected[0]:04d}")
                st.markdown(f"## {money(selected[5])}")
                st.write(f"**Category:** {selected[3]}  |  **Colour:** {selected[4]}")
                st.write(selected[8] or "Product details are not available.")
                b1, b2 = st.columns(2)
                with b1:
                    if st.button("Buy Now", key=f"buy_{selected[0]}", type="primary", use_container_width=True):
                        st.session_state.checkout_product_id = selected[0]
                        st.session_state.page = "Checkout"
                        st.rerun()
                with b2:
                    if st.button("Close Details", key="close_details", use_container_width=True):
                        st.session_state.selected_product_id = None
                        st.rerun()
                if selected[7]:
                    st.link_button("Open exact store product", selected[7], use_container_width=True)
                else:
                    st.info("Exact external store URL has not been added yet. Your selected SHOPHUB product will remain the same in checkout.")

# -------------------- CUSTOMER: CHECKOUT --------------------
if page == "Checkout" and role == "customer":
    st.subheader("Checkout")
    product_id = st.session_state.checkout_product_id
    product = get_product(product_id) if product_id else None
    if not product:
        st.warning("No selected product. Please go back to Shop and select a product.")
        if st.button("Back to Shop"):
            st.session_state.page = "Shop"
            st.rerun()
    else:
        a, b = st.columns([1, 1.5])
        with a: st.image(product[6], use_container_width=True)
        with b:
            st.markdown(f"### {product[1]}")
            st.caption(f"Product ID: SH-{product[0]:04d}")
            st.markdown(f"## {money(product[5])}")
            st.write(f"Colour: {product[4]} • Category: {product[3]}")
            quantity = st.number_input("Quantity", min_value=1, max_value=10, value=1)
            st.info("Demo checkout: no real payment is collected.")
            if st.button("Place Demo Order", type="primary", use_container_width=True):
                place_order(product, int(quantity))
                st.session_state.checkout_product_id = None
                st.session_state.page = "My Orders"
                st.success("Your order has been placed.")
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
        if st.button("Place orders for all cart items", type="primary"):
            for product_id in list(st.session_state.cart):
                p = get_product(product_id)
                if p: place_order(p, 1)
            st.session_state.cart = []
            st.session_state.page = "My Orders"
            st.success("Your demo orders have been placed.")
            st.rerun()

# -------------------- CUSTOMER: ORDERS --------------------
if page == "My Orders" and role == "customer":
    st.subheader("📦 My Orders & Delivery Tracking")
    orders = query("""SELECT id,product_id,product_name,product_image,quantity,unit_price,status,created_at
                      FROM orders WHERE customer_id=? ORDER BY id DESC""", (st.session_state.user["id"],))
    if not orders:
        st.info("You have not placed any orders yet.")
    for order in orders:
        with st.container(border=True):
            c1, c2 = st.columns([1, 3])
            with c1: st.image(order[3], use_container_width=True)
            with c2:
                st.markdown(f"**{order[2]}**")
                st.caption(f"Order #{order[0]} • Product ID: SH-{order[1]:04d}")
                st.write(f"Quantity: {order[4]} • Total: {money(order[5] * order[4])}")
                st.write(f"Ordered: {order[7]}")
                st.markdown(f"**Current status: {order[6]}**")
                if order[6] == "Cancelled":
                    st.warning("This order was cancelled.")
                else:
                    stages = ORDER_STATUSES[:5]
                    current_index = stages.index(order[6]) if order[6] in stages else 0
                    st.progress((current_index + 1) / len(stages), text=f"{order[6]} ({current_index+1}/{len(stages)})")

# -------------------- CUSTOMER: PROFILE --------------------
if page == "My Profile" and role == "customer":
    st.subheader("My Profile")
    st.write(f"**Username:** {st.session_state.user['username']}")
    st.write("Your account is registered as a SHOPHUB customer.")

# -------------------- ADMIN DASHBOARD --------------------
if page == "Admin Dashboard" and role == "admin":
    st.subheader("📊 Admin Dashboard")
    total_products = query("SELECT COUNT(*) FROM products WHERE active=1", one=True)[0]
    total_customers = query("SELECT COUNT(*) FROM users WHERE role='customer'", one=True)[0]
    total_orders = query("SELECT COUNT(*) FROM orders", one=True)[0]
    delivered = query("SELECT COUNT(*) FROM orders WHERE status='Delivered'", one=True)[0]
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Active Products", total_products)
    m2.metric("Customers", total_customers)
    m3.metric("Total Orders", total_orders)
    m4.metric("Delivered", delivered)
    recent = query("""SELECT id,product_name,quantity,unit_price,status,created_at
                      FROM orders ORDER BY id DESC LIMIT 10""")
    st.markdown("### Recent Orders")
    if recent:
        st.dataframe([{"Order ID": r[0], "Product": r[1], "Qty": r[2], "Total": money(r[3]*r[2]), "Status": r[4], "Date": r[5]} for r in recent], use_container_width=True)
    else:
        st.info("No customer orders yet.")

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
                query("""INSERT INTO products(name,gender,category,color,price,image_url,product_url,description)
                          VALUES (?,?,?,?,?,?,?,?)""",
                      (name.strip(),gender,category.strip(),color,price,image_url.strip(),product_url.strip(),description.strip()))
                st.success("Product added.")
                st.rerun()
    products_admin = query("SELECT id,name,price,category,color,active FROM products ORDER BY id DESC")
    st.markdown("### Product Catalogue")
    for p in products_admin:
        with st.expander(f"SH-{p[0]:04d} • {p[1]} • {money(p[2])}"):
            st.write(f"Category: {p[3]} | Colour: {p[4]} | Active: {'Yes' if p[5] else 'No'}")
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
    all_orders = query("""SELECT o.id,u.username,o.product_name,o.quantity,o.unit_price,o.status,o.created_at
                          FROM orders o JOIN users u ON o.customer_id=u.id ORDER BY o.id DESC""")
    if not all_orders:
        st.info("No orders received yet.")
    for order in all_orders:
        with st.expander(f"Order #{order[0]} • {order[1]} • {order[2]} • {order[5]}"):
            st.write(f"Customer: {order[1]}")
            st.write(f"Product: {order[2]} | Quantity: {order[3]} | Total: {money(order[4]*order[3])}")
            st.write(f"Order date: {order[6]}")
            new_status = st.selectbox("Update delivery status", ORDER_STATUSES,
                                      index=ORDER_STATUSES.index(order[5]),
                                      key=f"status_{order[0]}")
            if st.button("Save Status", key=f"save_status_{order[0]}"):
                query("UPDATE orders SET status=? WHERE id=?", (new_status,order[0]))
                st.success("Order status updated.")
                st.rerun()

st.divider()
st.caption("SHOPHUB Demo • Sample catalogue and demo checkout. No real payment or courier live-tracking is connected.")
