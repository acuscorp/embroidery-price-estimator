import streamlit as st


def render_general_margin_and_discount_config():
    st.header("Margen adicional y descuento")
    st.caption(
        "Valores iniciales para nuevas cotizaciones. Ambos son opcionales, "
        "inician desactivados por defecto y usan porcentajes enteros."
    )
    cols = st.columns(4)
    with cols[0]:
        st.checkbox(
            "Activar margen adicional por defecto",
            key="apply_extra_margin_default",
        )
    with cols[1]:
        st.number_input(
            "Margen adicional predeterminado (%)",
            min_value=0,
            max_value=500,
            step=1,
            key="extra_margin_pct_default",
        )
    with cols[2]:
        st.checkbox(
            "Activar descuento por defecto",
            key="apply_discount_default",
        )
    with cols[3]:
        st.number_input(
            "Descuento predeterminado (%)",
            min_value=0,
            max_value=99,
            step=1,
            key="discount_pct_default",
        )


def render_quote_adjustments_config(
    default_apply_margin=False,
    default_margin_pct=10,
    default_apply_discount=False,
    default_discount_pct=10,
    max_discount_pct=99,
):
    max_discount_pct = min(99, max(0, int(max_discount_pct)))
    st.header("Margen adicional y descuento")
    st.caption(
        "Opcional. El margen y el descuento se aplican parejo a todos los diseños "
        "del pedido. El descuento se limita al máximo disponible entre los "
        "diseños, calculado con la meta mínima."
    )
    st.session_state.setdefault(
        "quote_apply_extra_margin", bool(default_apply_margin)
    )
    st.session_state.setdefault(
        "quote_extra_margin_pct", int(default_margin_pct)
    )
    st.session_state.setdefault(
        "quote_apply_discount", bool(default_apply_discount)
    )
    st.session_state.setdefault(
        "quote_discount_pct", int(default_discount_pct)
    )
    saved_discount_pct = int(st.session_state["quote_discount_pct"])
    discount_was_limited = saved_discount_pct > max_discount_pct
    if discount_was_limited:
        st.session_state["quote_discount_pct"] = max_discount_pct

    cols = st.columns(4)
    with cols[0]:
        apply_margin = st.checkbox(
            "Activar margen adicional",
            key="quote_apply_extra_margin",
        )
    with cols[1]:
        margin_pct = st.number_input(
            "Margen adicional (%)",
            min_value=0,
            max_value=500,
            step=1,
            disabled=not apply_margin,
            key="quote_extra_margin_pct",
        )
    with cols[2]:
        apply_discount = st.checkbox(
            "Activar descuento",
            key="quote_apply_discount",
        )
    with cols[3]:
        discount_pct = st.number_input(
            "Descuento (%)",
            min_value=0,
            max_value=max_discount_pct,
            step=1,
            disabled=not apply_discount,
            key="quote_discount_pct",
        )

    st.caption(
        "Límite de descuento para esta cotización: "
        f"{max_discount_pct}% (sin bajar de la meta mínima)."
    )
    if apply_discount and discount_was_limited:
        st.warning(
            "El descuento anterior superaba el límite para este pedido y "
            f"se ajustó a {max_discount_pct}%."
        )

    return {
        "apply_extra_margin": bool(apply_margin),
        "extra_margin_pct": int(margin_pct),
        "apply_discount": bool(apply_discount),
        "discount_pct": int(discount_pct),
    }
