from collections import deque
from datetime import datetime
import gc
import time

# Escala de urgencia: 5 = más grave, 1 = menos grave
URGENCIA_MIN = 1
URGENCIA_MAX = 5

AREAS_VALIDAS = ("Medicina General", "Pediatria", "Trauma")
EN_ESPERA = "En espera"
ATENDIDO = "Atendido"
NO_ATENDIDO = "No atendido"
CANCELADO = "Registro cancelado"


def ahora():
    return datetime.now().strftime("%H:%M:%S")


class Paciente:
    def __init__(self, expediente, nombre, urgencia, area):
        self.expediente = expediente
        self.nombre = nombre
        self.urgencia = urgencia
        self.area = area
        self.estado = EN_ESPERA
        self.hora_llegada = ahora()
        self.hora_salida = None
        self.siguiente = None

    def apellido(self):
        partes = self.nombre.strip().split()
        return partes[-1].lower() if partes else ""

    def __str__(self):
        return (
            f"Exp: {self.expediente} | {self.nombre} | Area: {self.area} "
            f"| Urgencia: {self.urgencia} | Estado: {self.estado} | Llegada: {self.hora_llegada}"
        )


class NodoHistorialDoble:
    def __init__(self, paciente):
        self.paciente = paciente
        self.siguiente = None
        self.anterior = None


class ListaDobleHistorial:
    """Lista doblemente ligada de pacientes atendidos en la jornada (adelante / atrás)."""

    def __init__(self):
        self.cabeza = None
        self.cola = None

    def insertar_atendido(self, paciente):
        nodo = NodoHistorialDoble(paciente)
        if self.cabeza is None:
            self.cabeza = self.cola = nodo
        else:
            nodo.anterior = self.cola
            self.cola.siguiente = nodo
            self.cola = nodo

    def eliminar_por_expediente(self, expediente):
        actual = self.cabeza
        while actual is not None:
            if actual.paciente.expediente == expediente:
                if actual.anterior:
                    actual.anterior.siguiente = actual.siguiente
                else:
                    self.cabeza = actual.siguiente
                if actual.siguiente:
                    actual.siguiente.anterior = actual.anterior
                else:
                    self.cola = actual.anterior
                actual.siguiente = None
                actual.anterior = None
                return actual.paciente
            actual = actual.siguiente
        return None

    def recorrer_adelante(self):
        actual = self.cabeza
        if actual is None:
            print("\nNo hay pacientes atendidos registrados en la jornada.")
            return
        print("\n--- PACIENTES ATENDIDOS (INICIO -> FIN) ---")
        while actual is not None:
            p = actual.paciente
            print(f"{p} | Salida: {p.hora_salida or '-'}")
            actual = actual.siguiente

    def recorrer_atras(self):
        actual = self.cola
        if actual is None:
            print("\nNo hay pacientes atendidos registrados en la jornada.")
            return
        print("\n--- PACIENTES ATENDIDOS (FIN -> INICIO) ---")
        while actual is not None:
            p = actual.paciente
            print(f"{p} | Salida: {p.hora_salida or '-'}")
            actual = actual.anterior

    def contar_atendidos(self):
        total = 0
        actual = self.cabeza
        while actual is not None:
            total += 1
            actual = actual.siguiente
        return total

    def liberar_memoria(self):
        actual = self.cabeza
        liberados = 0
        while actual is not None:
            siguiente = actual.siguiente
            actual.siguiente = None
            actual.anterior = None
            actual.paciente = None
            actual = siguiente
            liberados += 1
        self.cabeza = None
        self.cola = None
        return liberados


class NodoPila:
    def __init__(self, accion):
        self.accion = accion
        self.siguiente = None


class PilaAcciones:
    """Pila LIFO para historial de acciones administrativas y función deshacer."""

    def __init__(self):
        self.tope = None

    def esta_vacia(self):
        return self.tope is None

    def apilar(self, accion):
        nodo = NodoPila(accion)
        nodo.siguiente = self.tope
        self.tope = nodo

    def desapilar(self):
        if self.esta_vacia():
            return None
        nodo = self.tope
        self.tope = self.tope.siguiente
        nodo.siguiente = None
        return nodo.accion

    def liberar_memoria(self):
        liberados = 0
        while self.tope is not None:
            siguiente = self.tope.siguiente
            self.tope.siguiente = None
            self.tope.accion = None
            self.tope = siguiente
            liberados += 1
        return liberados


class NodoABB:
    def __init__(self, paciente):
        self.paciente = paciente
        self.izquierda = None
        self.derecha = None


