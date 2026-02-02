import pymysql
import matplotlib.pyplot as plt
import numpy as np
import sys

class DatabaseManager:
    """Handles MySQL database operations for client data."""
    def __init__(self, host='localhost', user='root', password='12345', db='banco', port=3306):
        self.config = {
            'host': host,
            'user': user,
            'password': password,
            'db': db,
            'port': port,
            'charset': 'utf8'
        }

    def connect(self):
        """Creates and returns a connection to the database."""
        return pymysql.connect(**self.config)

    def desplegar_bases(self):
        """Prints the list of available databases."""
        connection = self.connect()
        try:
            with connection.cursor() as cur:
                cur.execute('SHOW DATABASES;')
                output = cur.fetchall()
                print(output)
        finally:
            connection.close()

    def insertar(self, nombre, apellido, edad, saldo):
        """Inserts a new client record into the database."""
        connection = self.connect()
        try:
            with connection.cursor() as cursor:
                sql = 'INSERT INTO cliente (Nombre_Cliente, Apellido_Cliente, Edad_Cliente, Saldo_Cliente) VALUES (%s, %s, %s, %s)'
                reg = (nombre, apellido, edad, saldo)
                cursor.execute(sql, reg)
                connection.commit()
                print(cursor.rowcount, 'Registro Insertado')
        finally:
            connection.close()

    def desplegar_registros(self):
        """Fetches and prints all client records."""
        connection = self.connect()
        try:
            with connection.cursor() as cursor:
                sql = 'SELECT * FROM cliente'
                cursor.execute(sql)
                result = cursor.fetchall()
                print(result)
                return result
        finally:
            connection.close()

    def liquido(self):
        """Calculates and prints the total balance (saldo) of all clients."""
        connection = self.connect()
        try:
            with connection.cursor() as cursor:
                sql = 'SELECT * FROM cliente'
                cursor.execute(sql)
                rows = cursor.fetchall()
                if not rows:
                    print('Total : 0')
                    return 0
                saldos = [row[4] for row in rows]
                arr = np.array(saldos)
                st = np.sum(arr)
                print('Total : ', st)
                return st
        finally:
            connection.close()

class SalaryPlotter:
    """Handles data visualization for client balances."""
    @staticmethod
    def graficar(datos, filename='salary_chart.png'):
        """Generates a bar chart of client balances and saves it to a file."""
        if not datos:
            print("No data to plot.")
            return

        nombres = [fila[1] for fila in datos]
        saldos = [fila[4] for fila in datos]
        saldos_np = np.array(saldos)

        plt.figure(figsize=(10, 5))
        plt.bar(nombres, saldos_np, color='green')
        plt.title('Saldo de Clientes')

        # Note: Axis labels (xlabel, ylabel) are omitted based on user preference
        # recorded in the project memory.

        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig(filename)
        plt.close()
        print(f"Chart saved to {filename}")

def main():
    """Interactive CLI menu for the database and plotting operations."""
    db = DatabaseManager()
    while True:
        print("\n--- Menu ---")
        print("1. Desplegar bases de datos")
        print("2. Insertar cliente")
        print("3. Desplegar registros")
        print("4. Calcular total (Liquido)")
        print("5. Graficar saldos")
        print("6. Salir")
        opcion = input("Seleccione una opcion: ")

        try:
            if opcion == '1':
                db.desplegar_bases()
            elif opcion == '2':
                nombre = input('Ingrese el nombre del cliente: ')
                apellido = input('Ingrese el apellido del cliente: ')
                edad = input('Ingrese la edad del cliente: ')
                saldo = input('Ingrese el saldo del cliente: ')
                db.insertar(nombre, apellido, edad, saldo)
            elif opcion == '3':
                db.desplegar_registros()
            elif opcion == '4':
                db.liquido()
            elif opcion == '5':
                registros = db.desplegar_registros()
                SalaryPlotter.graficar(registros)
            elif opcion == '6':
                break
            else:
                print("Opcion invalida")
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--interactive":
        main()
    else:
        print("Script loaded. Use --interactive to run the CLI menu.")
