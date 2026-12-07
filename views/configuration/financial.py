import streamlit as st

from repositories.configuration_repository import (
    DATA_STATUS_OPTIONS,
    QUOTE_MODES,
    TIME_RATE_MODES,
)
from services.quote_calculations import (
    build_time_rate_tiers_preview,
    calculate_financials,
    collect_data_certainty_notices,
    validate_time_rate_tiers,
)
from views.configuration.state import ensure_configuration_state


SCENARIO_LABELS = {
    "deseado": "Deseado",
    "minimo": "Mínimo",
    "personalizado": "Personalizado",
}


def ensure_financial_state():
    ensure_configuration_state()


def resolve_scenario_goal(scenario, goal_min, goal_desired, custom_goal):
    if scenario == "minimo":
        return float(goal_min)
    if scenario == "deseado":
        return float(goal_desired)
    return float(custom_goal if custom_goal is not None else goal_desired)


def calculate_financial_config(context=None):
    if context is None:
        ensure_financial_state()
        monthly_costs = st.session_state.monthly_costs
        goal_min = st.session_state.monthly_goal_min
        goal_desired = st.session_state.monthly_goal_desired
        scenario = st.session_state.active_goal_scenario
        custom_goal = st.session_state.monthly_goal
        idle_pct = st.session_state.idle_pct
        idle_pct_status = st.session_state.idle_pct_status
        work_hours = st.session_state.work_hours
        work_days = st.session_state.work_days
        operator_monthly_pay = st.session_state.operator_monthly_pay
        separate_operator = st.session_state.separate_operator_resource
    else:
        monthly_costs = context["monthly_costs"]
        goal_min = context["monthly_goal_min"]
        goal_desired = context["monthly_goal_desired"]
        scenario = context["active_goal_scenario"]
        custom_goal = context["monthly_goal"]
        idle_pct = context["idle_pct"]
        idle_pct_status = context.get("idle_pct_status", "Confirmado")
        work_hours = context["work_hours"]
        work_days = context["work_days"]
        operator_monthly_pay = context["operator_monthly_pay"]
        separate_operator = context.get("separate_operator_resource", False)

    active_goal = resolve_scenario_goal(
        scenario, goal_min, goal_desired, custom_goal
    )
    financial = calculate_financials(
        monthly_costs,
        active_goal,
        idle_pct,
        work_hours,
        work_days,
        operator_monthly_pay,
        monthly_goal_min=goal_min,
        monthly_goal_desired=goal_desired,
        separate_operator_resource=separate_operator,
    )
    financial.update({
        "monthly_costs": monthly_costs,
        "monthly_goal_input": active_goal,
        "active_goal_scenario": scenario,
        "idle_pct": idle_pct,
        "idle_pct_status": idle_pct_status,
        "work_hours": work_hours,
        "work_days": work_days,
        "operator_monthly_pay": operator_monthly_pay,
    })
    return financial


