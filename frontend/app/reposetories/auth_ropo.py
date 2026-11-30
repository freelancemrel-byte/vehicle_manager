from app.models.user import User
from ..models.abstracts.reposetory import Repository


users = [
    User(
        username="admin",
        email="admin@gmail.com",
        password="admin",
        department="IT"
    )
]


class AuthRepo(Repository):

    def get(self, filters: dict):
        for user in users:
            if all(
                getattr(user, key, None) == value
                for key, value in filters.items()
            ):
                return user

        return None

    def create(self, data: User):
        users.append(data)
        return data

    def update(self, username, data: dict):

        user = self.get({
            "username": username
        })

        if not user:
            return None

        for key, value in data.items():
            setattr(user, key, value)

        return user

    def delete(self, username):

        user = self.get({
            "username": username
        })

        if not user:
            return False

        users.remove(user)
        return True

    def all(self):
        return users