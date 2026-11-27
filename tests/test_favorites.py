import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from app import app


class FavoriteCreationTest(unittest.TestCase):
    def test_one_post_persists_exactly_one_favorite(self):
        previous_directory = Path.cwd()
        directory = self.enterContext(TemporaryDirectory())
        self.addCleanup(os.chdir, previous_directory)
        os.chdir(directory)
        Path('favorites.json').write_text('{"favorites": []}', encoding='utf-8')

        client = app.test_client()
        login = client.post('/auth', json={'username': 'student', 'password': 'desingp'})
        self.assertEqual(login.status_code, 200)
        headers = {'Authorization': login.get_json()['token']}

        before = client.get('/favorites', headers=headers)
        self.assertEqual((before.status_code, before.get_json()), (200, []))

        favorite = {'user_id': 7, 'product_id': 1}
        created = client.post('/favorites', json=favorite, headers=headers)
        self.assertEqual(created.status_code, 201)
        self.assertEqual(created.get_json(), {
            'message': 'Product added to favorites',
            'favorite': favorite,
        })

        # A new request reads the persisted favorites, not the previous handler's state.
        after = client.get('/favorites', headers=headers)
        self.assertEqual(after.status_code, 200)
        self.assertEqual(after.get_json(), [favorite])


class FavoriteNoOpTest(unittest.TestCase):
    def setUp(self):
        previous_directory = Path.cwd()
        directory = self.enterContext(TemporaryDirectory())
        self.addCleanup(os.chdir, previous_directory)
        os.chdir(directory)
        self.client = app.test_client()
        login = self.client.post('/auth', json={'username': 'student', 'password': 'desingp'})
        self.assertEqual(login.status_code, 200)
        self.headers = {'Authorization': login.get_json()['token']}

    def test_delete_for_an_absent_pair_leaves_existing_store_unchanged(self):
        store = Path('favorites.json')
        original = b'{"favorites": [{"user_id": 7, "product_id": 2}, {"user_id": 8, "product_id": 1}]}\n'
        store.write_bytes(original)

        deleted = self.client.delete('/favorites', json={'user_id': 7, 'product_id': 1}, headers=self.headers)
        self.assertEqual((deleted.status_code, deleted.get_json()), (200, {'message': 'Product removed from favorites'}))
        after = self.client.get('/favorites', headers=self.headers)
        self.assertEqual((after.status_code, after.get_json()), (200, [
            {'user_id': 7, 'product_id': 2}, {'user_id': 8, 'product_id': 1},
        ]))
        self.assertEqual(store.read_bytes(), original)

    def test_missing_store_does_not_change_http_responses_or_create_file(self):
        favorite = {'user_id': 7, 'product_id': 1}
        created = self.client.post('/favorites', json=favorite, headers=self.headers)
        self.assertEqual((created.status_code, created.get_json()), (201, {
            'message': 'Product added to favorites', 'favorite': favorite,
        }))
        deleted = self.client.delete('/favorites', json=favorite, headers=self.headers)
        self.assertEqual((deleted.status_code, deleted.get_json()), (200, {'message': 'Product removed from favorites'}))
        after = self.client.get('/favorites', headers=self.headers)
        self.assertEqual((after.status_code, after.get_json()), (200, []))
        self.assertFalse(Path('favorites.json').exists())
