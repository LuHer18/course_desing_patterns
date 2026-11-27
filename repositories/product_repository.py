"""Catalog queries independent of HTTP request and response handling."""


class ProductRepository:
    def __init__(self, database):
        self._database = database

    def list_all(self):
        return self._database.get_products()

    def find_by_id(self, product_id):
        return next((product for product in self.list_all() if product['id'] == product_id), None)

    def list_by_category(self, category):
        category_key = category.lower()
        return [product for product in self.list_all() if product['category'].lower() == category_key]
