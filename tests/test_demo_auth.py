import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from app import app


class DemoAuthTest(unittest.TestCase):
    routes = {
        '/products': 'Unauthorized acces token not found',
        '/categories': 'Unauthorized acces token not found',
        '/favorites': 'Unauthorized access token not found',
    }

    def setUp(self):
        self.client = app.test_client()
        previous_directory = Path.cwd()
        directory = self.enterContext(TemporaryDirectory())
        self.addCleanup(os.chdir, previous_directory)
        os.chdir(directory)
        # Isolate both JSON stores so the tests never touch the project data.
        self.stores = {
            Path('db.json'): b'{"products": [], "categories": []}\n',
            Path('favorites.json'): b'{"favorites": []}\n',
        }
        for path, contents in self.stores.items():
            path.write_bytes(contents)

    def assert_stores_unchanged(self):
        for path, contents in self.stores.items():
            self.assertEqual(path.read_bytes(), contents)

    def test_issued_token_is_accepted_by_protected_reads(self):
        login = self.client.post('/auth', json={'username': 'student', 'password': 'desingp'})
        self.assertEqual(login.status_code, 200)
        self.assertEqual(login.get_json(), {'token': 'abcd12345'})
        for route in self.routes:
            with self.subTest(route=route):
                response = self.client.get(route, headers={'Authorization': login.get_json()['token']})
                self.assertEqual(response.get_json(), [])
                self.assertEqual(response.status_code, 200)

    def test_protected_reads_still_reject_missing_or_invalid_tokens(self):
        for route, missing_message in self.routes.items():
            for headers, message in (
                ({}, missing_message),
                ({'Authorization': 'invalid'}, 'Unauthorized invalid token'),
            ):
                with self.subTest(route=route, headers=headers):
                    response = self.client.get(route, headers=headers)
                    self.assertEqual(response.status_code, 401)
                    self.assertEqual(response.get_json(), {'message': message})
                    self.assert_stores_unchanged()

    def test_login_still_rejects_invalid_credentials(self):
        response = self.client.post('/auth', json={'username': 'student', 'password': 'invalid'})
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.get_json(), {'message': 'unauthorized'})
        self.assert_stores_unchanged()
