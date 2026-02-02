import unittest
from unittest.mock import MagicMock, patch
import os
import numpy as np
from salary_chart import DatabaseManager, SalaryPlotter

class TestSalaryChart(unittest.TestCase):
    @patch('pymysql.connect')
    def test_database_manager_insert(self, mock_connect):
        mock_conn = MagicMock()
        mock_connect.return_value = mock_conn
        mock_cursor = mock_conn.cursor.return_value.__enter__.return_value

        db = DatabaseManager()
        db.insertar('John', 'Doe', 30, 5000.0)

        mock_cursor.execute.assert_called_once()
        mock_conn.commit.assert_called_once()

    @patch('pymysql.connect')
    def test_database_manager_liquido(self, mock_connect):
        mock_conn = MagicMock()
        mock_connect.return_value = mock_conn
        mock_cursor = mock_conn.cursor.return_value.__enter__.return_value
        mock_cursor.fetchall.return_value = [
            (1, 'A', 'B', 20, 1000.0),
            (2, 'C', 'D', 25, 2000.0),
            (3, 'E', 'F', 30, 3000.0)
        ]

        db = DatabaseManager()
        total = db.liquido()

        self.assertEqual(total, 6000.0)

    def test_salary_plotter(self):
        datos = [
            (1, 'John', 'Doe', 30, 5000.0),
            (2, 'Jane', 'Smith', 28, 6000.0)
        ]
        filename = 'test_chart.png'
        if os.path.exists(filename):
            os.remove(filename)

        SalaryPlotter.graficar(datos, filename=filename)

        self.assertTrue(os.path.exists(filename))
        # Keep it for a bit to verify then remove
        if os.path.exists(filename):
            os.remove(filename)

if __name__ == '__main__':
    unittest.main()
