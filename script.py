import pymysql
import sys

def conectar():
    try:
        conexion = pymysql.connect(
            host='localhost',
            user='root',
            password='12345',
            database='notas',
            charset='utf8mb4'
        )
        print("Conexión exitosa a la base de datos 'notas'")
        return conexion
    except Exception as e:
        print("Error al conectar:", e)
        sys.exit()


def insertar_estudiante(conexion):
    nombre = input("Ingrese el nombre del estudiante: ").strip()
    apellido = input("Ingrese el apellido del estudiante: ").strip()

    if not nombre or not apellido:
        print("El nombre y apellido son obligatorios.")
        return None

    try:
        with conexion.cursor() as cursor:
            sql = """
            INSERT INTO ESTUDIANTE
            (Nombre_Estudiante, Apellido_Estudiante)
            VALUES (%s, %s)
            """
            cursor.execute(sql, (nombre, apellido))
            conexion.commit()
            id_nuevo = cursor.lastrowid
            print(f"Estudiante registrado correctamente (ID: {id_nuevo})")
            return id_nuevo
    except Exception as e:
        print("Error al insertar estudiante:", e)
        return None


def insertar_notas(conexion, id_estudiante):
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
        with conexion.cursor() as cursor:
            sql = """
            INSERT INTO Notas
            (id_Estudiante, Nota1_Estudiante, Nota2_Estudiante, Nota3_Estudiante)
            VALUES (%s, %s, %s, %s)
            """
            cursor.execute(sql, (id_estudiante, nota1, nota2, nota3))
            conexion.commit()
            print("Notas registradas correctamente.")
    except Exception as e:
        print("Error al registrar notas:", e)


def evaluar_aprobado(conexion, id_estudiante):
    if id_estudiante is None:
        print("No hay estudiante seleccionado.")
        return

    try:
        with conexion.cursor() as cursor:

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

            if n1 >= 6 and n2 >= 6 and n3 >= 6:
                estado = "APROBADO"
            else:
                estado = "REPROBADO"


            cursor.execute("""
                REPLACE INTO Aprobado
                (id_Aprobado_Estudiantes, Aprobado_Estudiante)
                VALUES (%s, %s)
            """, (id_estudiante, estado))

            conexion.commit()
            print(f"Evaluación realizada: {estado}")

    except Exception as e:
        print("Error al evaluar:", e)


def mostrar_estudiantes(conexion):
    try:
        with conexion.cursor() as cursor:
            cursor.execute("""
                SELECT
                    e.id_ESTUDIANTE,
                    e.Nombre_Estudiante,
                    e.Apellido_Estudiante,
                    n.Nota1_Estudiante,
                    n.Nota2_Estudiante,
                    n.Nota3_Estudiante,
                    a.Aprobado_Estudiante AS Estado
                FROM ESTUDIANTE e
                LEFT JOIN Notas n
                    ON e.id_ESTUDIANTE = n.id_Estudiante
                LEFT JOIN Aprobado a
                    ON e.id_ESTUDIANTE = a.id_Aprobado_Estudiantes
                ORDER BY e.id_ESTUDIANTE DESC
            """)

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
        print("Error al mostrar estudiantes:", e)



if __name__ == "__main__":
    conexion = conectar()

    print("\n=== Registro de estudiante ===")
    id_est = insertar_estudiante(conexion)

    if id_est:
        print("\n=== Registro de notas ===")
        insertar_notas(conexion, id_est)

        print("\n=== Evaluación de aprobación ===")
        evaluar_aprobado(conexion, id_est)

    print("\n=== Mostrar todos los estudiantes ===")
    mostrar_estudiantes(conexion)

    conexion.close()
    print("\nPrograma finalizado.")
