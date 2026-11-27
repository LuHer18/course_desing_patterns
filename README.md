# Description

The following is a simple implementation of a REST API with poor coding practices and no software design. Try to improve this code by applying everything you've learned about software design patterns, clean code, and SOLID principles.

# How to Run

1. **Download Python** from [Python Official Website](https://www.python.org/downloads/).

2. **Install Python** and set up the environment variable.

3. **Open Git Bash.** I recommend using Git Bash for the following steps.

4. **Clone this repository** or unzip the folder and go to the folder

5. **Create a virtual environment** using the following command:
   ```
   python -m venv venv
   ```

6. **Activate the virtual environment** with this command:
   ```
   source venv/bin/activate
   ```

7. **Install Flask** by running:
   ```
   pip install Flask
   ```

8. **Install Flask-RESTful** with the following command:
   ```
   pip install flask_restful
   ```

9. **Download Insomnia** from [Insomnia Website](https://insomnia.rest/download) or Postman


10. **Run** the Flask app with this command:
    ```
    python app.py
    ```

11. **Use Insomnia** or Postman to make requests to the URL provided by the Python app.

Certainly, here are the improved and corrected steps for your API endpoints:

## Demo authentication

`POST /auth` expects a JSON body with `username` and `password`. Send the returned
`token` as the raw `Authorization` header value on protected requests (no `Bearer`
prefix). Issuance and validation both use `DEMO_AUTH_TOKEN` in
`utils/auth_config.py` so they cannot drift independently. The fixed token is
for this exercise only; it is not safe for production authentication.

All methods on products, categories, and favorites use `require_demo_token`.
A missing token returns `401` with `Unauthorized access token not found`; an
invalid token returns `401` with `Unauthorized invalid token`. `POST /auth`
issues the token and does not require one.

Run the regression tests from the repository root with the virtual environment
active. They cover demo authentication and verify that a successful
`POST` to `/products`, `/favorites`, or `/categories` persists exactly one
record:

```bash
python -B -m unittest discover -s tests -v
```

## Product repository

`ProductRepository` owns listing, lookup, category filtering, and creation.
`ProductsResource` validates HTTP input and chooses HTTP responses. The
repository assigns the existing sequential ID and uses the same JSON store;
the API response and file format are unchanged.

## Category repository

`CategoryRepository` owns category lookup, exact-name checks, creation, and
deletion through the existing JSON store. The HTTP resource keeps validation
and response messages, including `400` for duplicates and `404` for missing
categories.

## Favorite repository

`FavoriteRepository` owns listing, creation, and deletion by user and product
ID through the existing favorites store. The HTTP resource keeps authorization,
request validation, and response messages. The JSON stores keep their existing
formats.

# Endpoints

1. **Login**: Returns a fake token for authentication.
    - **Method**: POST
    - **Path**: /auth

2. **Products**:

   - **Get Products**
     ```
     {
         "method": "GET",
         "path": "/products",
         "authToken": "required"
     }
     ```

   - **Get Product**
     ```
     {
         "method": "GET",
         "path": "/products/productId",
         "authToken": "required"
     }
     ```

   - **Get Products by Category**
     ```
     {
         "method": "GET",
         "path": "/products?category=categoryName",
         "authToken": "required"
     }
     ```

   - **Create Product**
     Requires the demo token. Missing or invalid tokens return `401` without saving a product.
     ```
     {
         "method": "POST",
         "path": "/products",
         "body": {
             "name": "nameProduct",
             "category": "categoryProduct",
             "price": 9
         }
     }
     ```

3. **Categories**

   - **Get Categories**
     ```
     {
         "method": "GET",
         "path": "/categories",
         "authToken": "required"
     }
     ```

   - **Create Category**
     An existing exact category name returns `400` (`Category already exists`).
     ```
     {
         "method": "POST",
         "path": "/categories",
         "authToken": "required",
         "body": {
             "name": "nameProduct"
         }
     }
     ```

   - **Delete Category**
     ```
     {
         "method": "DELETE",
         "path": "/categories",
         "authToken": "required",
         "body": {
             "name": "nameProduct"
         }
     }
     ```

4. **Favorites**

   - **Delete Favorite**
     `DELETE /favorites` requires the demo token in the `Authorization` header
     and integer `user_id` and `product_id` parameters (for example, send
     `{"user_id": 7, "product_id": 1}` as JSON). It removes all entries matching
     both IDs and returns `200` with `{"message": "Product removed from favorites"}`,
     even when no entry matches or the store is missing. In those cases it leaves
     the store unchanged. A null ID returns `400` without changing the store.
