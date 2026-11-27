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