class ArbolExpedientes:
    """Árbol Binario de Búsqueda (ABB) indexado por número de expediente.

    Nota: como los expedientes son consecutivos, el árbol crece hacia la derecha
    (caso degenerado, búsqueda O(n)). Todo es iterativo para no agotar la recursión.
    """

    def __init__(self):
        self.raiz = None

    def insertar(self, paciente):
        nuevo = NodoABB(paciente)
        if self.raiz is None:
            self.raiz = nuevo
            return
        actual = self.raiz
        while True:
            if paciente.expediente < actual.paciente.expediente:
                if actual.izquierda is None:
                    actual.izquierda = nuevo
                    return
                actual = actual.izquierda
            elif paciente.expediente > actual.paciente.expediente:
                if actual.derecha is None:
                    actual.derecha = nuevo
                    return
                actual = actual.derecha
            else:
                actual.paciente = paciente
                return

    def buscar(self, expediente):
        actual = self.raiz
        while actual is not None:
            if expediente == actual.paciente.expediente:
                return actual.paciente
            if expediente < actual.paciente.expediente:
                actual = actual.izquierda
            else:
                actual = actual.derecha
        return None

    def inorden(self):
        if self.raiz is None:
            print("\nEl árbol de expedientes está vacío.")
            return
        print("\n--- EXPEDIENTES ORDENADOS ---")
        pila = []
        actual = self.raiz
        while pila or actual is not None:
            while actual is not None:
                pila.append(actual)
                actual = actual.izquierda
            actual = pila.pop()
            print(actual.paciente)
            actual = actual.derecha

    def liberar_memoria(self):
        liberados = 0
        pila = [self.raiz] if self.raiz is not None else []
        while pila:
            nodo = pila.pop()
            if nodo.izquierda is not None:
                pila.append(nodo.izquierda)
            if nodo.derecha is not None:
                pila.append(nodo.derecha)
            nodo.izquierda = None
            nodo.derecha = None
            nodo.paciente = None
            liberados += 1
        self.raiz = None
        return liberados


class ColaArea:
    """Cola FIFO por área hospitalaria (con soporte de ordenamiento por burbuja)."""

    def __init__(self, nombre_area):
        self.nombre_area = nombre_area
        self.frente = None
        self.final = None

    def esta_vacia(self):
        return self.frente is None

    def encolar_nodo(self, paciente):
        paciente.siguiente = None
        paciente.estado = EN_ESPERA
        paciente.area = self.nombre_area
        if self.esta_vacia():
            self.frente = self.final = paciente
        else:
            self.final.siguiente = paciente
            self.final = paciente

    def desencolar_frente(self):
        if self.esta_vacia():
            return None
        paciente = self.frente
        self.frente = paciente.siguiente
        if self.frente is None:
            self.final = None
        paciente.siguiente = None
        return paciente

    def remover_expediente(self, expediente):
        if self.esta_vacia():
            return None
        if self.frente.expediente == expediente:
            return self.desencolar_frente()
        anterior = self.frente
        while anterior.siguiente is not None and anterior.siguiente.expediente != expediente:
            anterior = anterior.siguiente
        if anterior.siguiente is None:
            return None
        objetivo = anterior.siguiente
        anterior.siguiente = objetivo.siguiente
        if anterior.siguiente is None:
            self.final = anterior
        objetivo.siguiente = None
        return objetivo

    def a_lista(self):
        elementos = []
        actual = self.frente
        while actual is not None:
            elementos.append(actual)
            actual = actual.siguiente
        return elementos

    def reconstruir_desde_lista(self, elementos):
        self.frente = self.final = None
        for p in elementos:
            p.siguiente = None
            if self.frente is None:
                self.frente = self.final = p
            else:
                self.final.siguiente = p
                self.final = p

    def liberar_memoria(self):
        actual = self.frente
        liberados = 0
        while actual is not None:
            siguiente = actual.siguiente
            actual.siguiente = None
            actual = siguiente
            liberados += 1
        self.frente = None
        self.final = None
        return liberados


