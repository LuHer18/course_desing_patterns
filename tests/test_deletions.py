import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from app import app


class DeletionTest(unittest.TestCase):
    def setUp(self):
        previous_directory = Path.cwd()
        directory = self.enterContext(TemporaryDirectory())
        self.addCleanup(os.chdir, previous_directory)
        os.chdir(directory)
        self.client = app.test_client()
        login = self.client.post('/auth', json={'username': 'student', 'password': 'desingp'})
        self.assertEqual(login.status_code, 200)
        self.headers = {'Authorization': login.get_json()['token']}

    def test_favorite_delete_matches_both_ids(self):
        target = {'user_id': 7, 'product_id': 1}
        remaining = [{'user_id': 7, 'product_id': 2}, {'user_id': 8, 'product_id': 1}]
        Path('favorites.json').write_text(json.dumps({'favorites': [target, *remaining]}), encoding='utf-8')
        deleted = self.client.delete('/favorites', json=target, headers=self.headers)
        after = self.client.get('/favorites', headers=self.headers)
        self.assertEqual((deleted.status_code, deleted.get_json(), after.status_code, after.get_json()), (
            200, {'message': 'Product removed from favorites'}, 200, remaining,
        ))

    def test_null_favorite_ids_cannot_delete_records_with_missing_keys(self):
        records = [{'product_id': 1}, {'user_id': 7}]
        store = Path('favorites.json')
        original = json.dumps({'favorites': records, 'metadata': {'keep': True}})
        for key, payload, help_text in (
            ('user_id', {'user_id': None, 'product_id': 1}, 'User ID'),
            ('product_id', {'user_id': 7, 'product_id': None}, 'Product ID'),
        ):
            with self.subTest(key=key):
                store.write_text(original, encoding='utf-8')
                rejected = self.client.delete('/favorites', json=payload, headers=self.headers)
                after = self.client.get('/favorites', headers=self.headers)
                self.assertEqual((rejected.status_code, rejected.get_json(), after.status_code, after.get_json()), (
                    400, {'message': {key: help_text}}, 200, records,
                ))
                self.assertEqual(store.read_text(encoding='utf-8'), original)

    def test_category_delete_removes_only_the_requested_name(self):
        target = {'id': 1, 'name': 'Pruebas'}
        remaining = [{'id': 2, 'name': 'Conservar'}]
        Path('db.json').write_text(json.dumps({'categories': [target, *remaining]}), encoding='utf-8')
        deleted = self.client.delete('/categories', json={'name': target['name']}, headers=self.headers)
        after = self.client.get('/categories', headers=self.headers)
        self.assertEqual((deleted.status_code, deleted.get_json(), after.status_code, after.get_json()), (
            200, {'message': 'Category removed successfully'}, 200, remaining,
        ))
        missing = self.client.delete('/categories', json={'name': target['name']}, headers=self.headers)
        after_missing = self.client.get('/categories', headers=self.headers)
        self.assertEqual((missing.status_code, missing.get_json(), after_missing.status_code, after_missing.get_json()), (
            404, {'message': 'Category not found'}, 200, remaining,
        ))
