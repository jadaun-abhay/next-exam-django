from config.environ import env

ALLOWED_HOSTS = env.list("ALLOWED_HOSTS")

PROD_APPS = ["whitenoise"]

SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
