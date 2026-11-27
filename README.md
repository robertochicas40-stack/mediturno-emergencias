# MediTurno — Sistema de Atención de Emergencias Hospitalarias

Sistema en consola desarrollado en **Python** (POO) para gestionar el flujo de pacientes en emergencias hospitalarias en las áreas de **Medicina General**, **Pediatría** y **Trauma**, aplicando estructuras de datos y algoritmos clásicos sin librerías externas.

## Integrantes
- **Roberto Antonio Bautista Tablas** — `BT100125`
- **Andrea Michelle Caballero Suarez** — `CS101626`
- **Roberto Carlos Meza Chicas** — `MC101125`
- **Genesis Adriana Flores Cornejo** — `FC100225`

**Asignatura:** Estructura de Datos y Algoritmos  
**Docente:** Ing. Wilfredo Magaña  
**Fecha:** 26/11/2026

## Estructuras de Datos y Algoritmos Implementados
- **Colas por área (`ColaArea`) + Burbuja:** Cada especialidad mantiene su cola de espera ordenada por nivel de urgencia (1 a 5, mayor gravedad primero) y desempata por número de expediente menor (orden de llegada).
- **Lista doblemente ligada (`ListaDobleHistorial`):** Registra pacientes atendidos con recorrido de inicio a fin y de fin a inicio durante la jornada.
- **Pila LIFO (`PilaAcciones`):** Almacena acciones administrativas (`REGISTRO`, `ATENDER`, `RETIRAR`) para permitir **deshacer** la última operación.
- **Árbol Binario de Búsqueda iterativo (`ArbolExpedientes`):** Indexa expedientes por número de forma iterativa (evitando desbordamiento de pila ante expedientes consecutivos) y permite listarlos en orden (*inorden*).
- **Grafo hospitalario (`GrafoHospital`):** Representa áreas y distancias en metros desde `Recepcion` para comparar rutas con menos tramos (**BFS**) frente a la ruta más corta en metros (**Dijkstra**).
- **Búsquedas y cierre:** Incluye búsqueda secuencial por apellido, búsqueda binaria de médicos por código (con comparativa de tiempos en 1k, 10k y 100k elementos) y liberación explícita de referencias con `gc.collect()` al salir.

## Ejecución
1. Asegurate de tener **Python 3** instalado.
2. Ejecutá el archivo principal desde consola o tu editor:
   ```bash
   python mediturno-emergencias.py
   python main.py
