import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from app import app


class ProductQueryTest(unittest.TestCase):
    def test_product_reads_preserve_the_http_contract(self):
        previous_directory = Path.cwd()
        directory = self.enterContext(TemporaryDirectory())
        self.addCleanup(os.chdir, previous_directory)
        os.chdir(directory)
        catalog = b'{"products": [{"id": 1, "name": "Pear", "category": "Food", "price": 2}, {"id": 2, "name": "Mug", "category": "Home", "price": 3}]}'
        database = Path('db.json')
        database.write_bytes(catalog)
        pear = {'id': 1, 'name': 'Pear', 'category': 'Food', 'price': 2}
        mug = {'id': 2, 'name': 'Mug', 'category': 'Home', 'price': 3}

        client = app.test_client()
        login = client.post('/auth', json={'username': 'student', 'password': 'desingp'})
        self.assertEqual(login.status_code, 200)
        headers = {'Authorization': login.get_json()['token']}
        for route, status, body in (
            ('/products', 200, [pear, mug]),
            ('/products/1', 200, pear),
            ('/products/999', 404, {'message': 'Product not found'}),
            ('/products?category=fOoD', 200, [pear]),
            # A category filter takes precedence even on the detail route.
            ('/products/1?category=HOME', 200, [mug]),
        ):
            with self.subTest(route=route):
                response = client.get(route, headers=headers)
                self.assertEqual((response.status_code, response.get_json()), (status, body))
        self.assertEqual(database.read_bytes(), catalog)
