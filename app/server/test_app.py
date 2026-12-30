import os
import tempfile
import unittest

_db = tempfile.NamedTemporaryFile(suffix='.db', delete=False)
_db.close()
os.environ['DATABASE_PATH'] = _db.name

from app import app


class TestGlassAccounting(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        self.client = app.test_client()

    def tearDown(self):
        pass

    def test_health(self):
        response = self.client.get('/api/health')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()['status'], 'ok')

    def test_area_calculation(self):
        response = self.client.post('/api/calculate-area', json={'width_m': 1.5, 'height_m': 2, 'quantity': 2, 'unit_price': 110})
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data['area_m2'], 6.0)
        self.assertEqual(data['line_total'], 660.0)

    def test_create_invoice_updates_total(self):
        response = self.client.post('/api/invoices', json={'number': 'TEST-2001', 'type': 'sale', 'party_name': 'عميل اختبار', 'discount': 10, 'tax': 15, 'paid': 100, 'lines': [{'description': 'زجاج شفاف', 'width_m': 1, 'height_m': 2, 'quantity': 1, 'unit_price': 100}]})
        self.assertEqual(response.status_code, 201)
        data = response.get_json()
        self.assertEqual(data['subtotal'], 200.0)
        self.assertEqual(data['total'], 205.0)
        self.assertEqual(data['paid'], 100.0)
        self.assertEqual(data['balance'], 105.0)


if __name__ == '__main__':
    unittest.main()
