"""Floating KrishiAI assistant widget for Streamlit.

`render_chat_widget()` is called exactly once from app.py, after the page
content, so the same floating button and chat window are available on every
page (Home, Disease Detection, results, Model Performance, About). The button
and the window are fixed to the bottom-right corner via CSS on Streamlit's
keyed containers, so they stay visible while scrolling and do not overlap the
top navigation.

All AI calls happen server-side in chatbot.answer(); no key ever reaches the
browser.
"""
from __future__ import annotations

import logging

import streamlit as st

import chatbot

logger = logging.getLogger("krishiai.chat_ui")

TYPING_HTML = (
    '<div class="kchat-typing" aria-label="typing"><span></span><span></span><span></span></div>'
)


def _css(colors: dict, dark: bool) -> str:
    user_bg = colors["primary"]
    bot_bg = colors["bg_soft"]
    return f"""
<style>
.st-key-krishi_chat_fab {{
    position: fixed !important; right: 1.4rem; bottom: 1.4rem; z-index: 999991;
    width: auto !important;
}}
.st-key-krishi_chat_fab button {{
    width: 3.6rem; height: 3.6rem; min-height: 3.6rem; border-radius: 50% !important;
    background: {colors["primary"]} !important; color: #fff !important; border: 2px solid {colors["secondary"]} !important;
    box-shadow: 0 10px 26px rgba(22,101,52,0.35); font-size: 1.55rem; padding: 0 !important;
}}
.st-key-krishi_chat_fab button:hover {{ background: {colors["primary_hover"]} !important; transform: translateY(-1px); }}
.st-key-krishi_chat_fab button p {{ font-size: 1.55rem !important; color: #fff !important; }}
.st-key-krishi_chat_panel {{
    position: fixed !important; right: 1.4rem; bottom: 5.9rem; z-index: 999990;
    width: min(400px, calc(100vw - 1.6rem)) !important;
    height: min(520px, calc(100vh - 8rem)); max-height: calc(100vh - 8rem);
    background: {colors["card"]}; border: 1px solid {colors["border"]}; border-radius: 20px;
    box-shadow: 0 18px 48px rgba(0,0,0,{0.45 if dark else 0.18}); padding: 0.8rem 0.85rem 0.6rem 0.85rem;
    display: flex; flex-direction: column; min-height: 0; overflow: hidden; gap: 0.45rem !important;
}}
.st-key-krishi_chat_panel.kchat-min, .st-key-krishi_chat_min {{ max-height: none; }}
.st-key-krishi_chat_header {{ gap: 0.25rem !important; flex: 0 0 auto; }}
.st-key-krishi_chat_panel > div:has(.st-key-krishi_chat_messages) {{ flex: 1 1 auto; min-height: 0; }}
.st-key-krishi_chat_header button {{
    min-height: 2rem; height: 2rem; padding: 0 0.45rem !important; border-radius: 10px !important;
}}
.kchat-title {{ font-weight: 800; color: {colors["heading"]}; font-size: 1.02rem; line-height: 1.2; }}
.kchat-sub {{ font-size: 0.74rem; color: {colors["muted"]}; line-height: 1.25; }}
.st-key-krishi_chat_messages {{
    display: flex !important; flex-direction: column !important;
    flex: 1 1 auto; min-height: 0; overflow-y: auto; overscroll-behavior: contain;
    scrollbar-gutter: stable; scrollbar-width: thin;
    scrollbar-color: {colors["secondary"]} {colors["bg_soft"]}; padding-right: 0.2rem;
}}
.st-key-krishi_chat_messages::-webkit-scrollbar {{ width: 8px; }}
.st-key-krishi_chat_messages::-webkit-scrollbar-track {{
    background: {colors["bg_soft"]}; border-radius: 999px;
}}
.st-key-krishi_chat_messages::-webkit-scrollbar-thumb {{
    background: {colors["secondary"]}; border: 2px solid {colors["bg_soft"]}; border-radius: 999px;
}}
.st-key-krishi_chat_messages::-webkit-scrollbar-thumb:hover {{ background: {colors["primary_hover"]}; }}
.st-key-krishi_chat_form {{ flex: 0 0 auto; }}
.st-key-krishi_chat_messages [data-testid="stChatMessage"] {{
    padding: 0.55rem 0.7rem; border-radius: 14px; margin-bottom: 0.35rem; background: {bot_bg};
}}
.st-key-krishi_chat_messages [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {{
    background: {user_bg}; flex-direction: row-reverse; text-align: right;
}}
.st-key-krishi_chat_messages [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) p {{
    color: #fff !important;
}}
.st-key-krishi_chat_messages [data-testid="stChatMessage"] p,
.st-key-krishi_chat_messages [data-testid="stChatMessage"] li {{ font-size: 0.9rem; line-height: 1.45; }}
.kchat-scan {{
    font-size: 0.78rem; background: {colors["pill_bg"]}; color: {colors["pill_text"]};
    border-radius: 10px; padding: 0.35rem 0.55rem; font-weight: 600;
}}
.kchat-typing {{ display: inline-flex; gap: 4px; padding: 0.3rem 0; }}
.kchat-typing span {{
    width: 7px; height: 7px; border-radius: 50%; background: {colors["secondary"]};
    animation: kchat-bounce 1.2s infinite ease-in-out;
}}
.kchat-typing span:nth-child(2) {{ animation-delay: 0.15s; }}
.kchat-typing span:nth-child(3) {{ animation-delay: 0.3s; }}
@keyframes kchat-bounce {{ 0%, 80%, 100% {{ transform: scale(0.6); opacity: 0.5; }} 40% {{ transform: scale(1); opacity: 1; }} }}
.st-key-krishi_chat_form [data-testid="stForm"] {{ border: none; padding: 0; }}
/* Keep page content (footer) clear of the floating button */
.k-footer {{ padding-bottom: 4.8rem !important; }}
@media (max-width: 640px) {{
    .st-key-krishi_chat_fab {{ right: 0.9rem; bottom: 0.9rem; }}
    .st-key-krishi_chat_panel {{
        right: 0.8rem; bottom: 5.1rem; height: calc(100vh - 6.5rem); max-height: calc(100vh - 6.5rem);
    }}
}}
@media print {{ .st-key-krishi_chat_fab, .st-key-krishi_chat_panel {{ display: none !important; }} }}
</style>
"""


