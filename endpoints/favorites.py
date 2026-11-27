from flask_restful import Resource, reqparse
from repositories.favorite_repository import FavoriteRepository
from utils.auth_decorators import require_demo_token


class FavoritesResource(Resource):
    def __init__(self):
        self.repository = FavoriteRepository()

    @require_demo_token
    def get(self):
        return self.repository.list_all(), 200

    @require_demo_token
    def post(self):
        parser = reqparse.RequestParser()
        parser.add_argument('user_id', type=int, required=True, help='User ID')
        parser.add_argument('product_id', type=int, required=True, help='Product ID')
        args = parser.parse_args()
        new_favorite = self.repository.create(args['user_id'], args['product_id'])
        return {'message': 'Product added to favorites', 'favorite': new_favorite}, 201

    @require_demo_token
    def delete(self):
        parser = reqparse.RequestParser()
        parser.add_argument('user_id', type=int, required=True, nullable=False, help='User ID')
        parser.add_argument('product_id', type=int, required=True, nullable=False, help='Product ID')

        args = parser.parse_args()
        self.repository.delete_by_pair(args['user_id'], args['product_id'])

        return {'message': 'Product removed from favorites'}, 200
