"""
Estación meteorologica con datos reales de la API Open-meteo

Consulta la localizacion y la prevision de los siguientes dias para varias ciudades
calcula estadisticas semanales y muestra el informe por consola generando graficos con
matplotlib
"""

import requests

URL_GEOCODING = "https://geocoding-api.open-meteo.com/v1/search"
URL_PREVISION = "https://api.open-meteo.com/v1/forecast"

CIUDADES_INICIALES = [
    "Santiago de Compostela",
    "Madrid",
    "Barcelona",
    "Sevilla",
    "Bilbao",
]

DIAS_PREVISION = 7
MAX_CIUDADES = 8

DESCRIPCION_TIEMPO = {
    0: "Despejado",
    1: "Mayormente despejado",
    2: "Parcialmente nuboso",
    3: "Nublado",
    45: "Niebla",
    51: "Llovizna",
    61: "Lluvia débil",
    63: "Lluvia moderada",
    65: "Lluvia fuerte",
    80: "Chubascos",
    95: "Tormenta",

}

def normalizar_ciudades(texto):
    """
    Cadena con nombres de ciudades separados por comas
    Parametros:
        texto(str) : Cadena introducida por el usuario con ciudades separadas por comas

    Devuelve:
        list: Lista de nombres en minuscula sin repetirse
    """
    ciudades_limpias = []
    partes = texto.split(",")
    for parte in partes:
        nombre = parte.strip().lower()
        if nombre != "" and nombre not in ciudades_limpias:
            ciudades_limpias.append(nombre)
    return ciudades_limpias

def combinar_ciudades(ciudades_iniciales, ciudades_extra, max_ciudades):
    """
    Mecla la lista de ciudades iniciales con las que añade el usuario sin niguna repetida
    teniendo hasta un maximo y sin tener en cuenta las mayusculas

    Parametros:
        ciudades_iniciales (list): Lista de nombres de los que partimos
        ciudades_extra (list): Lista de nombres ya normalizados en minusculas
        max_ciudades (int): Numero maximo de ciudades permitidas.

    Devuelve: 
        list: Una lista con las ciudades pero sin superar el max_ciudades
    """

    lista_final = list(ciudades_iniciales[:max_ciudades])
    ya_presentes = []

    for ciudad in lista_final:
        ya_presentes.append(ciudad.lower())

    for ciudad in ciudades_extra:
        if len(lista_final) >= max_ciudades:
            break
        if ciudad not in ya_presentes:
            lista_final.append(ciudad)
            ya_presentes.append(ciudad)
    return lista_final

def buscar_ciudad(nombre):
    """
    Localizamos una ciudad en el servicio de geocoding

    Parametros: 
        nombre(str):Nombre de la ciudad que se quiere buscar
    
    Devuelve:
        Dict: El primer diccionario de resultados si existe la ciudad
        NOne: si no encuentra, el codigo HTTP no es 200 o falla la conexion
    """

    parametros = {
        "name": nombre,
        "count": 1,
        "language": "es",
    }

    try:
        respuesta = requests.get(URL_GEOCODING, params=parametros, timeout=10)
    except requests.exceptions.RequestException:
        return None

    if respuesta.status_code != 200:
        return None

    datos = respuesta.json()
    resultados = datos.get("results")

    if resultados:
        return resultados[0]

    return None

def descargar_prevision(latitud, longitud):
    """
    Descargamos la previson meteorologica diaria para unas coordenadas

    PArametros: 
        latitud(float): Latitud de la ciudad
        longitud(float): Longitud de la ciudad
    
    Devuelve:
        dict: Diccionario JSON devuelto por la API
        None: Si el codigo HTTP no es 200 o se produce un error de conexion
    """

    parametros = {
        "latitude": latitud,
        "longitude": longitud,
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum",
        "timezone": "auto",
        "forecast_days": DIAS_PREVISION,
    }

    try:
        respuesta = requests.get(URL_PREVISION, params=parametros, timeout=10)
    except requests.exceptions.RequestException:
        return None

    if respuesta.status_code != 200:
        return None

    return respuesta.json()

def formatear_fecha(fecha_iso):
    """
    Convierte la fecha en formato año mes dia a dia mes año

    Parametros:
        fecha_iso(str): fecha en formato año mes dia

    Devuelve:
        str: fecha formateada en dia mes año
    """

    anio, mes, dia = fecha_iso.split("-")
    return "/".join([dia, mes, anio])