class GrafoHospital:
    """Grafo del hospital: áreas como vértices y pasillos con distancia (metros) como aristas."""

    def __init__(self):
        self.adyacencia = {}

    def agregar_arista(self, origen, destino, metros):
        self.adyacencia.setdefault(origen, []).append((destino, metros))
        self.adyacencia.setdefault(destino, []).append((origen, metros))

    def ruta_bfs(self, inicio, objetivo):
        if inicio not in self.adyacencia or objetivo not in self.adyacencia:
            return None
        visitados = {inicio}
        cola = deque([[inicio]])
        while cola:
            camino = cola.popleft()
            actual = camino[-1]
            if actual == objetivo:
                return camino
            for vecino, _ in self.adyacencia[actual]:
                if vecino not in visitados:
                    visitados.add(vecino)
                    cola.append(camino + [vecino])
        return None

    def ruta_dijkstra(self, inicio, objetivo):
        if inicio not in self.adyacencia or objetivo not in self.adyacencia:
            return None, float("inf")
        distancias = {nodo: float("inf") for nodo in self.adyacencia}
        anteriores = {nodo: None for nodo in self.adyacencia}
        distancias[inicio] = 0
        no_visitados = set(self.adyacencia.keys())

        while no_visitados:
            actual = min(no_visitados, key=lambda n: distancias[n])
            if distancias[actual] == float("inf") or actual == objetivo:
                break
            no_visitados.remove(actual)
            for vecino, metros in self.adyacencia[actual]:
                if vecino in no_visitados:
                    nueva_dist = distancias[actual] + metros
                    if nueva_dist < distancias[vecino]:
                        distancias[vecino] = nueva_dist
                        anteriores[vecino] = actual

        if distancias[objetivo] == float("inf"):
            return None, float("inf")

        camino = []
        actual = objetivo
        while actual is not None:
            camino.append(actual)
            actual = anteriores[actual]
        camino.reverse()
        return camino, distancias[objetivo]


