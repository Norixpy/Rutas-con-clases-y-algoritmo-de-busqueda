from collections import deque
import random

# --------------------------------------------------
# MAPA 
# --------------------------------------------------
class Mapa: #CLASE es un modelo o plantilla para crear objetos
    def __init__(self, filas, columnas): #CONSTRUCTOR INICIALIZA LOS ATRIBUTOS,utiliza self  para acceder a los atributos y metodos
        self.filas = filas #ATRIBUTOS propiedades (datos,como es el objeto) Permite que los métodos accedan a los datos de ese objeto en particular
        self.columnas = columnas 
        self.grid = [[0 for _ in range(columnas)] for _ in range(filas)]

    def obstaculos_random(self, cantidad):
        # Agrega obstáculos aleatorios al mapa
        colocados = 0
        while colocados < cantidad:
            # Genera una posición aleatoria dentro del mapa
            x = random.randint(0, self.filas - 1)
            y = random.randint(0, self.columnas - 1)

            # Solo coloca el obstáculo si la celda está vacía
            if self.grid[x][y] == 0:
                # Elige un tipo de obstáculo (1,2 o 3)
                self.grid[x][y] = random.choice([1, 2, 3])
                colocados += 1

    def agregar_obstaculo(self, x, y, tipo):
        # Agrega manualmente un obstáculo en una posición específica
        if 0 <= x < self.filas and 0 <= y < self.columnas:
            self.grid[x][y] = tipo

    def validar_posicion(self, x, y):
        # Verifica si una posición es válida para moverse
        # Primero controla si está dentro del mapa
        if x < 0 or x >= self.filas or y < 0 or y >= self.columnas:
            return False, "fuera del mapa"

        # Luego controla si la celda está bloqueada por un obstáculo
        if self.grid[x][y] in (1, 2, 3):
            return False, "posición bloqueada"

        # Si pasa las validaciones, la posición es válida
        return True, ""

    def mostrar(self, camino=None, inicio=None, fin=None):
        # Muestra el mapa por pantalla con símbolos
        # camino = lista de coordenadas de la ruta encontrada
        camino_set = set(camino) if camino else set()

        # Imprime encabezado de columnas
        print("   ", end="")
        for j in range(self.columnas):
            print(f"{j:2}", end=" ")
        print()

        # Recorre fila por fila
        for i in range(self.filas):
            print(f"{i:2} ", end="")
            for j in range(self.columnas):
                if (i, j) == inicio:
                    print("🟢", end="  ")   # inicio
                elif (i, j) == fin:
                    print("🔴", end="  ")   # fin
                elif (i, j) in camino_set:
                    print("⭐", end="  ")   # camino
                elif self.grid[i][j] == 0:
                    print("⬜", end="  ")   # libre
                elif self.grid[i][j] == 1:
                    print("🏢", end="  ")   # edificio
                elif self.grid[i][j] == 2:
                    print("🌊", end="  ")   # agua
                elif self.grid[i][j] == 3:
                    print("⛔", end="  ")   # bloqueado
            print()
        print()

    def pedir_posicion(self, nombre):
        # Pide al usuario una posición válida (inicio o fin)
        while True:
            try:
                # Lee dos números separados por espacio
                x, y = map(int, input(f"{nombre} (fila columna): ").split())
                valida, mensaje = self.validar_posicion(x, y)

                if valida:
                    return (x, y)  # devuelve la posición válida
                else:
                    print(f"{nombre} inválido: {mensaje}")
            except ValueError:
                print("Ingresá dos números separados por espacio")

    def agregar_obstaculos_interactivo(self):
        # Permite al usuario agregar obstáculos manualmente
        while input("¿Agregar obstáculos? (s/n): ").lower() == "s":
            x = int(input("Fila: "))
            y = int(input("Columna: "))
            tipo = int(input("Tipo (1=Edificio, 2=Agua, 3=Bloqueado): "))
            self.agregar_obstaculo(x, y, tipo)
            self.mostrar()

    def ejecutar(self):
        # Controla el flujo principal del programa
        self.mostrar()
        self.agregar_obstaculos_interactivo()

        # Pide inicio y fin
        inicio = self.pedir_posicion("Inicio")
        fin = self.pedir_posicion("Fin")

        # Crea el objeto BFS y busca el camino
        busqueda = BFS(self)
        camino = busqueda.buscar(inicio, fin)

        # Muestra el resultado
        if camino:
            print("\nRuta encontrada:")
            self.mostrar(camino, inicio, fin)
        else:
            print("No existe un camino posible.")
            self.mostrar(inicio=inicio, fin=fin)

        # Permite modificar el mapa y recalcular
        while input("¿Modificar mapa y recalcular ruta? (s/n): ").lower() == "s":
            self.agregar_obstaculos_interactivo()
            camino = busqueda.buscar(inicio, fin)
            if camino:
                self.mostrar(camino, inicio, fin)
            else:
                print("No existe un camino posible.")
                self.mostrar(inicio=inicio, fin=fin)


# --------------------------------------------------
# BFS
# --------------------------------------------------
class BFS:
    def __init__(self, mapa):
        # Guarda una referencia al mapa
        self.mapa = mapa
        # Movimientos posibles (abajo, arriba, derecha, izquierda)
        self.movimientos = [(1,0), (-1,0), (0,1), (0,-1)]

    def reconstruir_camino(self, padre, fin):
        # Reconstruye el camino desde el final hasta el inicio
        camino = []
        actual = fin

        # Retrocede usando la matriz padre
        while actual is not None:
            camino.append(actual)
            actual = padre[actual[0]][actual[1]]

        # Invierte la lista para que vaya de inicio a fin
        return camino[::-1]

    def buscar(self, inicio, fin):
        # Implementa el algoritmo Breadth-First Search
        cola = deque([inicio])
        visitado = [[False]*self.mapa.columnas for _ in range(self.mapa.filas)]
        padre = [[None]*self.mapa.columnas for _ in range(self.mapa.filas)]

        # Marca el inicio como visitado
        visitado[inicio[0]][inicio[1]] = True

        while cola:
            x, y = cola.popleft()

            # Si llega al destino, reconstruye el camino
            if (x, y) == fin:
                return self.reconstruir_camino(padre, fin)

            # Explora los vecinos
            for dx, dy in self.movimientos:
                nx, ny = x + dx, y + dy
                valido, _ = self.mapa.validar_posicion(nx, ny)

                if valido and not visitado[nx][ny]:
                    visitado[nx][ny] = True
                    padre[nx][ny] = (x, y)
                    cola.append((nx, ny))

        # Si no se encuentra camino
        return None


# --------------------------------------------------
# MAIN
# --------------------------------------------------
def main():
    print("=== CALCULADORA DE RUTAS ===")
    filas = int(input("Filas del mapa: "))
    columnas = int(input("Columnas del mapa: "))

    mapa = Mapa(filas, columnas)
    mapa.obstaculos_random(int(input("Cantidad de obstáculos aleatorios: ")))
    mapa.ejecutar()

if __name__ == "__main__":
    main()
