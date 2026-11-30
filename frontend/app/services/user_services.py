from ..models.abstracts.reposetory import Repository
from ..models.user import User, ROLE_ADMIN, ROLE_USER


class UserService(Repository):

    # Seed data. Usernames should match your login usernames.
    _users = [
        User(1, "admin", "Admin User", ROLE_ADMIN),
        User(2, "john", "John Smith", ROLE_USER),
        User(3, "sara", "Sara Ali", ROLE_USER),
        User(4, "ahmed", "Ahmed Khan", ROLE_USER),
    ]
    _next_id = 5

    def get(self, filters: dict = None):
        filters = filters or {}
        result = list(self._users)

        if "id" in filters:
            result = [u for u in result if u.id == filters["id"]]

        if "username" in filters:
            name = filters["username"].lower()
            result = [u for u in result if u.username.lower() == name]

        if filters.get("role"):
            result = [u for u in result if u.role == filters["role"]]

        search = (filters.get("search") or "").strip().lower()
        if search:
            result = [
                u for u in result
                if search in u.full_name.lower()
                or search in u.username.lower()
            ]

        return result

    def create(self, data: dict):
        user = User(
            id=UserService._next_id,
            username=data["username"],
            full_name=data["full_name"],
            role=data.get("role", ROLE_USER),
        )
        UserService._users.append(user)
        UserService._next_id += 1
        return user

    def update(self, id, data: dict):
        for user in self._users:
            if user.id == id:
                for key, value in data.items():
                    if hasattr(user, key) and key != "id":
                        setattr(user, key, value)
                return user
        return None

    def delete(self, id):
        for user in self._users:
            if user.id == id:
                UserService._users.remove(user)
                return True
        return False