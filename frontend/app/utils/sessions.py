class Session:
    """Holds the signed-in user for the whole app."""

    _user = None

    @classmethod
    def set_user(cls, user):
        cls._user = user

    @classmethod
    def get_user(cls):
        return cls._user

    @classmethod
    def clear(cls):
        cls._user = None