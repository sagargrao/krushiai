"""Streamlit views for the KrishiAI Agri Store (store page + detection-page recommendations)."""
from __future__ import annotations

import re
from html import escape

import streamlit as st

from dosage_calculator import TANK_CAPACITIES_LITRES, calculate_tank_quantity

import agri_store as store


def _price(T, value) -> str:
    return f"₹{value:,.0f}" if value is not None else T["store_price_unavailable"]


def _pack_label(T, pack) -> str:
    """Store price, MRP when higher, and availability when the store publishes it."""
    text = _price(T, pack["price_inr"])
    if pack["price_inr"] and pack["mrp_inr"] and pack["mrp_inr"] > pack["price_inr"]:
        text += f" ({T['store_mrp']} {_price(T, pack['mrp_inr'])})"
    if pack["in_stock"] is not None:
        text += f" · {T['store_in_stock'] if pack['in_stock'] else T['store_out_of_stock']}"
    return text


def _badge(T, product) -> str:
    return f'<span class="status-pill status-healthy">✅ {T["store_verified"]} · {escape(product.get("last_verified", ""))}</span>'


def _buy_link(T, product, target=st):
    if product["retailer_url"]:
        target.link_button(f"🛒 {T['store_buy_retailer']}", product["retailer_url"], use_container_width=True)
    else:
        _search_link(T, re.split(r"[(–]", product["product_name"])[0].strip(), target)


def _search_link(T, term: str, target=st):
    target.link_button(f"🔎 {T['store_search_bighaat']}: {term}", store.search_url(term), use_container_width=True)


def _image(T, product):
    if product["image_url"]:
        st.image(product["image_url"], use_container_width=True)
    else:
        st.markdown(f'<div class="k-card" style="min-height:110px;display:flex;align-items:center;'
                    f'justify-content:center;text-align:center;">📦<br>{T["verified_placeholder"]}</div>',
                    unsafe_allow_html=True)


def _links(T, product):
    c1, c2 = st.columns(2)
    _buy_link(T, product, c1)
    if product["official_info_url"]:
        c2.link_button(f"ℹ️ {T['store_official_info']}", product["official_info_url"], use_container_width=True)


def _card(T, product, prefix: str):
    ss = st.session_state
    with st.container(border=True):
        _image(T, product)
        st.markdown(
            f'{_badge(T, product)}<h4 style="margin:0.5rem 0 0.2rem 0">{escape(product["product_name"])}</h4>'
            f'<p class="muted" style="margin:0">{escape(product["brand"])} · {T["store_cat_" + product["category"]]}</p>'
            f'<p style="margin:0.35rem 0">{escape(product.get("description", ""))}</p>'
            f'<p class="muted" style="margin:0;font-size:0.85rem">🌱 {escape(", ".join(product["crops"]) or "—")}</p>',
            unsafe_allow_html=True)
        packs = {p["size"]: p for p in product["packs"]}
        size = st.selectbox(T["store_pack"], list(packs), key=f"{prefix}_pack_{product['product_id']}",
                            format_func=lambda s: f"{s} — {_pack_label(T, packs[s])}")
        b1, b2 = st.columns(2)
        if b1.button(T["store_view"], key=f"{prefix}_view_{product['product_id']}", use_container_width=True):
            ss.store_product = product["product_id"]
            st.rerun()
        if b2.button(f"➕ {T['store_add']}", key=f"{prefix}_add_{product['product_id']}", type="primary",
                     use_container_width=True, disabled=packs[size]["in_stock"] is False):
            if store.cart_add(ss.cart, product, size):
                st.toast(T["store_added"])
            else:
                st.toast(T["store_price_unavailable"])
        _buy_link(T, product)


def _grid(T, products, prefix, cols=3):
    for i in range(0, len(products), cols):
        row = st.columns(cols)
        for col, product in zip(row, products[i:i + cols]):
            with col:
                _card(T, product, prefix)


