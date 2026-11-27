from flask_restful import Resource, reqparse
from flask import request
from repositories.product_repository import ProductRepository
from utils.auth_decorators import require_demo_token

class ProductsResource(Resource):
    def __init__(self):
        self.repository = ProductRepository()

    @require_demo_token(missing_token_message='Unauthorized acces token not found')
    def get(self, product_id=None):
        category_filter = request.args.get('category')

        # Keep the existing precedence when both the route ID and filter are supplied.
        if category_filter:
            return self.repository.list_by_category(category_filter)

        if product_id is not None:
            product = self.repository.find_by_id(product_id)
            if product is None:
                return {'message': 'Product not found'}, 404
            return product

        return self.repository.list_all()

    @require_demo_token(missing_token_message='Unauthorized acces token not found')
    def post(self):
        parser = reqparse.RequestParser()
        parser.add_argument('name', type=str, required=True, help='Name of the product')
        parser.add_argument('category', type=str, required=True, help='Category of the product')
        parser.add_argument('price', type=float, required=True, help='Price of the product')

        args = parser.parse_args()
        new_product = self.repository.create(args['name'], args['category'], args['price'])
        return {'mensaje': 'Product added', 'product': new_product}, 201