class SistemaMediTurno:
    def __init__(self):
        self.colas_area = {area: ColaArea(area) for area in AREAS_VALIDAS}
        self.historial_atendidos = ListaDobleHistorial()
        self.no_atendidos = []
        self.pila_acciones = PilaAcciones()
        self.abb_expedientes = ArbolExpedientes()
        self.grafo = self._construir_grafo_hospital()
        self.proximo_expediente = 1001
        self.medicos = [
            {"codigo": 102, "nombre": "Dra. Elena Rivas", "area": "Pediatria"},
            {"codigo": 105, "nombre": "Dr. Mario Castro", "area": "Medicina General"},
            {"codigo": 108, "nombre": "Dra. Sofia Molina", "area": "Trauma"},
            {"codigo": 112, "nombre": "Dr. Luis Mendoza", "area": "Medicina General"},
            {"codigo": 115, "nombre": "Dra. Andrea Paz", "area": "Pediatria"},
            {"codigo": 119, "nombre": "Dr. Carlos Fuentes", "area": "Trauma"},
        ]

    def _construir_grafo_hospital(self):
        g = GrafoHospital()
        g.agregar_arista("Recepcion", "Pasillo Central", 12)
        g.agregar_arista("Pasillo Central", "Medicina General", 18)
        g.agregar_arista("Pasillo Central", "Pediatria", 24)
        g.agregar_arista("Pasillo Central", "Pasillo Quirurgico", 20)
        g.agregar_arista("Pasillo Quirurgico", "Trauma", 15)
        g.agregar_arista("Medicina General", "Pediatria", 14)
        g.agregar_arista("Recepcion", "Pediatria", 50)  # atajo largo: BFS lo elige, Dijkstra no
        return g

    def registrar_paciente(self, nombre, urgencia, area, registrar_en_pila=True):
        exp = self.proximo_expediente
        self.proximo_expediente += 1
        paciente = Paciente(exp, nombre, urgencia, area)
        self.colas_area[area].encolar_nodo(paciente)
        self.ordenar_urgencia_burbuja(area)  # la cola siempre queda ordenada por urgencia
        self.abb_expedientes.insertar(paciente)
        if registrar_en_pila:
            self.pila_acciones.apilar({"tipo": "REGISTRO", "paciente": paciente})
        return paciente

    def mostrar_colas_por_area(self):
        for area in AREAS_VALIDAS:
            elementos = self.colas_area[area].a_lista()
            print(f"\n--- COLA: {area.upper()} ({len(elementos)}) ---")
            if not elementos:
                print("Sin pacientes en espera.")
            for idx, p in enumerate(elementos, start=1):
                print(f"{idx}. {p}")

    def atender_paciente_area(self, area):
        paciente = self.colas_area[area].desencolar_frente()
        if paciente is None:
            return None
        paciente.estado = ATENDIDO
        paciente.hora_salida = ahora()
        self.historial_atendidos.insertar_atendido(paciente)
        self.pila_acciones.apilar({"tipo": "ATENDER", "paciente": paciente})
        return paciente

    def retirar_paciente_no_atendido(self, expediente):
        for area in AREAS_VALIDAS:
            paciente = self.colas_area[area].remover_expediente(expediente)
            if paciente is not None:
                paciente.estado = NO_ATENDIDO
                paciente.hora_salida = ahora()
                self.no_atendidos.append(paciente)
                self.pila_acciones.apilar({"tipo": "RETIRAR", "paciente": paciente})
                return paciente
        return None

    def deshacer_ultima_accion(self):
        accion = self.pila_acciones.desapilar()
        if accion is None:
            return None, "No hay acciones administrativas para deshacer."

        tipo = accion["tipo"]
        paciente = accion["paciente"]

        if tipo == "REGISTRO":
            removido = self.colas_area[paciente.area].remover_expediente(paciente.expediente)
            if removido:
                paciente.estado = CANCELADO
                return tipo, f"Se deshizo el registro de {paciente.nombre} (Exp: {paciente.expediente})."
            return tipo, "No se pudo deshacer el registro (el paciente ya cambió de estado)."

        if tipo == "ATENDER":
            extraido = self.historial_atendidos.eliminar_por_expediente(paciente.expediente)
            if extraido:
                extraido.hora_salida = None
                self.colas_area[extraido.area].encolar_nodo(extraido)
                self.ordenar_urgencia_burbuja(extraido.area)
                return tipo, f"Se deshizo la atención de {extraido.nombre}; volvió a {extraido.area}."
            return tipo, "No se pudo revertir la atención."

        if tipo == "RETIRAR":
            if paciente in self.no_atendidos:
                self.no_atendidos.remove(paciente)
            paciente.hora_salida = None
            self.colas_area[paciente.area].encolar_nodo(paciente)
            self.ordenar_urgencia_burbuja(paciente.area)
            return tipo, f"Se deshizo el retiro de {paciente.nombre}; volvió a {paciente.area}."

        return tipo, "Acción desconocida."

    def ordenar_urgencia_burbuja(self, area):
        """Ordena la cola de un área por urgencia (mayor a menor) usando Burbuja.
        A igual urgencia se respeta el orden de llegada (expediente menor primero)."""
        lista = self.colas_area[area].a_lista()
        n = len(lista)
        for i in range(n):
            intercambio = False
            for j in range(0, n - i - 1):
                a, b = lista[j], lista[j + 1]
                if a.urgencia < b.urgencia or (a.urgencia == b.urgencia and a.expediente > b.expediente):
                    lista[j], lista[j + 1] = lista[j + 1], lista[j]
                    intercambio = True
            if not intercambio:
                break
        self.colas_area[area].reconstruir_desde_lista(lista)
        return lista

    def buscar_por_apellido_secuencial(self, apellido_objetivo):
        """Búsqueda secuencial por apellido en espera, atendidos y retirados."""
        objetivo = apellido_objetivo.strip().lower()
        resultados = []

        for area in AREAS_VALIDAS:
            actual = self.colas_area[area].frente
            while actual is not None:
                if actual.apellido() == objetivo:
                    resultados.append(actual)
                actual = actual.siguiente

        actual_atendido = self.historial_atendidos.cabeza
        while actual_atendido is not None:
            paciente = actual_atendido.paciente
            if paciente.apellido() == objetivo:
                resultados.append(paciente)
            actual_atendido = actual_atendido.siguiente

        for paciente in self.no_atendidos:
            if paciente.apellido() == objetivo:
                resultados.append(paciente)

        return resultados

    def buscar_medico_binaria(self, codigo_buscado):
        """Búsqueda binaria sobre arreglo de médicos ordenado por código."""
        izquierda = 0
        derecha = len(self.medicos) - 1
        while izquierda <= derecha:
            medio = (izquierda + derecha) // 2
            codigo_medio = self.medicos[medio]["codigo"]
            if codigo_medio == codigo_buscado:
                return self.medicos[medio]
            if codigo_medio < codigo_buscado:
                izquierda = medio + 1
            else:
                derecha = medio - 1
        return None

    def mostrar_ruta_area(self, area_destino):
        camino_bfs = self.grafo.ruta_bfs("Recepcion", area_destino)
        camino_dij, metros = self.grafo.ruta_dijkstra("Recepcion", area_destino)
        print(f"\nRuta con menos tramos hacia {area_destino}:")
        print(" -> ".join(camino_bfs) if camino_bfs else "No disponible")
        if camino_dij:
            print(f"Ruta más corta ({metros} m):")
            print(" -> ".join(camino_dij))

    def limpiar_estructuras(self):
        """Libera explícitamente las referencias de todas las estructuras al cerrar."""
        nodos_colas = sum(cola.liberar_memoria() for cola in self.colas_area.values())
        nodos_doble = self.historial_atendidos.liberar_memoria()
        nodos_pila = self.pila_acciones.liberar_memoria()
        nodos_abb = self.abb_expedientes.liberar_memoria()
        self.no_atendidos.clear()
        self.grafo.adyacencia.clear()
        gc.collect()
        return {
            "colas": nodos_colas,
            "lista_doble": nodos_doble,
            "pila": nodos_pila,
            "abb": nodos_abb,
        }

    def precargar_datos(self):
        datos_iniciales = [
            ("Ana Lopez", 2, "Medicina General"),
            ("Carlos Mendez", 4, "Trauma"),
            ("Maria Gomez", 3, "Pediatria"),
            ("Jose Ramirez", 5, "Trauma"),
            ("Lucia Hernandez", 1, "Medicina General"),
            ("Diego Flores", 4, "Pediatria"),
            ("Sofia Castellanos", 2, "Medicina General"),
            ("Fernando Cruz", 5, "Trauma"),
            ("Valeria Morales", 3, "Pediatria"),
            ("Ricardo Reyes", 1, "Medicina General"),
            ("Paola Rivera", 4, "Trauma"),
            ("Kevin Ortiz", 2, "Pediatria"),
            ("Camila Navarro", 3, "Medicina General"),
            ("Daniela Chavez", 5, "Trauma"),
            ("Mateo Aguilar", 2, "Pediatria"),
            ("Elena Vasquez", 4, "Medicina General"),
            ("Oscar Guzman", 1, "Trauma"),
            ("Gabriela Pena", 3, "Pediatria"),
            ("Andres Lemus", 4, "Medicina General"),
            ("Natalia Portillo", 2, "Trauma"),
        ]
        for nombre, urgencia, area in datos_iniciales:
            self.registrar_paciente(nombre, urgencia, area, registrar_en_pila=False)


