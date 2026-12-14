from django.apps import AppConfig


class CoreConfig(AppConfig):
    name = "core"
    verbose_name = "Core infrastructure"

    def ready(self):
        from django.urls import register_converter
        from django.urls.converters import get_converters

        from .converters import ObjectIdConverter

        if "oid" not in get_converters():
            register_converter(ObjectIdConverter, "oid")
