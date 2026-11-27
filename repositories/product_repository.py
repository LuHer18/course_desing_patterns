"""Catalog operations independent of HTTP request and response handling."""

from utils.database_connection import DatabaseConnection


class ProductRepository:
    def __init__(self, database=None):
        if database is None:
            database = DatabaseConnection('db.json')
            database.connect()
        self._database = database

    def list_all(self):
        return self._database.get_products()

    def find_by_id(self, product_id):
        return next((product for product in self.list_all() if product['id'] == product_id), None)

    def list_by_category(self, category):
        category_key = category.lower()
        return [product for product in self.list_all() if product['category'].lower() == category_key]

    def create(self, name, category, price):
        product = {
            'id': len(self.list_all()) + 1,
            'name': name,
            'category': category,
            'price': price
        }
        self._database.add_product(product)
        return product
