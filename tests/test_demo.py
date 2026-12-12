import unittest
from services.demo import DemoStore


class DemoTests(unittest.TestCase):
    def setUp(self):
        self.db = DemoStore()

    def test_login(self):
        self.assertEqual(self.db.login('admin', 'admin123')['rol'], 'Administrador')
        with self.assertRaises(ValueError):
            self.db.login('admin', 'mala')

    def test_crud(self):
        row = self.db.create('clientes', {'nombre': 'Prueba', 'documento': '999', 'telefono': ''})
        self.assertEqual(self.db.get('clientes', row['id'])['nombre'], 'Prueba')
        self.db.update('clientes', row['id'], {'nombre': 'Nueva'})
        self.assertEqual(self.db.get('clientes', row['id'])['nombre'], 'Nueva')
        self.db.delete('clientes', row['id'])
        self.assertIsNone(self.db.get('clientes', row['id']))

    def test_stock(self):
        self.db.stock_movement(1, 'Entrada', 3, 'Reposición')
        self.assertEqual(self.db.get('productos', 1)['stock'], 39)
        self.db.stock_movement(1, 'Ajuste', 20, 'Conteo')
        self.assertEqual(self.db.get('productos', 1)['stock'], 20)
        with self.assertRaises(ValueError):
            self.db.stock_movement(1, 'Salida', 21, 'Error')

    def test_sale_cash_invoice(self):
        with self.assertRaises(ValueError):
            self.db.register_sale({1: 2}, None, 'Efectivo')
        self.db.open_cash(20000)
        sale = self.db.register_sale({1: 2}, None, 'Efectivo')
        self.assertEqual(sale['total'], 37000)
        self.assertEqual(self.db.get('productos', 1)['stock'], 34)
        self.assertEqual(len(self.db.all('facturas')), 1)
        cash = self.db.close_cash()
        self.assertEqual(cash['monto_final'], 57000)
        with self.assertRaises(ValueError):
            self.db.close_cash()

    def test_insufficient_inventory_preserves_stock(self):
        self.db.open_cash(0)
        before = self.db.get('productos', 1)['stock']
        with self.assertRaises(ValueError):
            self.db.register_sale({1: before + 1}, None, 'Efectivo')
        self.assertEqual(self.db.get('productos', 1)['stock'], before)


if __name__ == '__main__':
    unittest.main()
