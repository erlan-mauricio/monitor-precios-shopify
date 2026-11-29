import time
import requests
import pandas as pd
from pathlib import Path
from datetime import date, datetime
import matplotlib.pyplot as plt

RUTA_LOG = Path(__file__).parent / "bitacora.txt"
RUTA_TIENDAS = Path(__file__).parent / "tiendas.csv"
tiendas = pd.read_csv(RUTA_TIENDAS)
print(RUTA_LOG)
ahora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
hoy = date.today().strftime("%Y-%m-%d")
try:
    filas = []
    fallidas = []
    for t in range(len(tiendas)):
        nombre = tiendas["nombre"][t]
        dominio = tiendas["dominio"][t]
        url =f"https://{dominio}/products.json"
        productos = []
        moneda = tiendas["moneda"][t]
        
        try: 
            for pagina in range(1, 20):
                parametros = {"limit" : 250, "page" : pagina}
                respuesta = requests.get(url, params=parametros, timeout=10)            
                respuesta.raise_for_status()
                print(respuesta.status_code)   
                print(respuesta.url)           
                datos = respuesta.json()
                en_pagina = datos["products"]
                productos.extend(en_pagina)
                print(len(productos))
                if len(en_pagina) < 250:
                    break
                time.sleep(1)
            
            for p in range(len(productos)):
                producto = productos[p]
                variantes = producto["variants"]
                handle = producto["handle"]
                link = f"https://{dominio}/products/{handle}"
                for i in range(len(variantes)):
                    variante = variantes[i]
                    fila = {"tienda": nombre, "moneda": moneda, "producto": producto["title"], "variante": variante["title"], "precio": variante["price"], "disponible": variante["available"], "link": link, "id": variante["id"]}
                    filas.append(fila)
        except Exception as error:
            fallidas.append(nombre)
        time.sleep(1)
    print(len(filas))
    print(filas[0])
    tabla = pd.DataFrame(filas)
    tabla["fecha"] = hoy
    tabla["precio"] = pd.to_numeric(tabla["precio"])
    leidos = tabla["link"].nunique()
    con_precio= tabla[tabla["precio"] > 0]
    con_precio_n = con_precio["link"].nunique()
    print(leidos)
    print(con_precio_n)
    
    RUTA = Path(__file__).parent / "historial.csv"
    n_nuevos = 0
    n_eliminados = 0
    n_cambios_precio = 0
    n_cambios_disp =  0
    nuevos = pd.DataFrame()
    eliminados = pd.DataFrame()
    cambio_precio = pd.DataFrame()
    cambio_disp = pd.DataFrame()
    RUTA_XLSX = Path(__file__).parent / f"Reporte_{hoy}.xlsx"

    if RUTA.exists():
        anterior = pd.read_csv(RUTA)
        previas = anterior[anterior["fecha"] < hoy]
        ultima = previas["fecha"].max()
        ayer = previas[previas["fecha"] == ultima]
        if len(ayer) > 0:
            nuevos = tabla[~tabla["link"].isin(ayer["link"])]
            eliminados = ayer[~ayer["link"].isin(tabla["link"])]
            n_nuevos = nuevos["link"].nunique()
            n_eliminados = eliminados["link"].nunique()
        
            ayer_min = ayer[["id", "precio", "disponible"]]
            ayer_min = ayer_min.rename(columns={"precio" : "precio_ayer", "disponible" : "disponible_ayer"})
            unidas = pd.merge(tabla, ayer_min, on="id")
            cambio_precio = unidas[unidas["precio"] != unidas["precio_ayer"]]
            cambio_disp = unidas[unidas["disponible"] != unidas["disponible_ayer"]]
            print(len(unidas))
            n_cambios_precio = len(cambio_precio)
            n_cambios_disp = len(cambio_disp)
            print(cambio_precio[["tienda", "producto", "variante", "precio_ayer", "precio"]])
            print(cambio_disp[["tienda", "producto", "variante", "disponible_ayer", "disponible"]])
        tabla = pd.concat([anterior, tabla], ignore_index=True)
    tabla = tabla.drop_duplicates(subset=["fecha", "tienda", "id"], keep="last")
    tabla =  tabla.sort_values(["fecha", "tienda"], ignore_index=True)
    tabla.to_csv(RUTA, index=False)  
    leida = pd.read_csv(RUTA)
    print(leida) 
    print(len(leida))
    with pd.ExcelWriter(RUTA_XLSX, engine="openpyxl") as escritor:
        resumen = pd.DataFrame({"Resumen": ["Productos leídos", "Productos con precio", "Productos nuevos", "Productos eliminados", "Cambios de precio", "Cambios de disponibilidad", "Tiendas que fallaron"], "Cantidad": [leidos, con_precio_n, n_nuevos, n_eliminados, n_cambios_precio, n_cambios_disp, len(fallidas)]})
        resumen.to_excel(escritor, sheet_name= "Resumen", index=False)
        nuevos.to_excel(escritor, sheet_name= "Nuevos", index=False)        
        eliminados.to_excel(escritor, sheet_name= "Eliminados", index=False)
        cambio_precio.to_excel(escritor, sheet_name= "Cambio de Precio", index=False)    
        cambio_disp.to_excel(escritor, sheet_name= "Cambio de Disponibilidad", index=False)        
    resultado = f"{ahora} OK filas en el CSV: {len(leida)} - fallaron: {fallidas} - leídos: {leidos} - con precio: {con_precio_n} - nuevos: {n_nuevos} - eliminados: {n_eliminados} - precio cambió: {n_cambios_precio} - disponibilidad cambió: {n_cambios_disp}"
except Exception as error:
    resultado = f"{ahora} ERROR {error}"
with open(RUTA_LOG, "a", encoding="utf-8") as archivo:
    archivo.write(resultado + "\n")
print(resultado)
