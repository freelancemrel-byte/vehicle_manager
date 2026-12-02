from ..reposetories.auth_ropo import AuthRepository


class AuthService:

    def __init__(self):
        self.repo = AuthRepository()
        self.user = None
        self.token = None

    def login(self, email, password):

        response = self.repo.login(
            email=email,
            password=password
        )

        if response.status_code != 200:
            raise Exception(
                response.json().get(
                    "detail",
                    "Login failed"
                )
            )

        data = response.json()

        self.token = data["token"]
        self.user = data["user"]

        self.repo.api.token = self.token

        return self.user

    def logout(self):

        if self.token:
            self.repo.logout()

        self.user = None
        self.token = None
        self.repo.api.token = None

    @property
    def is_authenticated(self):
        return self.token is not None