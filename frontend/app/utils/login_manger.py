class LoginManager:

    def __init__(self, auth_service):
        self.auth_service = auth_service
        self.user = None

    def login(self, username: str, password: str) -> bool:
        user = self.auth_service.login(username, password)

        if user:
            self.user = user
            return True

        return False

    def logout(self):
        self.user = None

    @property
    def is_authenticated(self) -> bool:
        return self.user is not None

    @property
    def username(self):
        return self.user.username if self.user else None

    @property
    def email(self):
        return self.user.email if self.user else None

    @property
    def department(self):
        return self.user.department if self.user else None

    def get_user(self):
        return self.user

    def require_authentication(self):
        if not self.is_authenticated:
            raise PermissionError("User not authenticated")

    def update_user(self, user):
        self.user = user

    def has_department(self, department: str) -> bool:
        if not self.user:
            return False

        return self.user.department.lower() == department.lower()

    def is_admin(self) -> bool:
        if not self.user:
            return False

        return self.user.username.lower() == "admin"