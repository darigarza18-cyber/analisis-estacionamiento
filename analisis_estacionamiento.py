import streamlit as st
import pandas as pd

st.title("📊 Análisis de Estacionamiento")

# Subir archivo
archivo = st.file_uploader("Sube el archivo Excel", type=["xlsx"])

if archivo:
    df = pd.read_excel(archivo)

    # Vista previa
    st.subheader("Vista previa de los datos")
    st.dataframe(df.head())

    # Convertir fechas
    df['CheckIn_Date'] = pd.to_datetime(df['CheckIn_Date'], errors='coerce')

    # Mostrar advertencia si hay fechas inválidas
    fechas_invalidas = df['CheckIn_Date'].isna().sum()
    if fechas_invalidas > 0:
        st.caption(f"⚠️ Se ignoraron {fechas_invalidas} registros con fechas inválidas.")

    # Filtrar fechas válidas
    df_validas = df[df['CheckIn_Date'].notna()]
    df_validas['Mes'] = df_validas['CheckIn_Date'].dt.to_period('M')

    # 🚗 Carros por mes
    carros_por_mes = df_validas['Mes'].value_counts().sort_index()
    st.subheader("🚗 Cantidad de carros por mes")
    st.bar_chart(carros_por_mes)

    # 💰 Pago promedio
    df['Parking_Cost'] = pd.to_numeric(df['Parking_Cost'], errors='coerce')
    pago_promedio = df['Parking_Cost'].mean()
    st.subheader("💰 Pago promedio")
    st.metric("Promedio", f"${pago_promedio:.2f}")

    # 📈 Distribución de tarifas: porcentaje + total + gráfica
    st.subheader("📈 Distribución de tarifas")

    conteo_tarifas = df['Parking_Cost'].value_counts().sort_index()
    porcentaje_tarifas = df['Parking_Cost'].value_counts(normalize=True).sort_index() * 100

    tabla_tarifas = pd.DataFrame({
    "Tarifa": conteo_tarifas.index,
    "Cantidad": conteo_tarifas.values,
    "Porcentaje (%)": porcentaje_tarifas.values
    })

    # 🎨 Tabla con formato condicional
    tabla_tarifas_formateada = tabla_tarifas.style.format({
    "Cantidad": "{:,}",
    "Porcentaje (%)": "{:.2f}"
    }).highlight_max(subset=["Cantidad"], color="lightgreen").highlight_min(subset=["Cantidad"], color="lightcoral")

    st.dataframe(tabla_tarifas_formateada)

    # 📊 Gráfico de barras de cantidad por tarifa
    st.bar_chart(tabla_tarifas.set_index("Tarifa")["Cantidad"])

    # 🧮 Tabla resumen
    st.subheader("📋 Tabla resumen")

    resumen = pd.DataFrame({
        "Mes": carros_por_mes.index.astype(str),
        "Carros": carros_por_mes.values
    })
    resumen["Promedio de pago"] = pago_promedio

    resumen_total = pd.DataFrame({
        "Mes": ["TOTAL"],
        "Carros": [resumen["Carros"].sum()],
        "Promedio de pago": [pago_promedio]
    })
    resumen_final = pd.concat([resumen, resumen_total], ignore_index=True)

    resumen_formateado = resumen_final.style.format({
        "Carros": "{:,}",
        "Promedio de pago": "${:,.2f}"
    }).highlight_max(subset=["Carros"], color="lightgreen").highlight_min(subset=["Carros"], color="lightcoral")

    st.dataframe(resumen_formateado)