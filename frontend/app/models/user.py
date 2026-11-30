ROLE_ADMIN = "admin"
ROLE_USER = "user"
class User:
    def __init__(self,first=None,last=None,username=None,email=None,password=None,role=None,department=None):
        self.first = first
        self.last = last
        self.full_name = f"{first} {last}"
        self.username =  username or "unknown"
        self.password = password or None
        self.email = email or "unknown"
        self.role = role or "user"
        self.department = department or "na"