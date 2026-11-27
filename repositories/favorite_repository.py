"""Favorite operations independent of HTTP request and response handling."""

from utils.database_connection import DatabaseConnection


class FavoriteRepository:
    def __init__(self, database=None):
        if database is None:
            database = DatabaseConnection('favorites.json')
            database.connect()
        self._database = database

    def list_all(self):
        return self._database.get_favorites()

    def create(self, user_id, product_id):
        favorite = {'user_id': user_id, 'product_id': product_id}
        self._database.add_favorite(favorite)
        return favorite

    def delete_by_pair(self, user_id, product_id):
        self._database.remove_favorite(user_id, product_id)
