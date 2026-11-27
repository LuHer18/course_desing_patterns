import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from app import app


class CategoryCreationTest(unittest.TestCase):
    def test_one_post_persists_exactly_one_category(self):
        previous_directory = Path.cwd()
        directory = self.enterContext(TemporaryDirectory())
        self.addCleanup(os.chdir, previous_directory)
        os.chdir(directory)
        Path('db.json').write_text('{"categories": []}', encoding='utf-8')

        client = app.test_client()
        login = client.post('/auth', json={'username': 'student', 'password': 'desingp'})
        self.assertEqual(login.status_code, 200)
        headers = {'Authorization': login.get_json()['token']}

        before = client.get('/categories', headers=headers)
        self.assertEqual((before.status_code, before.get_json()), (200, []))

        created = client.post('/categories', json={'name': 'Pruebas'}, headers=headers)
        self.assertEqual(created.status_code, 201)
        self.assertEqual(created.get_json(), {'message': 'Category added successfully'})

        # A separate request reloads the category list from the temporary store.
        after = client.get('/categories', headers=headers)
        self.assertEqual(after.status_code, 200)
        self.assertEqual(after.get_json(), [{'id': 1, 'name': 'Pruebas'}])

    def test_second_post_with_same_name_is_rejected_without_changes(self):
        previous_directory = Path.cwd()
        directory = self.enterContext(TemporaryDirectory())
        self.addCleanup(os.chdir, previous_directory)
        os.chdir(directory)
        Path('db.json').write_text('{"categories": []}', encoding='utf-8')
        client = app.test_client()
        login = client.post('/auth', json={'username': 'student', 'password': 'desingp'})
        self.assertEqual(login.status_code, 200)
        headers = {'Authorization': login.get_json()['token']}
        payload = {'name': 'Pruebas'}

        first = client.post('/categories', headers=headers, json=payload)
        self.assertEqual((first.status_code, first.get_json()), (201, {'message': 'Category added successfully'}))
        rejected = client.post('/categories', headers=headers, json=payload)
        after = client.get('/categories', headers=headers)
        self.assertEqual((rejected.status_code, rejected.get_json(), after.status_code, after.get_json()), (
            400, {'message': 'Category already exists'}, 200, [{'id': 1, **payload}],
        ))
