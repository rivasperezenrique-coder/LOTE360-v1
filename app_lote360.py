# ============================================
# APP LOTE360 - VERSIÓN STREAMLIT
# ============================================

# 1. LIBRERÍAS NECESARIAS
# ------------------------

import streamlit as st  # streamlit siempre va primero
import pandas as pd
from pathlib import Path
from datetime import datetime
import os  # para manejar rutas de archivos

# ================================================
# CONFIGURACIÓN DE LA PÁGINA (DEBE SER LO PRIMERO)
# ================================================
st.set_page_config(
    page_title="Lote360 - Diagnóstico",  # Título de la pestaña
    page_icon="🚗",  # Icono de la pestaña
    layout="wide"  # Layout ancho para mejor visualización
)

# ============================================
# CARGA DE ARCHIVO BASE
# ============================================

BASE_DIR = Path(__file__).resolve().parent 
DATA_PATH = BASE_DIR / "data" / "Lote360_dataset_2024_2025.csv"
REPORTS_DIR = BASE_DIR / "reports"
REPORTS_DIR.mkdir(exist_ok=True)

def cargar_datos(ruta_archivo):
    
    try:
        df = pd.read_csv(DATA_PATH, parse_dates=["fecha_venta"])
        return df, None  # None como indicador de "sin error"
    except Exception as e:
        return None, str(e)  # Si hay error, mensaje

# ============================================
# FUCIONES DE LÓGICA DEL NEGOCIO
# ============================================

# ============================================
# FUNCIONES VIN (NUEVO)
# ============================================

def validar_vin(vin):
    """Valida estructura básica del VIN"""
    if pd.isna(vin):
        return False
    vin = str(vin).upper()
    if len(vin) != 17:
        return False
    if any(c in vin for c in ["I", "O", "Q"]):
        return False
    return True

def analizar_vin(df):
    """Genera métricas relacionadas con VIN"""
    resultados = {}
    
    # Validación básica
    df["vin_valido"] = df["vin"].apply(validar_vin)
    resultados["vin_validos_pct"] = df["vin_valido"].mean() * 100
    
    # Duplicados (posibles clones)
    duplicados = df["vin"].duplicated().sum()
    resultados["vin_duplicados"] = duplicados
    
    # WMI (fabricante)
    df["wmi"] = df["vin"].astype(str).str[:3]
    top_wmi = df["wmi"].value_counts().idxmax()
    resultados["wmi_top"] = top_wmi
    
    return resultados
# Aquí termina funcion para →vin←
  
def calcular_metricas(df):
    """
    Calcula todas las métricas de negocio 
    """
    resultados = {}
    
    # IDI promedio
    idi_promedio_general = df["IDI_0_10"].mean()
    resultados["idi_promedio"] = idi_promedio_general

    # Peor vendedor 
    idi_vendedor = df.groupby("vendedor")["IDI_0_10"].mean()
    resultados["peor_vendedor"] = idi_vendedor.idxmin()
    resultados["idi_peor_vendedor"] = idi_vendedor.min()
    
    # Autos lentos
    autos_lentos = df[df["dias_inventario"] > 45]
    resultados["autos_lentos"] = (len(autos_lentos) / len(df)) * 100
    
    if not autos_lentos.empty:
        resultados["modelo_problema"] = autos_lentos["modelo"].value_counts().idxmax()
    else:
        resultados["modelo_problema"] = "Sin problemas críticos"
        
    # Correlación negocio
    correlacion = df["IDI_0_10"].corr(df["utilidad_neta"])
    resultados["correlacion_idi_utilidad"] = correlacion
    
    # Segmento estrella
    utilidad_segmento = df.groupby("segmento")["utilidad_neta"].mean()
    resultados["segmento_top"] = utilidad_segmento.idxmax()
    
    return resultados

def interpretar_correlacion(valor):
    """
    Interpreta el valor de correlación 
    """
    if abs(valor) > 0.5:
        fuerza = "Alta correlación: vender rápido aumenta utilidad"
    elif abs(valor) < 0.2:
        fuerza = "Correlación moderada"
    elif abs(valor) >= 0.2:
        fuerza = "relación débil"
    else:
        return " Correlación inversa: revisar estrategia"
        
    direccion = "positiva" if valor > 0 else "negativa"
    return f"Correlación {fuerza} {direccion}"



