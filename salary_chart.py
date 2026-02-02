import pymysql
import matplotlib.pyplot as plt
import numpy as np

class SalaryVisualizer:
    def __init__(self, host='localhost', user='root', port=3306, password='12345', db='banco'):
        self.config = {
            'host': host,
            'user': user,
            'port': port,
            'password': password,
            'db': db,
            'charset': 'utf8'
        }
        self.connection = None

    def connect(self):
        try:
            self.connection = pymysql.connect(**self.config)
            print("Successfully connected to the database.")
            return True
        except pymysql.MySQLError as e:
            print(f"Error connecting to MySQL: {e}")
            self.connection = None
            return False

    def fetch_data(self):
        if not self.connection:
            print("No connection available. Returning mock data.")
            return [
                (1, 'Alice', 'Smith', 30, 5000.0),
                (2, 'Bob', 'Johnson', 25, 4500.0),
                (3, 'Charlie', 'Brown', 35, 6000.0),
                (4, 'David', 'Williams', 28, 5200.0),
                (5, 'Eve', 'Jones', 32, 4800.0)
            ]

        try:
            with self.connection.cursor() as cursor:
                sql = 'SELECT * FROM cliente'
                cursor.execute(sql)
                return cursor.fetchall()
        except pymysql.MySQLError as e:
            print(f"Error fetching data: {e}")
            return []

    def calculate_total(self, data):
        """Calculates total salary for the first 5 clients (liquido logic)."""
        if not data:
            return 0, np.array([])

        saldos = [row[4] for row in data]
        arr = np.array(saldos)

        # User's logic summed the first 5 elements
        limit = min(len(arr), 5)
        total = np.sum(arr[:limit])
        print(f"Total (first {limit} clients): {total}")
        return total, arr

    def plot_data(self, data, arr):
        """Generates a bar chart and a line plot of the salary data."""
        if not data:
            print("No data to plot.")
            return

        nombres = [row[1] for row in data]
        saldos = [row[4] for row in data]

        # Create subplots to show both bar chart and line plot
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 10))

        # Bar chart (as per original code and memory)
        ax1.bar(nombres, saldos, color='green')
        ax1.set_title('Saldo de Clientes (Bar Chart)')
        # Omit xlabel and ylabel as per user preference
        ax1.tick_params(axis='x', rotation=45)

        # Line plot (satisfying "graficar una funcion (el valor de arr)")
        ax2.plot(arr, marker='o', linestyle='-', color='blue')
        ax2.set_title('Valor de arr (Line Plot)')
        # Omit xlabel and ylabel as per user preference

        plt.tight_layout()
        plt.savefig('salary_chart.png')
        print("Chart saved as salary_chart.png")

if __name__ == "__main__":
    visualizer = SalaryVisualizer()
    visualizer.connect()
    data = visualizer.fetch_data()
    total, arr = visualizer.calculate_total(data)
    visualizer.plot_data(data, arr)
