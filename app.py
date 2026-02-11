import streamlit as st
import numpy as np
import pandas as pd

# Configuración de la página
st.set_page_config(
    page_title="Calculadora Matricial - Ing. Eléctrica",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Funciones Auxiliares ---

def crear_matriz_input(rows, cols, key_prefix, is_complex=False):
    """
    Genera un grid de inputs para capturar los datos de la matriz.
    Retorna un array de NumPy.
    """
    matriz = []
    
    # Contenedor para dar formato visual de grid
    cols_obj = st.columns(cols)
    
    for r in range(rows):
        row_data = []
        cols_obj = st.columns(cols)
        for c in range(cols):
            with cols_obj[c]:
                label = f"{key_prefix}_{r}_{c}"
                if is_complex:
                    # Entrada de texto para complejos (ej: 1+2j)
                    val = st.text_input(
                        label="v", 
                        value="0", 
                        key=label, 
                        label_visibility="collapsed",
                        help="Usa formato 'a+bj', ej: 3+4j"
                    )
                    try:
                        val = complex(val)
                    except ValueError:
                        st.error(f"Formato inválido en fila {r+1}, col {c+1}")
                        val = 0j
                else:
                    # Entrada numérica estándar para reales
                    val = st.number_input(
                        label="v", 
                        value=0.0, 
                        key=label, 
                        label_visibility="collapsed"
                    )
                row_data.append(val)
        matriz.append(row_data)
        
    return np.array(matriz)

def mostrar_matriz(matriz, nombre):
    """Muestra una matriz de forma estética usando LaTeX o DataFrame."""
    st.markdown(f"**Matriz {nombre}:**")
    # Para visualización rápida usamos DataFrame, para matemáticas LaTeX es mejor
    # Aquí usamos DataFrame para que se vea ordenado en la UI
    df = pd.DataFrame(matriz)
    st.dataframe(df.style.format("{:.2f}"))

# --- Interfaz Principal ---

st.title("Sistema de Operaciones Matriciales")
st.markdown("---")

# --- Barra Lateral ---
st.sidebar.header("Configuración")

# Selector de Tipo de Número
tipo_num = st.sidebar.radio(
    "Dominio numérico:",
    ("Números Reales (ℝ)", "Números Complejos (ℂ)")
)

es_complejo = True if "Complejos" in tipo_num else False

# Selector de Operación
operacion = st.sidebar.selectbox(
    "Selecciona la operación:",
    ("Suma (A + B)", "Resta (A - B)", "Multiplicación (A × B)", "Inversa (A⁻¹)")
)

st.sidebar.markdown("---")
st.sidebar.info("Nota: Para números complejos, utiliza la notación `j` (ejemplo: `3+4j` o `5j`).")

# --- Lógica de la Aplicación ---

col1, col2 = st.columns([1, 1])

# Lógica para Inversa (Solo requiere 1 matriz cuadrada)
if operacion == "Inversa (A⁻¹)":
    with st.sidebar:
        st.subheader("Dimensiones Matriz A")
        dim = st.number_input("Tamaño (N x N)", min_value=2, max_value=10, value=3)
        rows_a, cols_a = dim, dim

    st.subheader("Entrada de Datos: Matriz A")
    matriz_a = crear_matriz_input(rows_a, cols_a, "A", es_complejo)

    if st.button("Calcular Inversa"):
        st.markdown("### Resultado")
        det = np.linalg.det(matriz_a)
        
        # Verificación de determinante (con tolerancia para punto flotante)
        if np.isclose(det, 0):
            st.error("Error: La matriz es singular (Determinante = 0), no tiene inversa.")
        else:
            try:
                inversa = np.linalg.inv(matriz_a)
                c1, c2 = st.columns(2)
                with c1:
                    st.latex(r"A^{-1} =")
                with c2:
                    mostrar_matriz(inversa, "Inversa")
            except Exception as e:
                st.error(f"Ocurrió un error de cálculo: {e}")

# Lógica para Operaciones de 2 Matrices (Suma, Resta, Multiplicación)
else:
    with st.sidebar:
        st.subheader("Dimensiones")
        
        if operacion == "Multiplicación (A × B)":
            st.markdown("**Matriz A**")
            rows_a = st.number_input("Filas A", min_value=1, max_value=10, value=2)
            cols_a = st.number_input("Columnas A", min_value=1, max_value=10, value=3)
            
            st.markdown("**Matriz B**")
            st.markdown(f"*Filas B debe ser {cols_a}*")
            rows_b = cols_a # Restricción matemática forzada
            cols_b = st.number_input("Columnas B", min_value=1, max_value=10, value=2)
            
        else: # Suma y Resta
            rows = st.number_input("Filas (m)", min_value=1, max_value=10, value=3)
            cols = st.number_input("Columnas (n)", min_value=1, max_value=10, value=3)
            rows_a, cols_a = rows, cols
            rows_b, cols_b = rows, cols

    c_izq, c_der = st.columns(2)
    
    with c_izq:
        st.subheader("Matriz A")
        matriz_a = crear_matriz_input(rows_a, cols_a, "A", es_complejo)
        
    with c_der:
        st.subheader("Matriz B")
        matriz_b = crear_matriz_input(rows_b, cols_b, "B", es_complejo)

    if st.button("Calcular"):
        st.markdown("### Resultado")
        try:
            if operacion == "Suma (A + B)":
                res = matriz_a + matriz_b
                signo = "+"
            elif operacion == "Resta (A - B)":
                res = matriz_a - matriz_b
                signo = "-"
            elif operacion == "Multiplicación (A × B)":
                res = np.dot(matriz_a, matriz_b)
                signo = "\\times"
            
            # Mostrar la operación en LaTeX para que se vea profesional
            st.latex(f"C = A {signo} B")
            mostrar_matriz(res, "Resultado")
            
        except Exception as e:
            st.error(f"Error en el cálculo: {e}")