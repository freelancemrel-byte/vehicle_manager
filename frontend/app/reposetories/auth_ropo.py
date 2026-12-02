from api.api import ApiClient


class AuthRepository:

    def __init__(self):
        self.api = ApiClient()

    def login(self, email, password):
        response = self.api.post(
            "login/",
            {
                "email": email,
                "password": password
            }
        )

        return response

    def logout(self):
        response = self.api.post(
            "logout/",
            {}
        )

        return response