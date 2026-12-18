# Bookish: a bookstore API

[![tests](https://github.com/Keter-303/library/actions/workflows/tests.yml/badge.svg)](https://github.com/Keter-303/library/actions/workflows/tests.yml)

A REST API for a bookstore catalogue: books, authors and publishers with search, filters and
sorting, and accounts with JWT. Django 5.2, Django REST Framework, Simple JWT.

A learning project. I wrote the models, the first API and the authentication; later I fixed
its errors, added the permissions and the tests with the help of an AI assistant.

## Run

Python 3.10 or newer.

```bash
git clone https://github.com/Keter-303/library.git
cd library
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt

cd library
python manage.py migrate
python ../populate_db.py          # sample books
python manage.py createsuperuser  # staff can change the catalogue
python manage.py runserver
```

Tests: `python manage.py test`.

## API

### Catalogue

Everyone can read, only staff can create, change and delete.

| Endpoint | Methods |
|---|---|
| `/api/books/`, `/api/books/{id}/` | GET, POST, PUT, PATCH, DELETE |
| `/api/authors/`, `/api/authors/{id}/` | GET, POST, PUT, PATCH, DELETE |
| `/api/publishers/`, `/api/publishers/{id}/` | GET, POST, PUT, PATCH, DELETE |
| `/api/reviews/` | GET |

Parameters of `/api/books/`:

| Parameter | Meaning |
|---|---|
| `search` | part of the title or of the author's name |
| `genre`, `publisher` | filters |
| `sort` | `price_asc`, `price_desc`, `popularity`, `genre`; by title otherwise |
| `page` | 20 books per page |

```bash
curl "http://127.0.0.1:8000/api/books/?search=knuth&sort=price_asc"
```

### Accounts

| Endpoint | What it does |
|---|---|
| `POST /auth/register/` | creates a user |
| `POST /auth/token/` | username and password in, access and refresh tokens out |
| `POST /auth/token/refresh/` | a new access token |
| `POST /auth/logout/` | blacklists the refresh token |
| `GET`, `PUT`, `PATCH /auth/profile/` | the signed-in user's own data |

```bash
curl -X POST http://127.0.0.1:8000/auth/token/ \
     -H "Content-Type: application/json" \
     -d '{"username": "reader", "password": "..."}'
curl http://127.0.0.1:8000/auth/profile/ -H "Authorization: Bearer <access token>"
```

## Structure

| App | Contents |
|---|---|
| [`api`](library/api) | catalogue: models, serializers, views, permissions |
| [`accounts`](library/accounts) | registration, sign-in, sign-out, profile |
| [`users`](library/users) | user model with a unique email |
| [`orders`](library/orders) | models of the cart and orders; no endpoints yet |

## Not done yet

- Endpoints for the cart and orders.
- Writing reviews: a review has no author yet.
- A limit on sign-in attempts.

Configuration for production comes from `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=0` and
`DJANGO_ALLOWED_HOSTS`.
