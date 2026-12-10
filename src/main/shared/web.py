from flask import current_app
from werkzeug.local import LocalProxy

# The composition root (bootstrap) registers its container in the app; controllers reach it
# through Flask instead of importing bootstrap, so no context depends on bootstrap.
container = LocalProxy(lambda: current_app.extensions["container"])
