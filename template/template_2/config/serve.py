from waitress import serve

from config.wsgi import application


if __name__ == '__main__':
    serve(
        application,
        host='127.0.0.1',
        port=8002,
        trusted_proxy='127.0.0.1',
        trusted_proxy_headers={'x-forwarded-proto'},
    )
