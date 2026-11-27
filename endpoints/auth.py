from flask import Blueprint, request
from flask_restful import Resource, Api
from utils.auth_config import DEMO_AUTH_TOKEN

class AuthenticationResource(Resource):
    def post(self):
        username = request.json.get('username')
        password = request.json.get('password')

        if username == 'student' and password == 'desingp':
            token = DEMO_AUTH_TOKEN
            return {'token': token}, 200
        else:
            return {'message': 'unauthorized'}, 401



