from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import RoleAssignment, User,Role,Department
class UserAdmin(BaseUserAdmin):

    fieldsets = (
        (None, {
            "fields": (
                "email",
                "password",
            )
        }),
        ("Personal Info", {
            "fields": (
                "first_name",
                "last_name",
            )
        }),
        ("Permissions", {
            "fields": (
                "is_active",
                "is_staff",
                "is_superuser",
                "groups",
                "user_permissions",
            )
        }),
    )

    filter_horizontal = (
        "groups",
        "user_permissions",
    )
class UserRoleInline(admin.TabularInline):
    model = RoleAssignment
    extra = 1

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    inlines = [UserRoleInline]
admin.site.register(Role)
admin.site.register(Department)