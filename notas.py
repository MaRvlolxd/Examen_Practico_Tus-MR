import pymysql
import sys

class Database:
    def __init__(self, host='localhost', user='root', password='12345', database='notas'):
        self.host = host
        self.user = user
        self.password = password
        self.database = database
        self.connection = None

    def connect(self):
        try:
            self.connection = pymysql.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database,
                charset='utf8mb4'
            )
            return self.connection
        except Exception as e:
            print(f"Error al conectar: {e}")
            return None

    def close(self):
        if self.connection:
            self.connection.close()

class StudentManager:
    def __init__(self, db):
        self.db = db
        self.columns = {}

    def _discover_columns(self):
        """Dynamically discover column names for the ESTUDIANTE table to handle schema variations."""
        if not self.db.connection:
            return

        try:
            with self.db.connection.cursor() as cursor:
                cursor.execute("DESCRIBE ESTUDIANTE")
                rows = cursor.fetchall()
                for row in rows:
                    col_name = row[0]
                    col_lower = col_name.lower()
                    if "nombre" in col_lower:
                        self.columns['nombre'] = col_name
                    elif "apell" in col_lower:
                        self.columns['apellido'] = col_name
                    elif "id" in col_lower:
                        self.columns['id'] = col_name

                # Fallback to standard names if not discovered
                if 'nombre' not in self.columns: self.columns['nombre'] = 'Nombre_Estudiante'
                if 'apellido' not in self.columns: self.columns['apellido'] = 'Apellido_Estudiante'
                if 'id' not in self.columns: self.columns['id'] = 'id_ESTUDIANTE'
        except Exception:
            # Default schema if discovery fails
            self.columns = {
                'nombre': 'Nombre_Estudiante',
                'apellido': 'Apellido_Estudiante',
                'id': 'id_ESTUDIANTE'
            }

    def registrar_estudiante(self):
        if not self.db.connection:
            print("Error: No hay conexión a la base de datos.")
            return None

        if not self.columns:
            self._discover_columns()

        nombre = input("Ingrese el nombre del estudiante: ").strip()
        apellido = input("Ingrese el apellido del estudiante: ").strip()

        if not nombre or not apellido:
            print("El nombre y apellido son obligatorios.")
            return None

        try:
            with self.db.connection.cursor() as cursor:
                sql = f"INSERT INTO ESTUDIANTE ({self.columns['nombre']}, {self.columns['apellido']}) VALUES (%s, %s)"
                cursor.execute(sql, (nombre, apellido))
                self.db.connection.commit()
                id_nuevo = cursor.lastrowid
                print(f"Estudiante registrado correctamente (ID: {id_nuevo})")
                return id_nuevo
        except Exception as e:
            print(f"Error al insertar estudiante: {e}")
            return None

    def registrar_notas(self, id_estudiante):
        if not self.db.connection:
            print("Error: No hay conexión a la base de datos.")
            return

        if id_estudiante is None:
            print("Primero debe registrar un estudiante.")
            return

        try:
            nota1 = float(input("Nota 1: "))
            nota2 = float(input("Nota 2: "))
            nota3 = float(input("Nota 3: "))
        except ValueError:
            print("Las notas deben ser números válidos.")
            return

        try:
            with self.db.connection.cursor() as cursor:
                sql = """
                INSERT INTO Notas
                (id_Estudiante, Nota1_Estudiante, Nota2_Estudiante, Nota3_Estudiante)
                VALUES (%s, %s, %s, %s)
                """
                cursor.execute(sql, (id_estudiante, nota1, nota2, nota3))
                self.db.connection.commit()
                print("Notas registradas correctamente.")
        except Exception as e:
            print(f"Error al registrar notas: {e}")

    def evaluar_aprobado(self, id_estudiante):
        if not self.db.connection:
            print("Error: No hay conexión a la base de datos.")
            return

        if id_estudiante is None:
            print("No hay estudiante seleccionado.")
            return

        try:
            with self.db.connection.cursor() as cursor:
                cursor.execute("""
                    SELECT Nota1_Estudiante, Nota2_Estudiante, Nota3_Estudiante
                    FROM Notas
                    WHERE id_Estudiante = %s
                    ORDER BY id_Notas DESC
                    LIMIT 1
                """, (id_estudiante,))

                fila = cursor.fetchone()

                if fila is None:
                    print("Este estudiante aún no tiene notas registradas.")
                    return

                n1, n2, n3 = fila
                estado = "APROBADO" if (n1 >= 6 and n2 >= 6 and n3 >= 6) else "REPROBADO"

                cursor.execute("""
                    REPLACE INTO Aprobado
                    (id_Aprobado_Estudiantes, Aprobado_Estudiante)
                    VALUES (%s, %s)
                """, (id_estudiante, estado))

                self.db.connection.commit()
                print(f"Evaluación realizada: {estado}")
        except Exception as e:
            print(f"Error al evaluar: {e}")

    def mostrar_estudiantes(self):
        if not self.db.connection:
            print("Error: No hay conexión a la base de datos.")
            return

        if not self.columns:
            self._discover_columns()

        try:
            with self.db.connection.cursor() as cursor:
                sql = f"""
                    SELECT
                        e.{self.columns['id']},
                        e.{self.columns['nombre']},
                        e.{self.columns['apellido']},
                        n.Nota1_Estudiante,
                        n.Nota2_Estudiante,
                        n.Nota3_Estudiante,
                        a.Aprobado_Estudiante AS Estado
                    FROM ESTUDIANTE e
                    LEFT JOIN Notas n ON e.{self.columns['id']} = n.id_Estudiante
                    LEFT JOIN Aprobado a ON e.{self.columns['id']} = a.id_Aprobado_Estudiantes
                    ORDER BY e.{self.columns['id']} DESC
                """
                cursor.execute(sql)
                resultados = cursor.fetchall()

                if not resultados:
                    print("No hay estudiantes registrados.")
                    return

                print("\n" + "="*50)
                print("         LISTADO DE ESTUDIANTES")
                print("="*50)

                for row in resultados:
                    print(f"ID: {row[0]}")
                    print(f"   Nombre: {row[1]} {row[2]}")
                    if row[3] is not None:
                        print(f"   Notas: {row[3]}  |  {row[4]}  |  {row[5]}")
                        print(f"   Estado: {row[6]}")
                    else:
                        print("   Aún sin notas registradas")
                    print("-"*50)
        except Exception as e:
            print(f"Error al mostrar estudiantes: {e}")

if __name__ == "__main__":
    # In a production environment, these should be moved to environment variables
    DB_CONFIG = {
        'host': 'localhost',
        'user': 'root',
        'password': '12345',
        'database': 'notas'
    }

    db = Database(**DB_CONFIG)
    if db.connect():
        print(f"Conexión exitosa a la base de datos '{DB_CONFIG['database']}'")
        manager = StudentManager(db)

        print("\n=== Registro de estudiante ===")
        id_est = manager.registrar_estudiante()

        if id_est:
            print("\n=== Registro de notas ===")
            manager.registrar_notas(id_est)

            print("\n=== Evaluación de aprobación ===")
            manager.evaluar_aprobado(id_est)

        print("\n=== Mostrar todos los estudiantes ===")
        manager.mostrar_estudiantes()

        db.close()
    else:
        sys.exit(1)
    print("\nPrograma finalizado.")
