"""Django's contrib apps re-declared with MongoDB ObjectId primary keys.

django-mongodb-backend needs every model, including those of admin/auth/
contenttypes, to use ObjectIdAutoField; their migrations live in
``mongo_migrations/`` (see MIGRATION_MODULES in settings).
"""

from django.contrib.admin.apps import AdminConfig
from django.contrib.auth.apps import AuthConfig
from django.contrib.contenttypes.apps import ContentTypesConfig

OBJECT_ID_FIELD = "django_mongodb_backend.fields.ObjectIdAutoField"


class MongoAdminConfig(AdminConfig):
    default_auto_field = OBJECT_ID_FIELD


class MongoAuthConfig(AuthConfig):
    default_auto_field = OBJECT_ID_FIELD


class MongoContentTypesConfig(ContentTypesConfig):
    default_auto_field = OBJECT_ID_FIELD
