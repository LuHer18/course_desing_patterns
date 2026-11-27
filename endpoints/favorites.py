from flask_restful import Resource, reqparse
from flask import request
from repositories.favorite_repository import FavoriteRepository
from utils.auth_config import DEMO_AUTH_TOKEN
from utils.auth_decorators import require_demo_token

def is_valid_token(token):
    return token == DEMO_AUTH_TOKEN


class FavoritesResource(Resource):
    def __init__(self):
        self.repository = FavoriteRepository()

    @require_demo_token(missing_token_message='Unauthorized access token not found')
    def get(self):
        return self.repository.list_all(), 200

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
        new_favorite = self.repository.create(args['user_id'], args['product_id'])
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
        self.repository.delete_by_pair(args['user_id'], args['product_id'])

        return {'message': 'Product removed from favorites'}, 200
