class ObjectIdConverter:
    """URL converter for MongoDB ObjectIds (24 hex characters)."""

    regex = "[0-9a-fA-F]{24}"

    def to_python(self, value: str) -> str:
        return value

    def to_url(self, value) -> str:
        return str(value)