# ============================================
# INTERFAZ DE USUARIO (LO NUEVO CON STREAMLIT)
# ============================================

# Título principal de la app
st.title("🚗 Lote360 - Sistema de Diagnóstico")
st.markdown("---")  # Línea separadora


# BARRA LATERAL (sidebar) - Para configuraciones
with st.sidebar:
    st.header("⚙️ Configuración")
    
    # Opción para cargar archivo
    st.subheader("📁 Cargar datos")
    
    # Dos formas de cargar datos:
    opcion_carga = st.radio(
        "¿Cómo quieres cargar los datos?",
        ["Usar archivo por defecto", "Subir mi propio archivo"]
    )
    
    archivo_cargado = None
    ruta_archivo = None
    
    if opcion_carga == "Subir mi propio archivo":
        archivo_cargado = st.file_uploader(
            "Selecciona un archivo CSV", 
            type=["csv"],
            help="El archivo debe tener el formato correcto"
        )
    else:
        # Ruta por defecto (ajusta según tu estructura)
        ruta_archivo = Path(__file__).parent / "data" / "Lote360_dataset_2024_2025.csv"
        st.info(f"Usando archivo: {ruta_archivo.name}")
    
    # Botón para ejecutar
    st.markdown("---")
    boton_ejecutar = st.button("🚀 Ejecutar Diagnóstico", type="primary", use_container_width=True)

# ÁREA PRINCIPAL - Donde se muestran los resultados
st.header("📊 Resultados del Diagnóstico")