def leer_entero(mensaje, minimo=None, maximo=None):
    while True:
        try:
            valor = int(input(mensaje))
        except ValueError:
            print("Error: ingrese un número entero válido.")
            continue
        if (minimo is not None and valor < minimo) or (maximo is not None and valor > maximo):
            print(f"Error: el valor debe estar entre {minimo} y {maximo}.")
            continue
        return valor


def leer_texto_no_vacio(mensaje):
    while True:
        texto = input(mensaje).strip()
        if texto:
            return texto
        print("Error: este campo no puede estar vacío.")


def seleccionar_area():
    print("Áreas disponibles:")
    for idx, area in enumerate(AREAS_VALIDAS, start=1):
        print(f"  {idx}. {area}")
    eleccion = leer_entero("Seleccione área (1-3): ", 1, len(AREAS_VALIDAS))
    return AREAS_VALIDAS[eleccion - 1]


def comparar_tiempos_busqueda():
    print("\n--- COMPARACIÓN DE TIEMPOS: SECUENCIAL VS BINARIA ---")
    for n in (1000, 10000, 100000):
        datos = list(range(n))
        objetivo = n - 1

        t0 = time.perf_counter()
        for item in datos:
            if item == objetivo:
                break
        t_seq = (time.perf_counter() - t0) * 1000

        t1 = time.perf_counter()
        izq, der = 0, len(datos) - 1
        while izq <= der:
            mid = (izq + der) // 2
            if datos[mid] == objetivo:
                break
            if datos[mid] < objetivo:
                izq = mid + 1
            else:
                der = mid - 1
        t_bin = (time.perf_counter() - t1) * 1000

        print(f"N = {n:6d} | Secuencial: {t_seq:8.4f} ms | Binaria: {t_bin:8.4f} ms")


def mostrar_menu():
    print("\n================ MEDITURNO ================")
    print("1. Registrar nuevo paciente")
    print("2. Mostrar colas por área")
    print("3. Atender siguiente paciente de un área")
    print("4. Retirar paciente (no atendido)")
    print("5. Consultar expediente por número")
    print("6. Buscar médico por código")
    print("7. Deshacer última acción administrativa")
    print("8. Ver pacientes atendidos")
    print("9. Mostrar ruta desde Recepción a un área")
    print("10. Ver pacientes no atendidos (retirados)")
    print("11. Ver expedientes ordenados")
    print("12. Buscar paciente por apellido")
    print("13. Comparar tiempos de búsqueda (1k, 10k, 100k)")
    print("0. Salir")


