from flask_restful import Resource, reqparse
import json
from flask import request
from utils.auth_config import DEMO_AUTH_TOKEN
from utils.auth_decorators import require_demo_token
from utils.database_connection import DatabaseConnection

def is_valid_token(token):
    return token == DEMO_AUTH_TOKEN


class FavoritesResource(Resource):
    def __init__(self):
        self.db = DatabaseConnection('favorites.json')
        self.db.connect()

    @require_demo_token(missing_token_message='Unauthorized access token not found')
    def get(self):
        return self.db.get_favorites(), 200

    def post(self):
        token = request.headers.get('Authorization')
        parser = reqparse.RequestParser()
        parser.add_argument('user_id', type=int, required=True, help='User ID')
        parser.add_argument('product_id', type=int, required=True, help='Product ID')
        if not token:
            return { 'message': 'Unauthorized acces token not found'}, 401

        if not is_valid_token(token):
           return { 'message': 'Unauthorized invalid token'}, 401


        args = parser.parse_args()
        new_favorite = {
            'user_id': args['user_id'],
            'product_id': args['product_id']
        }

        # Let the database insert and persist the favorite to avoid a duplicate.
        self.db.add_favorite(new_favorite)
        return {'message': 'Product added to favorites', 'favorite': new_favorite}, 201

    def delete(self):
        token = request.headers.get('Authorization')
        if not token:
            return { 'message': 'Unauthorized acces token not found'}, 401

        if not is_valid_token(token):
           return { 'message': 'Unauthorized invalid token'}, 401

        parser = reqparse.RequestParser()
        parser.add_argument('user_id', type=int, required=True, nullable=False, help='User ID')
        parser.add_argument('product_id', type=int, required=True, nullable=False, help='Product ID')

        args = parser.parse_args()
        user_id = args['user_id']
        product_id = args['product_id']

        # Delete only favorites matching both IDs.
        self.db.remove_favorite(user_id, product_id)

        return {'message': 'Product removed from favorites'}, 200
