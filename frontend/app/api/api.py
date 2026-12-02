import requests


class ApiClient:
    BASE_URL = "http://127.0.0.1:8000/api/v1/"

    def __init__(self):
        self.token = None

    @property
    def headers(self):
        headers = {
            "Content-Type": "application/json"
        }

        if self.token:
            headers["Authorization"] = f"Token {self.token}"

        return headers

    def post(self, endpoint, data):
        return requests.post(
            f"{self.BASE_URL}/accounts/{endpoint}",
            json=data,
            headers=self.headers
        )

    def get(self, endpoint):
        return requests.get(
            f"{self.BASE_URL}/accounts/{endpoint}",
            headers=self.headers
        )