def ejecutar_opcion(opcion, sistema):
    if opcion == "1":
        nombre = leer_texto_no_vacio("Nombre y apellido: ")
        urgencia = leer_entero(
            f"Urgencia ({URGENCIA_MIN}-{URGENCIA_MAX}, {URGENCIA_MAX} = más grave): ",
            URGENCIA_MIN,
            URGENCIA_MAX,
        )
        area = seleccionar_area()
        paciente = sistema.registrar_paciente(nombre, urgencia, area)
        print(f"Registrado con éxito -> {paciente}")
    elif opcion == "2":
        sistema.mostrar_colas_por_area()
    elif opcion == "3":
        area = seleccionar_area()
        atendido = sistema.atender_paciente_area(area)
        if atendido:
            print(f"Atendido: {atendido}")
        else:
            print(f"No hay pacientes en espera en {area}.")
    elif opcion == "4":
        exp = leer_entero("Número de expediente a retirar: ")
        retirado = sistema.retirar_paciente_no_atendido(exp)
        if retirado:
            print(f"Retirado como No atendido: {retirado}")
        else:
            print(f"No se encontró el expediente {exp} en las colas activas.")
    elif opcion == "5":
        exp = leer_entero("Número de expediente a consultar: ")
        encontrado = sistema.abb_expedientes.buscar(exp)
        print(encontrado if encontrado else "Expediente no encontrado.")
    elif opcion == "6":
        print("\n--- DIRECTORIO DE MÉDICOS (ORDENADO POR CÓDIGO) ---")
        for m in sistema.medicos:
            print(f"Código: {m['codigo']} | {m['nombre']} ({m['area']})")
        codigo = leer_entero("\nIngrese el código de médico a buscar: ")
        medico = sistema.buscar_medico_binaria(codigo)
        if medico:
            print(f"Encontrado -> Médico: {medico['nombre']} | Código: {medico['codigo']} | Área: {medico['area']}")
        else:
            print("Médico no encontrado.")
    elif opcion == "7":
        _, mensaje = sistema.deshacer_ultima_accion()
        print(mensaje)
    elif opcion == "8":
        sentido = leer_entero("1. Adelante (inicio a fin) | 2. Atrás (fin a inicio): ", 1, 2)
        if sentido == 1:
            sistema.historial_atendidos.recorrer_adelante()
        else:
            sistema.historial_atendidos.recorrer_atras()
        print(f"Total atendidos en jornada: {sistema.historial_atendidos.contar_atendidos()}")
    elif opcion == "9":
        area = seleccionar_area()
        sistema.mostrar_ruta_area(area)
    elif opcion == "10":
        if not sistema.no_atendidos:
            print("\nNo hay pacientes retirados (no atendidos).")
        else:
            print("\n--- PACIENTES NO ATENDIDOS ---")
            for p in sistema.no_atendidos:
                print(f"{p} | Salida: {p.hora_salida or '-'}")
            print(f"Total no atendidos: {len(sistema.no_atendidos)}")
    elif opcion == "11":
        sistema.abb_expedientes.inorden()
    elif opcion == "12":
        apellido = leer_texto_no_vacio("Apellido a buscar: ")
        coincidencias = sistema.buscar_por_apellido_secuencial(apellido)
        if not coincidencias:
            print("No se encontraron pacientes con ese apellido.")
        else:
            for p in coincidencias:
                salida = f" | Salida: {p.hora_salida}" if p.hora_salida else ""
                print(f"{p}{salida}")
    elif opcion == "13":
        comparar_tiempos_busqueda()
    elif opcion == "0":
        liberados = sistema.limpiar_estructuras()
        print(
            "\nLiberando memoria de estructuras antes de cerrar: "
            f"Colas={liberados['colas']} nodos, "
            f"Lista doble={liberados['lista_doble']} nodos, "
            f"Pila={liberados['pila']} nodos, "
            f"ABB={liberados['abb']} nodos."
        )
        print("Saliendo de MediTurno...")
        return False
    else:
        print("Opción no válida. Intente nuevamente.")
    return True


def main():
    sistema = SistemaMediTurno()
    sistema.precargar_datos()
    activo = True
    while activo:
        mostrar_menu()
        opcion = input("Seleccione una opción: ").strip()
        activo = ejecutar_opcion(opcion, sistema)


if __name__ == "__main__":
    main()