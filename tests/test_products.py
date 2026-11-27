import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from app import app


class ProductCreationTest(unittest.TestCase):
    def test_one_post_persists_exactly_one_product(self):
        previous_directory = Path.cwd()
        directory = self.enterContext(TemporaryDirectory())
        self.addCleanup(os.chdir, previous_directory)
        os.chdir(directory)
        Path('db.json').write_text('{"products": []}', encoding='utf-8')

        client = app.test_client()
        login = client.post('/auth', json={'username': 'student', 'password': 'desingp'})
        self.assertEqual(login.status_code, 200)
        headers = {'Authorization': login.get_json()['token']}
        before = client.get('/products', headers=headers)
        self.assertEqual(before.status_code, 200)
        self.assertEqual(before.get_json(), [])

        product = {'name': 'Pear', 'category': 'Food', 'price': 2.0}
        created = client.post('/products', json=product, headers=headers)
        self.assertEqual(created.status_code, 201)
        self.assertEqual(created.get_json(), {
            'mensaje': 'Product added',
            'product': {'id': 1, **product},
        })

        # A separate request reloads the catalog from the temporary JSON store.
        after = client.get('/products', headers=headers)
        self.assertEqual(after.status_code, 200)
        self.assertEqual(after.get_json(), [created.get_json()['product']])

    def test_post_rejects_unauthorized_requests_without_persisting(self):
        previous_directory = Path.cwd()
        directory = self.enterContext(TemporaryDirectory())
        self.addCleanup(os.chdir, previous_directory)
        os.chdir(directory)
        database = Path('db.json')
        original = b'{"products": []}\n'
        client = app.test_client()
        product = {'name': 'Pear', 'category': 'Food', 'price': 2.0}

        for headers, message in (
            ({}, 'Unauthorized access token not found'),
            ({'Authorization': 'invalid'}, 'Unauthorized invalid token'),
        ):
            with self.subTest(headers=headers):
                database.write_bytes(original)
                response = client.post('/products', headers=headers, json=product)
                self.assertEqual((response.status_code, response.get_json(), database.read_bytes()), (
                    401, {'message': message}, original,
                ))
