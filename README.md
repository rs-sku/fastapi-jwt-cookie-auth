# Auth app
## About:
This app provides user authentification via jwt tokens pair and cookies with additional safety by storing tokens mapped uuid in redis.
## Usage
- rename `.env.example` into `.env`
- build image `make build`
- up containers `make up`
- visit `http://localhost:8000/docs` to see how it works