def construir_ficha(ciudad, prevision):
    """
    Contruimos la ficha de una ciudad combinando la localizacion y su prevision diaria

    Parametros:
        ciudad(dict): Diccionario devuelto por buscar_ciudad()
        prevision(dict): Diccionario devuelto por descargar_prevision()

    Devuelve: 
        dict: la ficha con las claves de nombre, pais, region, coordenadas y dias
    """

    diario = prevision["daily"]
    fechas = diario["time"]
    codigos = diario["weather_code"]
    maximas = diario["temperature_2m_max"]
    minimas = diario["temperature_2m_min"]
    lluvias = diario["precipitation_sum"]

    dias = []

    for i in range(len(fechas)):
        codigo = codigos[i]
        registro_dia = {
            "fecha": formatear_fecha(fechas[i]),
            "tmax": maximas[i],
            "tmin": minimas[i],
            "lluvia": lluvias[i],
            "tiempo": DESCRIPCION_TIEMPO.get(codigo, "Sin descripción"),
        }
        dias.append(registro_dia)

    ficha = {
        "nombre": ciudad["name"],
        "pais": ciudad.get("country", "Desconocido"),
        "region": ciudad.get("admin1", ""),
        "coordenadas": (
            round(ciudad["latitude"], 2),
            round(ciudad["longitude"], 2),
        ),
        "dias": dias,
    }
    return ficha

def temperatura_media(ficha):
    """
    Calcula la temperatura media semanal a partir de la media diaria

    Parametros:
        ficha(dict): Ficha generada por construir_ficha

    Devuelve
        float: Temperatura media de la semana redondeada a un deciamal
    """
    dias = ficha["dias"]
    if not dias:
        return 0.0

    suma_medias = 0.0
    for dia in dias:
        media_dia = (dia["tmax"] + dia["tmin"]) / 2
        suma_medias += media_dia
    return round(suma_medias / len(dias), 1)

def extremos_semana(ficha):
    """
    Obtiene la temperatura mínima más baja y la máxima más alta de la semana

    Parámetros:
        ficha (dict): Ficha de una ciudad generada por construir_ficha()

    Devuelve:
        tuple: Tupla (minima, maxima) redondeadas a un decimal
    """
    dias = ficha["dias"]
    minima = dias[0]["tmin"]
    maxima = dias[0]["tmax"]

    for dia in dias:
        if dia["tmin"] < minima:
            minima = dia["tmin"]
        if dia["tmax"] > maxima:
            maxima = dia["tmax"]

    return (round(minima, 1), round(maxima, 1))

def lluvia_total(ficha):
    """
    Calcula la precipitacion total acumulada de toda la semana en milimetros

    Parametros:
        ficha(dict): Ficha de una ciudad generada por construir_ficha

    Devuelve:
        float: Milimetros de lluvia totales redondeado a un decimal
    """

    total = 0.0
    for dia in ficha["dias"]:
        total += dia["lluvia"]

    return round(total, 1)

def dia_mas_lluvioso(ficha):
    """
    Localizo el dia con mayor lluvia acumulado en una semana

    Parametro:
        ficha(dict): Ficha de una ciudad generada por construir_ficha()

    Devuelve:
        tuple: Tupla (fecha, lluvia) del dia con mas lluvia y la lluvia redondeada a un decimal     
    """
    dias = ficha["dias"]
    mejor_dia = dias[0]

    for dia in dias:
        if dia["lluvia"] > mejor_dia["lluvia"]:
            mejor_dia = dia
    return (mejor_dia["fecha"], round(mejor_dia["lluvia"], 1))

def agrupar_por_tiempo(ficha):
    """
    Agrupa las fechas de una ciudad según la descripción del tiempo

    Parámetros:
        ficha (dict): Ficha de una ciudad generada por construir_ficha()

    Devuelve:
        dict: Diccionario donde cada clave es una descripción del tiempo
        y su valor es la lista de fechas en las que se da
    """
    grupos = {}

    for dia in ficha["dias"]:
        descripcion = dia["tiempo"]
        if descripcion not in grupos:
            grupos[descripcion] = []
        grupos[descripcion].append(dia["fecha"])

    return grupos

def ranking(ciudades):
    """
    Ordena las fichas de ciudades de mayor a menor temperatura media semanal
    sin modificar la lista original

    Parámetros:
        ciudades (list): Lista de fichas de ciudades

    Devuelve:
        list: Nueva lista con las fichas ordenadas de la más caliente a la más fría
    """
    return sorted(ciudades, key=temperatura_media, reverse=True)

def buscar_dias(ficha, texto):
    """
    Busca los días de una ficha cuya descripción del tiempo contenga
    un fragmento de texto, sin distinguir mayúsculas de minúsculas.

    Parámetros:
        ficha (dict): Ficha de una ciudad generada por construir_ficha()
        texto (str): UN trozo de descripción del tiempo para buscar

    Devuelve:
        tuple: Tupla donde hay_resultados es un booleano y 
        lista_de_dias contiene los diccionarios de los días que coinciden con la búsqueda
    """
    texto_limpio = texto.strip().lower()
    lista_de_dias = []

    if texto_limpio != "":
        for dia in ficha["dias"]:
            if texto_limpio in dia["tiempo"].lower():
                lista_de_dias.append(dia)

    hay_resultados = len(lista_de_dias) > 0
    return (hay_resultados, lista_de_dias)
