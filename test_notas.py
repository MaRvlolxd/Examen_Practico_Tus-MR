import unittest
from unittest.mock import MagicMock, patch
import sys
import io

# Import classes from notas.py
from notas import Database, StudentManager

class TestStudentManager(unittest.TestCase):
    def setUp(self):
        self.mock_db = MagicMock(spec=Database)
        self.mock_db.connection = MagicMock()
        self.manager = StudentManager(self.mock_db)

    @patch('builtins.input', side_effect=['Juan', 'Perez'])
    def test_registrar_estudiante_dynamic_columns(self, mock_input):
        # Mock DESCRIBE ESTUDIANTE to return different column names
        mock_cursor = self.mock_db.connection.cursor.return_value.__enter__.return_value
        # DESCRIBE returns (Field, Type, Null, Key, Default, Extra)
        mock_cursor.fetchall.return_value = [
            ('id_EST', 'int', 'NO', 'PRI', None, ''),
            ('Nombre_Completo', 'varchar(50)', 'YES', '', None, ''),
            ('Apellidos_Estudiante', 'varchar(50)', 'YES', '', None, ''),
        ]

        self.manager.registrar_estudiante()

        # Verify that the SQL used the discovered columns
        #execute is called twice: once for DESCRIBE (in _discover_columns) and once for INSERT
        calls = mock_cursor.execute.call_args_list
        insert_sql = calls[1][0][0]
        self.assertIn('Nombre_Completo', insert_sql)
        self.assertIn('Apellidos_Estudiante', insert_sql)

    @patch('builtins.input', side_effect=['6', '7', '8'])
    def test_registrar_notas(self, mock_input):
        mock_cursor = self.mock_db.connection.cursor.return_value.__enter__.return_value

        self.manager.registrar_notas(1)

        # Verify SQL execution
        mock_cursor.execute.assert_called()
        args = mock_cursor.execute.call_args[0]
        self.assertIn('INSERT INTO Notas', args[0])
        self.assertEqual(args[1], (1, 6.0, 7.0, 8.0))

    def test_evaluar_aprobado(self):
        mock_cursor = self.mock_db.connection.cursor.return_value.__enter__.return_value
        mock_cursor.fetchone.return_value = (7, 8, 9)

        self.manager.evaluar_aprobado(1)

        # Verify APROBADO logic
        # execute is called twice: once for SELECT and once for REPLACE
        calls = mock_cursor.execute.call_args_list
        replace_args = calls[1][0]
        self.assertIn('REPLACE INTO Aprobado', replace_args[0])
        self.assertIn('APROBADO', replace_args[1])

if __name__ == '__main__':
    unittest.main()
