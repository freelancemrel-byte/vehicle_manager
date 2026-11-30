from ..reposetories.auth_ropo import AuthRepo


class AuthService:

    def __init__(self):
        self._repo = AuthRepo()
        self._current_user = None

    @property
    def current_user(self):
        return self._current_user

    @property
    def is_authenticated(self):
        return self._current_user is not None

    def login(self, username: str, password: str):
        """
        Authenticate user and store session.
        """

        user = self._repo.get({
            "username": username,
            "password": password
        })

        if not user:
            return False

        self._current_user = user
        return True

    def logout(self):
        """
        Clear current session.
        """

        self._current_user = None
        return True

    def get_user(self):
        return self._current_user

    def get_username(self):
        if self._current_user:
            return self._current_user.username
        return None

    def get_email(self):
        if self._current_user:
            return self._current_user.email
        return None

    def get_department(self):
        if self._current_user:
            return self._current_user.department
        return None

    def has_role(self, role: str):
        if not self._current_user:
            return False

        return getattr(self._current_user, "role", None) == role

    def require_login(self):
        if not self.is_authenticated:
            raise PermissionError("User not authenticated")

        return True

    def refresh(self):
        """
        Reload user information from repository.
        """

        if not self._current_user:
            return None

        user = self._repo.get(
            {"username": self._current_user.username}
        )

        self._current_user = user
        return user