def _details(T, product):
    ss = st.session_state
    if st.button(f"← {T['store_back']}", key="store_back"):
        ss.store_product = None
        st.rerun()
    left, right = st.columns([0.9, 1.4], gap="large")
    with left:
        _image(T, product)
    with right:
        st.markdown(f'{_badge(T, product)}<h2 style="margin:0.6rem 0 0.2rem 0">{escape(product["product_name"])}</h2>',
                    unsafe_allow_html=True)
        rows = [
            (T["store_brand"], product["brand"]),
            (T["store_manufacturer"], product.get("manufacturer", "")),
            (T["store_category"], T["store_cat_" + product["category"]]),
            (T["store_crops"], ", ".join(product["crops"])),
            (T["store_use"], product.get("intended_use", "")),
            (T["store_formulation"], product.get("formulation", "")),
            (T["store_seller"], product.get("seller", "")),
        ]
        # Fertilizer nutrient content and pesticide active ingredients are kept visibly apart.
        if product.get("nutrients"):
            rows.insert(3, (T["store_nutrients"], product["nutrients"]))
        if product.get("active_ingredient"):
            rows.insert(3, (T["store_active"], product["active_ingredient"]))
        for label, value in rows:
            if value:
                st.markdown(f"**{label}:** {escape(str(value))}")
        st.markdown(f"**{T['store_packs_prices']}:**")
        for pack in product["packs"]:
            st.markdown(f"- {escape(pack['size'])}: **{_pack_label(T, pack)}**")
        if product.get("price_note"):
            st.caption(escape(product["price_note"]))
        if product.get("warnings"):
            st.warning(f"**{T['store_warnings']}:** {escape(product['warnings'])}")
        if product["category"] in store.DISEASE_CATEGORIES:
            st.info(T["store_label_only"])
        if product["source_url"]:
            st.caption(f"{T['store_source']}: {product['source_url']}")
        _links(T, product)
        packs = {p["size"]: p for p in product["packs"]}
        size = st.selectbox(T["store_pack"], list(packs), key="detail_pack")
        if st.button(f"➕ {T['store_add']}", key="detail_add", type="primary", disabled=packs[size]["in_stock"] is False):
            st.toast(T["store_added"] if store.cart_add(ss.cart, product, size) else T["store_price_unavailable"])


def _cart(T, products):
    ss = st.session_state
    lines = store.cart_lines(ss.cart, products)
    st.markdown(f"### 🛒 {T['store_cart']}")
    if not lines:
        st.info(T["store_cart_empty"])
        return
    for line in lines:
        c1, c2, c3, c4 = st.columns([3, 1.2, 1.3, 0.8], vertical_alignment="center")
        c1.markdown(f"**{escape(line['product']['product_name'])}** · {escape(line['size'])}  \n"
                    f"₹{line['unit_price']:,.0f} × {line['qty']} = **₹{line['line_total']:,.0f}**")
        # Key includes qty so "Add" from a card is not overwritten by the old widget state.
        qty = c2.number_input(T["store_qty"], min_value=1, max_value=store.MAX_QTY, step=1, value=line["qty"],
                              key=f"qty_{line['key']}_{line['qty']}", label_visibility="collapsed")
        if qty != line["qty"]:
            store.cart_set(ss.cart, line["key"], int(qty))
            st.rerun()
        c3.markdown(f"₹{line['line_total']:,.0f}")
        if c4.button("🗑", key=f"rm_{line['key']}", help=T["store_remove"]):
            store.cart_set(ss.cart, line["key"], 0)
            st.rerun()
    st.markdown(f"#### {T['store_total']}: ₹{store.cart_total(lines):,.0f}")
    st.caption(T["store_cart_note"])
    if st.button(T["store_clear_cart"], key="store_clear_cart"):
        ss.cart = {}
        st.rerun()


def render_store(T: dict) -> None:
    ss = st.session_state
    ss.setdefault("cart", {})
    ss.setdefault("store_product", None)
    products = store.load_catalogue()

    count = store.cart_count(ss.cart)
    st.markdown(
        f'<div class="section-header" style="margin-top:0;display:flex;justify-content:space-between;align-items:center;">'
        f'<div><h1 class="section-title">🛍️ {T["store_title"]}</h1><p class="section-sub">{T["store_sub"]}</p></div>'
        f'<span class="crop-pill">🛒 {T["store_cart"]}: {count}</span></div>',
        unsafe_allow_html=True)
    st.caption(T["store_disclaimer"])

    selected = store.find(products, ss.store_product) if ss.store_product else None
    if selected:
        _details(T, selected)
        return

    tab_shop, tab_cart = st.tabs([f"🛍️ {T['store_browse']}", f"🛒 {T['store_cart']} ({count})"])
    with tab_shop:
        f1, f2, f3, f4 = st.columns([2.2, 1.4, 1.3, 1.3])
        query = f1.text_input(T["store_search"], key="store_query", placeholder=T["store_search_ph"])
        cat_options = [None] + store.CATEGORIES
        category = f2.selectbox(T["store_category"], cat_options, key="store_cat",
                                format_func=lambda c: T["store_all"] if c is None else
                                f"{T['store_cat_' + c]} ({sum(p['category'] == c for p in products)})")
        crops = sorted({c for p in products for c in p["crops"]})
        crop = f3.selectbox(T["store_crops"], [None] + crops, key="store_crop",
                            format_func=lambda c: T["store_all"] if c is None else c)
        sort = f4.selectbox(T["store_sort"], store.SORTS, key="store_sort", format_func=lambda s: T["store_sort_" + s])

        found = store.search(products, query, category, crop, sort)
        st.markdown(f"### ✅ {T['store_genuine_title']} ({len(found)})")
        if found:
            _grid(T, found, "g")
        else:
            st.info(T["store_no_results"])
        if query.strip():
            _search_link(T, query.strip())
    with tab_cart:
        _cart(T, products)


