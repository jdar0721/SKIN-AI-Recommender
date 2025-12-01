import streamlit as st
import pandas as pd
import sys
import os
from datetime import datetime

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from langchain_agent.agent import RecommenderAgent
from domain.entities import SkinType, Concern

# Configuración de la interfaz gráfica en Streamlit

st.set_page_config(
    page_title="SKIN | Asistente de Ventas IA",
    layout="wide",
    initial_sidebar_state="expanded"
)


if 'agent' not in st.session_state:
    st.session_state.agent = RecommenderAgent()
if "client_id" not in st.session_state:
    st.session_state.client_id = None
if "client_name" not in st.session_state:
    st.session_state.client_name = "Invitado/a"
if "total_facturado" not in st.session_state:
    st.session_state.total_facturado = 0.0
if 'recommendation_data' not in st.session_state:
    st.session_state.recommendation_data = None
if 'recommended_products_data' not in st.session_state:
    st.session_state.recommended_products_data = None
if 'sale_confirmation' not in st.session_state:
    st.session_state.sale_confirmation = None

# --- HEADER PRINCIPAL ---
st.title("🔴🟡 SKIN | Asistente de Ventas IA")
st.markdown("---")

if st.session_state.sale_confirmation:
    conf = st.session_state.sale_confirmation
    if conf['type'] == 'success':
        st.success(conf['message'], icon="🎉")
    elif conf['type'] == 'warning':
        st.warning(conf['message'], icon="⚠️")
    st.session_state.sale_confirmation = None


with st.sidebar:
    st.header("👤 Estado de Sesión")
    st.info(f"**Cliente:** {st.session_state.client_name} (ID: {st.session_state.client_id})", icon="🙋")

    # Formateo seguro del precio total
    precio_fmt = "$0 COP"
    if hasattr(st.session_state.agent.inventory, 'format_cop'):
        precio_fmt = st.session_state.agent.inventory.format_cop(st.session_state.total_facturado)
    else:
        precio_fmt = f"${st.session_state.total_facturado:,.0f} COP"

    st.info(f"**Última Factura:** {precio_fmt}", icon="💸")
    st.divider()

    st.header("🛒 Inventario Actual")
    inventory_data = []
    for p in st.session_state.agent.inventory.products:
        p_str = f"${p.price:,.0f}"
        if hasattr(st.session_state.agent.inventory, 'format_cop'):
            p_str = st.session_state.agent.inventory.format_cop(p.price)

        inventory_data.append({
            "ID": p.id,
            "Nombre": p.name,
            "Stock": p.stock,
            "Precio": p_str
        })

    st.dataframe(inventory_data, hide_index=True, use_container_width=True)

    # --- SECCIÓN CRUD ---
    st.divider()
    with st.expander("🛠️ Administración (CRUD)", expanded=False):
        crud_tabs = st.tabs(["➕ Crear", "🔄 Editar", "🗑️ Borrar"])

        # Pestaña Crear
        with crud_tabs[0]:
            with st.form("crear"):
                n = st.text_input("Nombre");
                m = st.text_input("Marca");
                c = st.selectbox("Cat", ["Cleanser", "Serum", "Toner", "Moisturizer", "Sunscreen"])
                s = st.number_input("Stock", 0);
                p = st.number_input("Precio", 0.0)
                if st.form_submit_button("Guardar"):
                    if st.session_state.agent.inventory.crud_create_product(n, m, c, s, p): st.success("OK"); st.rerun()

        # Pestaña Editar
        with crud_tabs[1]:
            prods = st.session_state.agent.inventory.crud_get_all_products()
            pmap = {f"{x['nombre']}": x for x in prods}
            sel = st.selectbox("Producto", pmap.keys())
            if sel:
                obj = pmap[sel]
                with st.form("editar"):
                    ns = st.number_input("Stock", value=obj['stock'])
                    np = st.number_input("Precio", value=float(obj['precio']))
                    if st.form_submit_button("Actualizar"):
                        if st.session_state.agent.inventory.crud_update_product(obj['id'], ns, np): st.success(
                            "OK"); st.rerun()

        # Pestaña Borrar
        with crud_tabs[2]:
            sel_d = st.selectbox("Borrar", pmap.keys(), key="del")
            if st.button("Eliminar Definitivamente"):
                if st.session_state.agent.inventory.crud_delete_product(pmap[sel_d]['id']):
                    st.success("Eliminado"); st.rerun()
                else:
                    st.error("No se puede eliminar (tiene ventas).")

# MENU
main_tabs = st.tabs(["🔑 Acceso", "🧪 IA", "🛒 Caja"])

