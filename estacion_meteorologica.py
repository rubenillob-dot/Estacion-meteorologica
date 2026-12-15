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