def render_financial_config():
    st.header("Gastos mensuales, metas y capacidad del taller")
    st.write(
        "Configura tus gastos mensuales, las metas mínima y deseada, y el tiempo "
        "productivo del taller. Marca como 'Pendiente' cualquier rubro que aún no "
        "tenga importe confirmado (ej. aceite, agujas y mantenimiento) para que "
        "la aplicación muestre la advertencia correspondiente."
    )
    ensure_financial_state()
    monthly_costs = st.data_editor(
        st.session_state.monthly_costs,
        num_rows="dynamic",
        width="stretch",
        column_config={
            "Concepto": st.column_config.TextColumn("Concepto", required=True),
            "Activo": st.column_config.CheckboxColumn("Activo", default=True),
            "Costo mensual ($)": st.column_config.NumberColumn(
                "Costo mensual ($)", min_value=0.0, step=10.0, format="$%.2f"
            ),
            "Estado": st.column_config.SelectboxColumn(
                "Estado del dato",
                options=DATA_STATUS_OPTIONS,
                default="Confirmado",
                required=True,
            ),
            "Nota / Vigencia": st.column_config.TextColumn(
                "Nota / Vigencia (ej. plazo financiamiento)"
            ),
        },
        key="monthly_cost_editor",
    )
    st.session_state.monthly_costs = monthly_costs

    goal_cols = st.columns(4)
    with goal_cols[0]:
        st.number_input(
            "Meta mensual Mínima ($)",
            min_value=0.0,
            step=500.0,
            format="%.2f",
            key="monthly_goal_min",
            help="Ingreso mensual mínimo esperado después de gastos del taller y antes de impuestos personales.",
        )
    with goal_cols[1]:
        st.number_input(
            "Meta mensual Deseada ($)",
            min_value=0.0,
            step=500.0,
            format="%.2f",
            key="monthly_goal_desired",
            help="Ingreso mensual deseado después de gastos del taller y antes de impuestos personales.",
        )
    with goal_cols[2]:
        scenario = st.selectbox(
            "Escenario de referencia financiera",
            options=list(SCENARIO_LABELS),
            format_func=lambda key: SCENARIO_LABELS[key],
            key="active_goal_scenario",
            help=(
                "Las cotizaciones nuevas usan la meta deseada como precio base; "
                "la meta mínima limita el descuento."
            ),
        )
    with goal_cols[3]:
        if scenario == "personalizado":
            st.number_input(
                "Meta personalizada ($)",
                min_value=0.0,
                step=500.0,
                format="%.2f",
                key="monthly_goal",
            )
        else:
            resolved_goal = resolve_scenario_goal(
                scenario,
                st.session_state.monthly_goal_min,
                st.session_state.monthly_goal_desired,
                st.session_state.monthly_goal,
            )
            st.session_state.monthly_goal = resolved_goal
            st.metric("Meta activa seleccionada", f"${resolved_goal:,.2f}")

    cap_cols = st.columns(4)
    with cap_cols[0]:
        st.number_input(
            "Horas disponibles por día",
            min_value=0.1,
            max_value=24.0,
            step=0.5,
            format="%.2f",
            key="work_hours",
        )
    with cap_cols[1]:
        st.number_input(
            "Días trabajados al mes",
            min_value=1,
            max_value=31,
            step=1,
            key="work_days",
        )
    with cap_cols[2]:
        st.number_input(
            "Tiempo improductivo (%)",
            min_value=0.0,
            max_value=95.0,
            step=0.5,
            format="%.2f",
            key="idle_pct",
        )
    with cap_cols[3]:
        st.selectbox(
            "Certeza de tiempo improductivo",
            options=["Confirmado", "Estimado"],
            key="idle_pct_status",
        )

    with st.expander("Opciones avanzadas de personal e impuestos personales"):
        adv_cols = st.columns(3)
        with adv_cols[0]:
            st.number_input(
                "Sueldo adicional de operador externo ($/mes)",
                min_value=0.0,
                step=500.0,
                format="%.2f",
                key="operator_monthly_pay",
                help="Déjalo en $0.00 si tú operas la máquina y tu ingreso objetivo ya está en la meta mensual.",
            )
        with adv_cols[1]:
            st.checkbox(
                "Operador externo independiente de la máquina (divide entre 2 recursos)",
                key="separate_operator_resource",
                help="Desactivado para taller unipersonal: cualquier minuto de máquina o trabajo manual fuera de ciclo consume tu capacidad mensual.",
            )
        with adv_cols[2]:
            st.checkbox(
                "Mostrar recordatorio de metas antes de impuestos personales",
                key="personal_tax_note_enabled",
            )

    financial = calculate_financial_config()
    notices = collect_data_certainty_notices(
        monthly_costs=monthly_costs,
        idle_pct_status=st.session_state.idle_pct_status,
        personal_tax_note_enabled=st.session_state.personal_tax_note_enabled,
    )
    for warn in notices["warnings"]:
        st.warning(warn)
    for note in notices["notes"]:
        st.info(note)

    with st.container(border=True):
        st.subheader("Resumen mensual y tarifas por minuto productivo")
        row1 = st.columns(4)
        row1[0].metric(
            "Gastos mensuales activos", f"${financial['monthly_pool']:,.2f}"
        )
        row1[1].metric(
            "Minutos productivos / mes",
            f"{financial['productive_minutes']:,.0f} min",
        )
        row1[2].metric(
            "Recuperación Mínima / mes",
            f"${financial['min_recovery']:,.2f}",
        )
        row1[3].metric(
            "Recuperación Deseada / mes",
            f"${financial['desired_recovery']:,.2f}",
        )

        row2 = st.columns(3)
        row2[0].metric(
            "Tarifa Punto de Equilibrio (tu costo)",
            f"${financial['breakeven_rate']:,.4f} / min",
            help="Solo gastos del taller (meta $0).",
        )
        row2[1].metric(
            "Tarifa Escenario Mínimo",
            f"${financial['min_rate']:,.4f} / min",
            help="Gastos del taller + meta mínima entre minutos productivos.",
        )
        row2[2].metric(
            "Tarifa Escenario Deseado",
            f"${financial['desired_rate']:,.4f} / min",
            help="Gastos del taller + meta deseada entre minutos productivos.",
        )

    st.subheader("Modalidad inicial y tramos para Cotización Rápida (por tiempo)")
    st.caption(
        "Define qué modalidad se abre por defecto y cuánto deseas ganar libre al mes "
        "según la cantidad de piezas iguales de un mismo diseño. Puedes usar la "
        "tarifa calculada automáticamente o fijar/redondear una tarifa manual ($/min)."
    )
    st.selectbox(
        "Modalidad predeterminada al iniciar una cotización nueva",
        options=QUOTE_MODES,
        format_func=lambda m: (
            "Cotización Rápida (por tiempo)"
            if m == "rapida"
            else "Cotización Detallada"
        ),
        key="default_quote_mode",
    )
    edited_time_tiers = st.data_editor(
        st.session_state.time_rate_tiers,
        num_rows="dynamic",
        width="stretch",
        column_config={
            "Desde piezas": st.column_config.NumberColumn(
                "Desde piezas", min_value=1, step=1, format="%d", required=True
            ),
            "Hasta piezas": st.column_config.NumberColumn(
                "Hasta piezas (usa 1000000000 para 50+)",
                min_value=1,
                step=1,
                format="%d",
                required=True,
            ),
            "Meta mensual ($)": st.column_config.NumberColumn(
                "Meta libre mensual ($)",
                min_value=0.0,
                step=500.0,
                format="$%.2f",
                required=True,
            ),
            "Modo tarifa": st.column_config.SelectboxColumn(
                "Modo de tarifa",
                options=TIME_RATE_MODES,
                default="calculada",
                required=True,
            ),
            "Tarifa manual ($/min)": st.column_config.NumberColumn(
                "Tarifa manual ($/min, si modo=manual)",
                min_value=0.0,
                step=0.1,
                format="$%.4f",
            ),
        },
        key="time_rate_tiers_editor",
    )
    st.session_state.time_rate_tiers = edited_time_tiers
    for tier_issue in validate_time_rate_tiers(edited_time_tiers):
        st.warning(tier_issue)

    tier_preview = build_time_rate_tiers_preview(edited_time_tiers, financial)
    if not tier_preview.empty:
        st.caption("Vista previa en vivo de tarifas por minuto por tramo:")
        st.dataframe(
            tier_preview,
            width="stretch",
            hide_index=True,
            column_config={
                "Meta libre mensual ($)": st.column_config.NumberColumn(
                    format="$%.2f"
                ),
                "Recuperación mensual ($)": st.column_config.NumberColumn(
                    format="$%.2f"
                ),
                "Tarifa calculada ($/min)": st.column_config.NumberColumn(
                    format="$%.4f"
                ),
                "Tarifa efectiva ($/min)": st.column_config.NumberColumn(
                    format="$%.4f"
                ),
            },
        )
    return financial