def render_recommendations(T: dict, crop: str, raw_class: str) -> None:
    """'Recommended Products for Your Crop' block on the detection result page."""
    st.markdown(f"### 🛍️ {T['store_rec_title']}")
    groups = store.recommend(store.load_catalogue(), crop, raw_class)
    if not any(groups.values()):
        st.info(T["store_rec_none"])
        return
    st.caption(T["store_rec_note"])
    for name, products in groups.items():
        if products and name != "disease_management":  # shown in the treatment section above
            st.markdown(f"#### {T['store_rec_' + name]}")
            for p in products:
                c1, c2, c3 = st.columns([0.5, 2, 1.3], vertical_alignment="center")
                if p["image_url"]:
                    c1.image(p["image_url"], use_container_width=True)
                best = min(p["packs"], key=lambda k: (k["in_stock"] is False, k["price_inr"] or float("inf")))
                c2.markdown(f"**{escape(p['product_name'])}** ({escape(p['brand'])}) — {escape(best['size'])}: {_pack_label(T, best)}")
                _buy_link(T, p, c3)


def render_treatment_products(T: dict, crop: str, raw_class: str) -> None:
    """Products whose label lists this exact crop + disease, with label dose and tank calculator.

    Without a label match the farmer gets a BigHaat search link, not a guessed product.
    """
    products = store.recommend(store.load_catalogue(), crop, raw_class)["disease_management"]
    if not products:
        st.info(T["no_verified_product"])
        term = store.disease_search_term(raw_class)
        if term:
            st.caption(T["store_search_note"])
            _search_link(T, term)
        return
    st.caption(T["store_treat_note"])
    for product in products:
        with st.container(border=True):
            left, right = st.columns([0.7, 1.6], gap="medium")
            with left:
                _image(T, product)
            with right:
                st.markdown(f'{_badge(T, product)}<h4 style="margin:0.5rem 0 0.2rem 0">{escape(product["product_name"])}</h4>'
                            f'<p class="muted" style="margin:0">{escape(product.get("manufacturer", ""))}</p>',
                            unsafe_allow_html=True)
                st.markdown(f"**{T['store_active']}:** {escape(product.get('active_ingredient', ''))}  \n"
                            f"**{T['store_packs_prices']}:** "
                            + ", ".join(f"{escape(p['size'])} {_pack_label(T, p)}" for p in product["packs"]))
                dose = product.get("label_doses", {}).get(raw_class, {})
                if dose.get("text"):
                    st.markdown(f"**{T['store_label_dose']}:** {escape(dose['text'])}")
                if product.get("warnings"):
                    st.warning(escape(product["warnings"]))
                _links(T, product)
            st.markdown(f"**🪣 {T['tank_calculator']}**")
            if dose.get("label_rate"):
                tank = st.selectbox(T["tank_capacity"], TANK_CAPACITIES_LITRES, index=3,
                                    key=f"tank_{product['product_id']}", format_func=lambda v: f"{v:g} L")
                calc = calculate_tank_quantity(dose, float(tank))
                if calc["verified"]:
                    st.success(f"{T['product_quantity']}: **{calc['quantity']:g} {calc['unit']}**  \n{calc['explanation']}")
                else:
                    st.warning(T["dosage_unverified"])
            else:
                st.caption(T["store_dose_range"] if dose.get("text") else T["dosage_unverified"])
            st.caption(f"{T['store_source']}: {product['source_url']}")