# Verificar si se debe ejecutar el diagnóstico
if boton_ejecutar:
    with st.spinner("Procesando datos..."):  # Muestra un spinner mientras carga
        # PASO 1: Cargar los datos según la opción seleccionada
        if opcion_carga == "Subir mi propio archivo" and archivo_cargado is not None:
            # Si el usuario subió un archivo
            df, error = cargar_datos(archivo_cargado)
        elif opcion_carga == "Usar archivo por defecto" and ruta_archivo.exists():
            # Si usa el archivo por defecto
            df, error = cargar_datos(ruta_archivo)
        else:
            # Si hay algún problema con la carga
            st.error("❌ No se pudo cargar el archivo. Verifica la ruta o sube un archivo válido.")
            st.stop()  # Detiene la ejecución
        
        # Verificar si hubo error al cargar
        if error:
            st.error(f"❌ Error al cargar los datos: {error}")
            st.stop()
        
        # PASO 2: Calcular métricas
        metricas = calcular_metricas(df)
        # NUEVO: Análisis VIN
        metricas_vin = analizar_vin(df)

        
        # PASO 3: MOSTRAR RESULTADOS EN UN FORMATO AGRADABLE
        # ------------------------------------------------
        
        # Creamos 3 columnas para las métricas principales
        col1, col2, col3 = st.columns(3)
        
        with col1:
            # Usamos un "card" o tarjeta para cada métrica
            st.metric(
                label="📊 IDI Promedio", 
                value=f"{metricas['idi_promedio']:.2f}",
                help="Índice de Desempeño de Inventario promedio"
            )
        
        with col2:
            st.metric(
                label="🚨 Autos Lentos (>45 días)", 
                value=f"{metricas['autos_lentos']:.1f}%",
                help="Porcentaje de autos con más de 45 días en inventario"
            )
        
        with col3:
            st.metric(
                label="📈 Correlación IDI-Utilidad", 
                value=f"{metricas['correlacion_idi_utilidad']:.3f}",
                help="Relación entre velocidad de venta y utilidad"
            )
        
        # Separador
        st.markdown("---")
        
        # ============================================
        # NUEVA SECCIÓN VIN
        # ============================================

        st.subheader("🔐 Identidad Vehicular (VIN)")

        col_v1, col_v2, col_v3 = st.columns(3)

        with col_v1:
            st.metric(
                label="✅ VIN válidos",
                value=f"{metricas_vin['vin_validos_pct']:.1f}%",
                help="Porcentaje de VIN con estructura válida"
            )

        with col_v2:
            st.metric(
                label="⚠ VIN duplicados",
                value=f"{metricas_vin['vin_duplicados']}",
                help="Posibles vehículos clonados"
            )

        with col_v3:
            st.metric(
                label="🏭 WMI dominante",
                value=metricas_vin['wmi_top'],
                help="Código de fabricante más común"
            )

        st.markdown("---")
        
        # Más detalles en dos columnas
        col4, col5 = st.columns(2)
        
        with col4:
            st.subheader("⚠️ Peor Vendedor")
            st.info(f"**{metricas['peor_vendedor']}**")
            st.write(f"IDI: **{metricas['idi_peor_vendedor']:.2f}**")
            
            st.subheader("🏆 Segmento Más Rentable")
            st.success(f"**{metricas['segmento_top']}**")
        
        with col5:
            st.subheader("🚗 Modelo Problema")
            st.warning(f"**{metricas['modelo_problema']}**")
            
            st.subheader("📊 Interpretación de Correlación")
            st.write(interpretar_correlacion(metricas['correlacion_idi_utilidad']))
        
        # Separador
        st.markdown("---")
        
        # Mostrar datos crudos (opcional)
        with st.expander("👀 Ver datos originales"):
            cols_seguras = ["vin", "modelo", "vin_valido"]
            cols_existentes = [c for c in cols_seguras if c in df.columns]
            st.dataframe(df[cols_existentes].head(10))  # Muestra las primeras 10 filas
            st.caption(f"Total de registros: {len(df)}")
        
        # Botón para descargar reporte
        st.markdown("---")
        
        # Generar el mismo reporte de texto que antes
        def generar_reporte_texto(metricas):
            """Genera el reporte en formato texto (igual que el original)"""
            ahora = datetime.now().strftime("%Y-%m-%d_%H%M")
            texto = f"""
===========================================
      REPORTE LOTE360 - DIAGNÓSTICO
===========================================

📊 IDI Promedio: {metricas['idi_promedio']:.2f}

⚠ Peor vendedor: {metricas['peor_vendedor']}
   IDI: {metricas['idi_peor_vendedor']:.2f}

🚨 % Autos >45 días: {metricas['autos_lentos']:.1f}%
   Modelo problema: {metricas['modelo_problema']}

📈 Correlación IDI vs Utilidad:
   {interpretar_correlacion(metricas['correlacion_idi_utilidad'])}

🏆 Segmento más rentable:
   {metricas['segmento_top']}
   
🔐 IDENTIDAD VEHICULAR (VIN)

VIN válidos: {metricas_vin['vin_validos_pct']:.1f}%
VIN duplicados: {metricas_vin['vin_duplicados']}
WMI dominante: {metricas_vin['wmi_top']}
  

===========================================
Generado: {ahora}
===========================================
"""
            return texto
        
        reporte_texto = generar_reporte_texto(metricas)
        
        # Botón de descarga
        st.download_button(
            label="📥 Descargar Reporte (TXT)",
            data=reporte_texto,
            file_name=f"reporte_lote360_{datetime.now().strftime('%Y%m%d_%H%M')}.txt",
            mime="text/plain",
            use_container_width=True
        )
        
        # Mensaje de éxito
        st.balloons()  # Efecto visual divertido
        st.success("✅ ¡Diagnóstico completado con éxito!")

else:
    # Mensaje inicial cuando no se ha ejecutado nada
    st.info("👈 Configura las opciones en la barra lateral y haz clic en 'Ejecutar Diagnóstico'")
    
    # Mostrar una imagen o mensaje de bienvenida
    st.markdown("""
    ### Bienvenido a Lote360
    
    Esta aplicación te permite:
    - 📊 Analizar el rendimiento de inventario
    - 🚗 Identificar modelos con problemas
    - 📈 Evaluar correlaciones de negocio
    - 🏆 Detectar segmentos más rentables
    - 🔐 IDENTIDAD VEHICULAR (VIN)
    
    **¡Comienza configurando los datos en la barra lateral!**
    """)

# Pie de página
st.markdown("---")
st.caption("Desarrollado con ❤️ usando Streamlit - Lote360 v1.0")