# 1. ACCESO
with main_tabs[0]:
    st.header("Identificación")
    l_tabs = st.tabs(["Login", "Registro"])

    # Login
    with l_tabs[0]:
        with st.form("login"):
            em = st.text_input("Email")
            if st.form_submit_button("Entrar"):
                res = st.session_state.agent.inventory.login_client(em)
                if res:
                    st.session_state.client_id = res['id']
                    st.session_state.client_name = res['nombre']
                    tot = st.session_state.agent.inventory.get_last_sale_total(res['id'])
                    st.session_state.total_facturado = tot
                    st.rerun()
                else:
                    st.error("No encontrado")

    # Registro
    with l_tabs[1]:
        with st.form("reg"):
            nm = st.text_input("Nombre");
            em2 = st.text_input("Email");
            sk = st.selectbox("Piel", list(SkinType.__args__))
            if st.form_submit_button("Registrar"):
                res = st.session_state.agent.inventory.register_client(nm, em2, sk)
                if "id" in res:
                    st.session_state.client_id = res['id']
                    st.session_state.client_name = res['nombre']
                    st.session_state.total_facturado = 0.0
                    st.rerun()
                else:
                    st.error(res['error'])

# 2. IA (GENERADOR DE RUTINAS)
with main_tabs[1]:
    st.header("Generador de Rutinas")
    if not st.session_state.client_id:
        st.warning("Inicia sesión primero.")
    else:
        with st.form("ia_form"):
            c1, c2 = st.columns(2)
            s_type = c1.selectbox("Tipo Piel", list(SkinType.__args__))
            conc = c2.selectbox("Preocupación", list(Concern.__args__))
            gen = st.form_submit_button("Generar Rutina 🧠", type="primary")

        if gen:
            st.session_state.recommendation_data = None
            st.session_state.recommended_products_data = None
            keys = [k for k in st.session_state.keys() if k.startswith('checkbox_')]
            for k in keys: del st.session_state[k]

            with st.spinner("Pensando..."):
                res = st.session_state.agent.recommend_routine(s_type, conc)
                if "error" in res:
                    st.error(res['error'])
                else:
                    st.session_state.recommendation_data = res
                    morning_list = [{
                        "id": p.id, "name": p.name, "brand": p.brand, "category": p.category,
                        "stock": p.stock, "price": p.price
                    } for p in res.morning_routine]

                    night_list = [{
                        "id": p.id, "name": p.name, "brand": p.brand, "category": p.category,
                        "stock": p.stock, "price": p.price
                    } for p in res.night_routine]
                    # -------------------------------------------------------------

                    st.session_state.recommended_products_data = morning_list + night_list
                    st.success("Rutina lista. Ve a la pestaña 'Caja'.")
                    st.rerun()

# 3.(FACTURACIÓN)
with main_tabs[2]:
    st.header("Facturación")

    #CSV
    csv_bytes = st.session_state.agent.inventory.get_all_sales_csv()
    if csv_bytes:
        fname = f"ventas_skincare_{datetime.now().strftime('%d-%m-%Y_%H-%M')}.csv"
        st.download_button("⬇️ Descargar Reporte CSV", csv_bytes, fname, "text/csv")
    else:
        st.info("Sin ventas para exportar.")
    st.divider()

    if not st.session_state.client_id:
        st.warning("Inicia sesión.")
    elif not st.session_state.recommendation_data:
        st.info("Genera una rutina primero en la pestaña 'IA'.")
    else:
        rec = st.session_state.recommendation_data
        st.info(f"**IA Dice:** {rec.justification}")


        if not st.session_state.recommended_products_data:
            st.warning("No hay productos cargados. Por favor regenere la rutina.")
        else:
            df = pd.DataFrame(st.session_state.recommended_products_data)
            selected_rows = []

            with st.expander("Seleccionar Productos", expanded=True):
                for i, row in df.iterrows():
                    # Formateo seguro
                    p_str = f"${row['price']:,.0f}"
                    if hasattr(st.session_state.agent.inventory, 'format_cop'):
                        p_str = st.session_state.agent.inventory.format_cop(row['price'])

                    # Checkbox seguro
                    if st.checkbox(f"**{row['name']}** - {p_str}", key=f"checkbox_{row['id']}_{i}"):
                        selected_rows.append(row)

            if st.button("💸 Facturar Selección", type="primary"):
                if selected_rows:
                    # Como ya creamos diccionarios manualmente en el paso anterior,
                    # row ya es compatible o se puede convertir a dict fácilmente si es Series
                    prods = [r.to_dict() if hasattr(r, 'to_dict') else r for r in selected_rows]

                    ok, cid, tot = st.session_state.agent.inventory.process_sale(prods, st.session_state.client_id)
                    st.session_state.total_facturado = tot

                    p_tot_str = f"${tot:,.0f}"
                    if hasattr(st.session_state.agent.inventory, 'format_cop'):
                        p_tot_str = st.session_state.agent.inventory.format_cop(tot)

                    if ok:
                        st.session_state.sale_confirmation = {"type": "success",
                                                              "message": f"Venta Exitosa. Total: {p_tot_str}"}
                    else:
                        st.session_state.sale_confirmation = {"type": "warning",
                                                              "message": "Revisar Stock (posible agotado)."}
                    st.rerun()
                else:
                    st.warning("Selecciona al menos un producto.")