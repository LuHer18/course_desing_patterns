"""Category operations independent of HTTP request and response handling."""

from utils.database_connection import DatabaseConnection


class CategoryRepository:
    def __init__(self, database=None):
        if database is None:
            database = DatabaseConnection('db.json')
            database.connect()
        self._database = database

    def list_all(self):
        return self._database.get_categories()

    def find_by_id(self, category_id):
        return next((category for category in self.list_all() if category['id'] == category_id), None)

    def exists_by_name(self, name):
        return any(category['name'] == name for category in self.list_all())

    def create(self, name):
        category = {'id': len(self.list_all()) + 1, 'name': name}
        self._database.add_category(category)
        return category

    def delete_by_name(self, name):
        if not self.exists_by_name(name):
            return False
        self._database.remove_category(name)
        return True