def _init_state():
    ss = st.session_state
    ss.setdefault("chat_open", False)
    ss.setdefault("chat_minimized", False)
    ss.setdefault("chat_history", [])
    ss.setdefault("chat_pending", None)


def _scan_for_chat():
    ss = st.session_state
    if ss.get("prediction") and ss.get("uploaded_bytes") is not None:
        return ss.prediction
    return None


def render_chat_widget(T: dict, lang: str, colors: dict, dark: bool) -> None:
    """Render the single, globally mounted floating assistant."""
    _init_state()
    ss = st.session_state
    st.markdown(_css(colors, dark), unsafe_allow_html=True)

    with st.container(key="krishi_chat_fab"):
        fab_label = "✕" if ss.chat_open else "💬"
        if st.button(fab_label, key="chat_fab_btn", help=T["chat_close"] if ss.chat_open else T["chat_open"]):
            ss.chat_open = not ss.chat_open
            ss.chat_minimized = False
            st.rerun()

    if not ss.chat_open:
        return

    status = chatbot.provider_status()
    scan = _scan_for_chat()
    with st.container(key="krishi_chat_panel"):
        with st.container(key="krishi_chat_header"):
            h1, h2, h3, h4 = st.columns([5.2, 1, 1, 1], vertical_alignment="center")
            subtitle = T["chat_mode_ai"] if status["configured"] else T["chat_mode_kb"]
            h1.markdown(
                f'<div class="kchat-title">🌿 {T["chat_title"]}</div><div class="kchat-sub">{subtitle}</div>',
                unsafe_allow_html=True,
            )
            if h2.button("🗑", key="chat_clear", help=T["chat_clear"]):
                ss.chat_history = []
                ss.chat_pending = None
                st.rerun()
            if h3.button("▢" if ss.chat_minimized else "–", key="chat_min", help=T["chat_restore"] if ss.chat_minimized else T["chat_minimize"]):
                ss.chat_minimized = not ss.chat_minimized
                st.rerun()
            if h4.button("✕", key="chat_close_btn", help=T["chat_close"]):
                ss.chat_open = False
                st.rerun()

        if ss.chat_minimized:
            return

        if scan:
            st.markdown(
                f'<div class="kchat-scan">🔬 {T["chat_scan_ctx"]}: {scan.get("crop", "")} — {scan.get("disease", "")} '
                f'({scan.get("confidence", 0) * 100:.0f}%)</div>',
                unsafe_allow_html=True,
            )

        with st.container(key="krishi_chat_messages"):
            if ss.chat_pending is not None:
                with st.chat_message("assistant", avatar="🌿"):
                    st.markdown(TYPING_HTML, unsafe_allow_html=True)
                    try:
                        reply = chatbot.answer(ss.chat_pending, ss.chat_history[:-1], scan, ui_language=lang)
                        ss.chat_history.append({"role": "assistant", "content": reply.text, "mode": reply.mode})
                    except Exception:  # never show a traceback to farmers
                        logger.exception("Chat answer failed")
                        ss.chat_history.append({"role": "assistant", "content": T["chat_error"], "mode": "error"})
                    ss.chat_pending = None
                st.rerun()
            for msg in ss.chat_history:
                with st.chat_message(msg["role"], avatar="🧑‍🌾" if msg["role"] == "user" else "🌿"):
                    st.markdown(msg["content"])
            with st.chat_message("assistant", avatar="🌿"):
                st.markdown(T["chat_welcome"])
                if not status["configured"]:
                    st.caption(T["chat_setup_hint"])

        with st.container(key="krishi_chat_form"):
            with st.form("krishi_chat_form_inner", clear_on_submit=True, border=False):
                c1, c2 = st.columns([5, 1.25], vertical_alignment="bottom")
                text = c1.text_input(T["chat_placeholder"], key="chat_input", label_visibility="collapsed",
                                     placeholder=T["chat_placeholder"], max_chars=1000)
                sent = c2.form_submit_button("➤", help=T["chat_send"], use_container_width=True)
            if sent and text and text.strip():
                ss.chat_history.append({"role": "user", "content": text.strip()})
                ss.chat_pending = text.strip()
                st.rerun()
