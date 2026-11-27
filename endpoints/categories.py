from flask_restful import Resource, reqparse
from repositories.category_repository import CategoryRepository
from utils.auth_decorators import require_demo_token

class CategoriesResource(Resource):
    def __init__(self):
        self.repository = CategoryRepository()
        self.parser = reqparse.RequestParser()

    @require_demo_token
    def get(self, category_id=None):
        if category_id is not None:
            category = self.repository.find_by_id(category_id)
            if category is not None:
                return category
            else:
                return {'message': 'Category not found'}, 404

        return self.repository.list_all()

    @require_demo_token
    def post(self):
        self.parser.add_argument('name', type=str, required=True, help='Name of the category')
 
        args = self.parser.parse_args()
        print("*****",args)
        new_category_name = args['name']
        if not new_category_name:
            return {'message': 'Category name is required'}, 400

        if self.repository.exists_by_name(new_category_name):
            return {'message': 'Category already exists'}, 400

        self.repository.create(new_category_name)

        return {'message': 'Category added successfully'}, 201

    @require_demo_token
    def delete(self):
        args = self.parser.parse_args()
        self.parser.add_argument('name', type=str, required=True, help='Name of the category')
        args = self.parser.parse_args()
        category_name = args['name']
 
        if not category_name:
            return {'message': 'Category name is required'}, 400

        if not self.repository.delete_by_name(category_name):
            return {'message': 'Category not found'}, 404

        return {'message': 'Category removed successfully'}, 200
