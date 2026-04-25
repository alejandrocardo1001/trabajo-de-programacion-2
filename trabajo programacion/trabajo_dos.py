# ============================================================
#  Consultorio Odontológico — Dr. Jose Ubaldo Carvajal
#  Interfaz web con Streamlit — Pilas y Colas
#  Ejecutar: streamlit run consultorio_streamlit.py
# ============================================================

import streamlit as st
from datetime import datetime

# ── Configuración de página ───────────────────────────────────
st.set_page_config(
    page_title="Consultorio Dr. Carvajal",
    page_icon="🦷",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Estilos CSS personalizados ────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display&family=DM+Sans:wght@300;400;500&display=swap');

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }
    h1, h2, h3 {
        font-family: 'DM Serif Display', serif !important;
    }
    .main { background-color: #f8f7f4; }

    .header-box {
        background: linear-gradient(135deg, #1a3a4a 0%, #0f5c6e 100%);
        color: white;
        padding: 2rem 2.5rem;
        border-radius: 16px;
        margin-bottom: 2rem;
    }
    .header-box h1 { color: white !important; font-size: 2rem; margin: 0; }
    .header-box p  { color: #a8d8e8; margin: 0.3rem 0 0; font-size: 0.95rem; }

    .metric-card {
        background: white;
        border-radius: 12px;
        padding: 1.2rem 1.4rem;
        border: 1px solid #e8e4de;
        text-align: center;
    }
    .metric-card .val  { font-size: 2rem; font-weight: 600; }
    .metric-card .lbl  { font-size: 0.78rem; color: #888; margin-top: 2px; }
    .metric-card.danger .val { color: #c0392b; }
    .metric-card.info   .val { color: #1a6b8a; }
    .metric-card.success .val{ color: #27ae60; }
    .metric-card.warn   .val { color: #d68910; }

    .client-card {
        background: white;
        border-radius: 10px;
        padding: 0.9rem 1.1rem;
        border-left: 4px solid #1a6b8a;
        margin-bottom: 0.5rem;
        border-top: 1px solid #f0ebe4;
        border-right: 1px solid #f0ebe4;
        border-bottom: 1px solid #f0ebe4;
    }
    .client-card.urgente { border-left-color: #c0392b; }
    .client-card.cola    { border-left-color: #27ae60; }

    .badge {
        display: inline-block;
        padding: 2px 10px;
        border-radius: 20px;
        font-size: 0.72rem;
        font-weight: 500;
        margin-right: 4px;
    }
    .badge-urgente  { background:#fdecea; color:#c0392b; }
    .badge-normal   { background:#eafaf1; color:#27ae60; }
    .badge-extr     { background:#fef9e7; color:#d68910; }
    .badge-limp     { background:#eaf4fb; color:#1a6b8a; }
    .badge-calz     { background:#f4ecf7; color:#7d3c98; }
    .badge-diag     { background:#e8f8f5; color:#148f77; }

    .stack-block {
        background: #fdecea;
        border: 1px solid #f1948a;
        border-radius: 8px;
        padding: 0.6rem 1rem;
        margin-bottom: 4px;
        display: flex;
        justify-content: space-between;
        font-size: 0.88rem;
    }
    .queue-row {
        background: #eafaf1;
        border: 1px solid #82e0aa;
        border-radius: 8px;
        padding: 0.6rem 1rem;
        margin-bottom: 4px;
        font-size: 0.88rem;
    }

    div[data-testid="stButton"] > button {
        border-radius: 8px;
        font-family: 'DM Sans', sans-serif;
        font-size: 0.88rem;
    }
    .stTabs [data-baseweb="tab"] {
        font-family: 'DM Sans', sans-serif;
        font-size: 0.9rem;
    }
</style>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════
#  CONSTANTES
# ══════════════════════════════════════════════════════════════
VALOR_CITA_BASE = 20_000

PRECIOS_ATENCION = {
    "1": ("Limpieza",    80_000),
    "2": ("Calzas",      50_000),
    "3": ("Extracción",  60_000),
    "4": ("Diagnóstico", 30_000),
}

DESCUENTO_CLIENTE = {
    "1": ("Particular", 0.00),
    "2": ("EPS",        0.20),
    "3": ("Prepagada",  0.15),
}

RECARGO_URGENTE = 0.10


# ══════════════════════════════════════════════════════════════
#  ESTRUCTURAS: PILA Y COLA
# ══════════════════════════════════════════════════════════════
class Pila:
    def __init__(self):
        self._datos = []

    def apilar(self, elemento):
        self._datos.append(elemento)

    def desapilar(self):
        if self.esta_vacia():
            return None
        return self._datos.pop()

    def ver_cima(self):
        if self.esta_vacia():
            return None
        return self._datos[-1]

    def esta_vacia(self):
        return len(self._datos) == 0

    def tamanio(self):
        return len(self._datos)

    def elementos(self):
        """Retorna lista de cima a base."""
        return list(reversed(self._datos))


class Cola:
    def __init__(self):
        self._datos = []

    def encolar(self, elemento):
        self._datos.append(elemento)

    def desencolar(self):
        if self.esta_vacia():
            return None
        return self._datos.pop(0)

    def ver_frente(self):
        if self.esta_vacia():
            return None
        return self._datos[0]

    def esta_vacia(self):
        return len(self._datos) == 0

    def tamanio(self):
        return len(self._datos)

    def elementos(self):
        return list(self._datos)


# ══════════════════════════════════════════════════════════════
#  FUNCIONES DE NEGOCIO
# ══════════════════════════════════════════════════════════════
def calcular_valor(tc, ta, cantidad, urgente):
    _, precio = PRECIOS_ATENCION[ta]
    _, desc   = DESCUENTO_CLIENTE[tc]
    subtotal  = VALOR_CITA_BASE + precio * cantidad
    descuento = subtotal * desc
    recargo   = subtotal * RECARGO_URGENTE if urgente else 0
    return round(subtotal - descuento + recargo)


def parsear_fecha(fecha_str):
    try:
        return datetime.strptime(fecha_str.strip(), "%d/%m/%Y")
    except ValueError:
        return None


def ordenar_burbuja(lista):
    copia = lista[:]
    n = len(copia)
    for i in range(n - 1):
        for j in range(n - 1 - i):
            if copia[j]["valor_total"] < copia[j + 1]["valor_total"]:
                copia[j], copia[j + 1] = copia[j + 1], copia[j]
    return copia


def construir_pila(clientes):
    urgentes = [c for c in clientes if c["ta"] == "3" and c["urgente"]]
    urgentes.sort(key=lambda c: c["fecha_dt"], reverse=True)
    pila = Pila()
    for c in urgentes:
        pila.apilar(c)
    return pila


def construir_cola(clientes):
    cola = Cola()
    for c in clientes:
        cola.encolar(c)
    return cola


def badge_atencion(ta):
    mapa = {
        "1": ("Limpieza",   "limp"),
        "2": ("Calzas",     "calz"),
        "3": ("Extracción", "extr"),
        "4": ("Diagnóstico","diag"),
    }
    nombre, cls = mapa[ta]
    return f'<span class="badge badge-{cls}">{nombre}</span>'


def badge_prioridad(urgente):
    if urgente:
        return '<span class="badge badge-urgente">Urgente</span>'
    return '<span class="badge badge-normal">Normal</span>'


def initials(nombre):
    partes = nombre.strip().split()
    return "".join(p[0].upper() for p in partes[:2])


# ══════════════════════════════════════════════════════════════
#  SESSION STATE
# ══════════════════════════════════════════════════════════════
if "clientes" not in st.session_state:
    st.session_state.clientes = []
if "pila" not in st.session_state:
    st.session_state.pila = Pila()
if "cola" not in st.session_state:
    st.session_state.cola = Cola()
if "atendidos_cola" not in st.session_state:
    st.session_state.atendidos_cola = []
if "atendidos_pila" not in st.session_state:
    st.session_state.atendidos_pila = []
if "msg" not in st.session_state:
    st.session_state.msg = None


# ══════════════════════════════════════════════════════════════
#  ENCABEZADO
# ══════════════════════════════════════════════════════════════
st.markdown("""
<div class="header-box">
  <h1>🦷 Consultorio Odontológico</h1>
  <p>Dr. Jose Ubaldo Carvajal — Sistema de gestión con Pilas y Colas</p>
</div>
""", unsafe_allow_html=True)

if st.session_state.msg:
    tipo, texto = st.session_state.msg
    if tipo == "success":
        st.success(texto)
    elif tipo == "error":
        st.error(texto)
    elif tipo == "info":
        st.info(texto)
    elif tipo == "warning":
        st.warning(texto)
    st.session_state.msg = None


# ══════════════════════════════════════════════════════════════
#  TABS PRINCIPALES
# ══════════════════════════════════════════════════════════════
tab1, tab2, tab3, tab4 = st.tabs([
    "📋 Registro de clientes",
    "🔴 Pila — Urgencias",
    "🟢 Cola — Agenda diaria",
    "📊 Informe general",
])


# ─────────────────────────────────────────────────────────────
#  TAB 1 — REGISTRO
# ─────────────────────────────────────────────────────────────
with tab1:
    st.subheader("Registrar nuevo cliente")

    col1, col2 = st.columns(2)
    with col1:
        cedula   = st.text_input("Cédula", placeholder="Ej: 1234567890")
        nombre   = st.text_input("Nombre completo", placeholder="Ej: María López")
        telefono = st.text_input("Teléfono", placeholder="Ej: 3001234567")
        fecha    = st.text_input("Fecha de cita (DD/MM/AAAA)", placeholder="Ej: 30/04/2025")

    with col2:
        tc_label = st.selectbox("Tipo de cliente", [
            "1 — Particular (sin descuento)",
            "2 — EPS (20% descuento)",
            "3 — Prepagada (15% descuento)",
        ])
        tc = tc_label[0]

        ta_label = st.selectbox("Tipo de atención", [
            "1 — Limpieza ($80.000)",
            "2 — Calzas ($50.000 c/u)",
            "3 — Extracción ($60.000 c/u)",
            "4 — Diagnóstico ($30.000)",
        ])
        ta = ta_label[0]

        cantidad_disabled = ta in ("1", "4")
        cantidad = st.number_input(
            "Cantidad", min_value=1, value=1,
            disabled=cantidad_disabled,
            help="Fijo en 1 para Limpieza y Diagnóstico"
        )
        if cantidad_disabled:
            cantidad = 1

        prioridad = st.radio("Prioridad", ["Normal", "Urgente"], horizontal=True)
        urgente   = prioridad == "Urgente"

    # Preview valor
    valor_prev = calcular_valor(tc, ta, int(cantidad), urgente)
    st.markdown(f"**Valor estimado: $ {valor_prev:,}**")

    if st.button("✅ Registrar cliente", type="primary"):
        errores = []
        if not cedula:   errores.append("Cédula requerida.")
        if not nombre:   errores.append("Nombre requerido.")
        if not telefono: errores.append("Teléfono requerido.")
        if not fecha:    errores.append("Fecha requerida.")
        elif not parsear_fecha(fecha):
            errores.append("Formato de fecha inválido. Use DD/MM/AAAA.")

        if errores:
            for e in errores:
                st.error(e)
        else:
            cliente = {
                "cedula":       cedula,
                "nombre":       nombre,
                "telefono":     telefono,
                "tc":           tc,
                "ta":           ta,
                "cantidad":     int(cantidad),
                "prioridad":    prioridad,
                "urgente":      urgente,
                "fecha":        fecha,
                "fecha_dt":     parsear_fecha(fecha),
                "tipo_cliente": DESCUENTO_CLIENTE[tc][0],
                "tipo_atencion":PRECIOS_ATENCION[ta][0],
                "valor_total":  valor_prev,
            }
            st.session_state.clientes.append(cliente)
            st.session_state.msg = ("success", f"✔ Cliente '{nombre}' registrado correctamente.")
            st.rerun()

    # Lista registrados
    st.divider()
    clientes = st.session_state.clientes
    st.subheader(f"Clientes registrados ({len(clientes)})")

    if not clientes:
        st.info("No hay clientes registrados aún.")
    else:
        for i, c in enumerate(clientes):
            tipo_card = "urgente" if c["urgente"] else ""
            st.markdown(f"""
            <div class="client-card {tipo_card}">
              <strong>#{i+1} {c['nombre']}</strong>
              &nbsp; <span style="color:#888;font-size:0.8rem;">{c['cedula']}</span>
              &nbsp; {badge_atencion(c['ta'])} {badge_prioridad(c['urgente'])}
              <br>
              <span style="font-size:0.82rem;color:#555;">
                📅 {c['fecha']} &nbsp;|&nbsp; 📞 {c['telefono']} &nbsp;|&nbsp;
                {c['tipo_cliente']} &nbsp;|&nbsp; <strong>$ {c['valor_total']:,}</strong>
              </span>
            </div>
            """, unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────
#  TAB 2 — PILA
# ─────────────────────────────────────────────────────────────
with tab2:
    st.subheader("🔴 Pila de urgencias — Extracción Urgente")
    st.caption("Solo clientes de Extracción con prioridad Urgente. Cima = fecha más cercana.")

    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button("🔁 Construir / Actualizar pila", type="primary"):
            st.session_state.pila = construir_pila(st.session_state.clientes)
            st.session_state.msg = ("success", f"Pila construida con {st.session_state.pila.tamanio()} clientes.")
            st.rerun()
    with col2:
        if st.button("⬆️ Atender (desapilar cima)"):
            if st.session_state.pila.esta_vacia():
                st.session_state.msg = ("warning", "La pila está vacía.")
            else:
                atendido = st.session_state.pila.desapilar()
                st.session_state.atendidos_pila.append(atendido)
                st.session_state.msg = ("success", f"✔ Atendido: {atendido['nombre']} — {atendido['fecha']}")
            st.rerun()

    pila = st.session_state.pila
    m1, m2, m3 = st.columns(3)
    with m1:
        st.markdown(f'<div class="metric-card danger"><div class="val">{pila.tamanio()}</div><div class="lbl">En pila</div></div>', unsafe_allow_html=True)
    with m2:
        cima_nombre = pila.ver_cima()["nombre"] if not pila.esta_vacia() else "—"
        st.markdown(f'<div class="metric-card"><div class="val" style="font-size:1.1rem;padding-top:6px;">{cima_nombre}</div><div class="lbl">Cima (siguiente)</div></div>', unsafe_allow_html=True)
    with m3:
        st.markdown(f'<div class="metric-card"><div class="val">{len(st.session_state.atendidos_pila)}</div><div class="lbl">Atendidos</div></div>', unsafe_allow_html=True)

    st.divider()

    if pila.esta_vacia():
        st.info("La pila está vacía. Registre clientes con Extracción + Urgente y presione 'Construir pila'.")
    else:
        st.markdown("#### Visualización de la pila (cima ↑ → base ↓)")
        elementos = pila.elementos()
        for i, c in enumerate(elementos):
            es_cima = i == 0
            etiqueta = "◄ CIMA — siguiente a atender" if es_cima else f"  posición {i+1}"
            st.markdown(f"""
            <div class="stack-block">
              <span><strong>{c['nombre']}</strong> &nbsp; {c['cedula']} &nbsp; 📅 {c['fecha']} &nbsp; 📞 {c['telefono']}</span>
              <span style="color:#c0392b;font-size:0.8rem;">{etiqueta} &nbsp; $ {c['valor_total']:,}</span>
            </div>
            """, unsafe_allow_html=True)

        st.divider()
        st.markdown("#### Informe para llamar a los pacientes")
        st.markdown(f"**Total en pila:** {pila.tamanio()} clientes urgentes de extracción")
        tabla = []
        for i, c in enumerate(elementos):
            tabla.append({
                "Turno": i + 1,
                "Nombre": c["nombre"],
                "Cédula": c["cedula"],
                "Fecha": c["fecha"],
                "Teléfono": c["telefono"],
                "Tipo cliente": c["tipo_cliente"],
                "Valor ($)": f"{c['valor_total']:,}",
            })
        st.dataframe(tabla, use_container_width=True, hide_index=True)


# ─────────────────────────────────────────────────────────────
#  TAB 3 — COLA
# ─────────────────────────────────────────────────────────────
with tab3:
    st.subheader("🟢 Cola de atención — Agenda diaria")
    st.caption("Todos los clientes en orden de llegada (FIFO). El primero en llegar es el primero en ser atendido.")

    c1, c2, c3 = st.columns(3)
    with c1:
        if st.button("🔁 Cargar cola del día", type="primary"):
            st.session_state.cola = construir_cola(st.session_state.clientes)
            st.session_state.atendidos_cola = []
            st.session_state.msg = ("success", f"Cola cargada con {st.session_state.cola.tamanio()} clientes.")
            st.rerun()
    with c2:
        if st.button("➡️ Atender siguiente (dequeue)"):
            if st.session_state.cola.esta_vacia():
                st.session_state.msg = ("warning", "La cola está vacía.")
            else:
                atendido = st.session_state.cola.desencolar()
                st.session_state.atendidos_cola.append(atendido)
                st.session_state.msg = ("success", f"✔ Atendido: {atendido['nombre']} — {atendido['tipo_atencion']}")
            st.rerun()
    with c3:
        if st.button("➕ Encolar último registro"):
            if not st.session_state.clientes:
                st.session_state.msg = ("warning", "No hay clientes registrados.")
            else:
                ultimo = st.session_state.clientes[-1]
                st.session_state.cola.encolar(ultimo)
                st.session_state.msg = ("info", f"'{ultimo['nombre']}' agregado al final de la cola.")
            st.rerun()

    cola = st.session_state.cola
    m1, m2, m3 = st.columns(3)
    with m1:
        st.markdown(f'<div class="metric-card info"><div class="val">{cola.tamanio()}</div><div class="lbl">En espera</div></div>', unsafe_allow_html=True)
    with m2:
        st.markdown(f'<div class="metric-card success"><div class="val">{len(st.session_state.atendidos_cola)}</div><div class="lbl">Atendidos hoy</div></div>', unsafe_allow_html=True)
    with m3:
        frente = cola.ver_frente()["nombre"] if not cola.esta_vacia() else "—"
        st.markdown(f'<div class="metric-card"><div class="val" style="font-size:1.1rem;padding-top:6px;">{frente}</div><div class="lbl">Siguiente turno</div></div>', unsafe_allow_html=True)

    st.divider()

    if cola.esta_vacia():
        st.info("La cola está vacía. Cargue la cola del día o registre clientes.")
    else:
        st.markdown("#### Clientes en espera (frente → final)")
        for i, c in enumerate(cola.elementos()):
            es_frente = i == 0
            etiqueta = "◄ FRENTE" if es_frente else ""
            st.markdown(f"""
            <div class="queue-row">
              <strong>Turno {i+1}</strong> — {c['nombre']}
              &nbsp; {badge_atencion(c['ta'])} {badge_prioridad(c['urgente'])}
              &nbsp; 📅 {c['fecha']} &nbsp; 📞 {c['telefono']}
              &nbsp; <strong>$ {c['valor_total']:,}</strong>
              <span style="color:#27ae60;font-size:0.8rem;"> {etiqueta}</span>
            </div>
            """, unsafe_allow_html=True)

    if st.session_state.atendidos_cola:
        st.divider()
        st.markdown(f"#### Ya atendidos ({len(st.session_state.atendidos_cola)})")
        for i, c in enumerate(st.session_state.atendidos_cola):
            st.markdown(f"✅ **{i+1}.** {c['nombre']} — {c['tipo_atencion']} — $ {c['valor_total']:,}")


# ─────────────────────────────────────────────────────────────
#  TAB 4 — INFORME
# ─────────────────────────────────────────────────────────────
with tab4:
    st.subheader("📊 Informe general")

    clientes = st.session_state.clientes

    if not clientes:
        st.info("No hay clientes registrados aún.")
    else:
        ingresos   = sum(c["valor_total"] for c in clientes)
        urgentes   = sum(1 for c in clientes if c["ta"] == "3" and c["urgente"])
        eps_pre    = sum(1 for c in clientes if c["tc"] in ("2", "3"))

        m1, m2, m3, m4 = st.columns(4)
        with m1:
            st.markdown(f'<div class="metric-card"><div class="val">{len(clientes)}</div><div class="lbl">Total clientes</div></div>', unsafe_allow_html=True)
        with m2:
            st.markdown(f'<div class="metric-card info"><div class="val" style="font-size:1.2rem;padding-top:4px;">$ {ingresos:,}</div><div class="lbl">Ingresos totales</div></div>', unsafe_allow_html=True)
        with m3:
            st.markdown(f'<div class="metric-card danger"><div class="val">{urgentes}</div><div class="lbl">Urgencias extracción</div></div>', unsafe_allow_html=True)
        with m4:
            st.markdown(f'<div class="metric-card warn"><div class="val">{eps_pre}</div><div class="lbl">EPS / Prepagada</div></div>', unsafe_allow_html=True)

        st.divider()

        col_izq, col_der = st.columns(2)

        with col_izq:
            st.markdown("#### Resumen por tipo de atención")
            tipos = {}
            for ta, (nombre, _) in PRECIOS_ATENCION.items():
                count = sum(1 for c in clientes if c["ta"] == ta)
                tipos[nombre] = count
            data_tipos = [{"Tipo": k, "Cantidad": v} for k, v in tipos.items()]
            st.dataframe(data_tipos, use_container_width=True, hide_index=True)

            st.markdown("#### Resumen por tipo de cliente")
            por_tipo = {}
            for tc, (nombre, _) in DESCUENTO_CLIENTE.items():
                count = sum(1 for c in clientes if c["tc"] == tc)
                por_tipo[nombre] = count
            data_tc = [{"Tipo cliente": k, "Cantidad": v} for k, v in por_tipo.items()]
            st.dataframe(data_tc, use_container_width=True, hide_index=True)

        with col_der:
            st.markdown("#### Ranking — mayor a menor valor")
            ranking = ordenar_burbuja(clientes)
            data_rank = []
            for i, c in enumerate(ranking):
                data_rank.append({
                    "#": i + 1,
                    "Nombre": c["nombre"],
                    "Atención": c["tipo_atencion"],
                    "Prioridad": c["prioridad"],
                    "Fecha": c["fecha"],
                    "Valor ($)": f"{c['valor_total']:,}",
                })
            st.dataframe(data_rank, use_container_width=True, hide_index=True)

        st.divider()
        st.markdown("#### Informe completo de la pila (urgencias de extracción)")
        pila_informe = construir_pila(clientes)
        if pila_informe.esta_vacia():
            st.warning("No hay clientes de Extracción Urgente registrados.")
        else:
            data_pila = []
            for i, c in enumerate(pila_informe.elementos()):
                data_pila.append({
                    "Turno": i + 1,
                    "Nombre": c["nombre"],
                    "Cédula": c["cedula"],
                    "Teléfono": c["telefono"],
                    "Fecha": c["fecha"],
                    "Tipo cliente": c["tipo_cliente"],
                    "Valor ($)": f"{c['valor_total']:,}",
                    "Posición pila": "CIMA" if i == 0 else f"Base {i+1}",
                })
            st.dataframe(data_pila, use_container_width=True, hide_index=True)