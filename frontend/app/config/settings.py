APPLICATION_TITLE = "VMS"
APPLICATION_VERSION = "1.0.0"
APPLICATION_DESCRIPTION = (
    "VMS is a web application for managing vehicle maintenance and service records."
)
APPLICATION_DIMENSION = "800x600"


class Navigation:
    DASHBOARD = "dashboard"
    VEHICLES = "vehicles"
    ADD_VEHICLE = "add_vehicle"
    ASSIGN_VEHICLE = "assign_vehicle"
    EDIT_VEHICLE = "edit_vehicle"


NAVIGATION_ITEMS = [
    {
        "title": "Dashboard",
        "route": Navigation.DASHBOARD,
        "icon": "🏠"
    },
    {
        "title": "Vehicles",
        "route": Navigation.VEHICLES,
        "icon": "🚗"
    },
    {
        "title": "Add Vehicle",
        "route": Navigation.ADD_VEHICLE,
        "icon": "➕"
    },
    {
        "title": "Assign Vehicle",
        "route": Navigation.ASSIGN_VEHICLE,
        "icon": "📋"
    },
    {
        "title": "Edit Vehicle",
        "route": Navigation.EDIT_VEHICLE,
        "icon": "✏️"
    }
]

SIDEBAR_ITEMS = [
    {
        "group": "General",
        "items": [
            {
                "title": "Dashboard",
                "route": "dashboard",
                "icon": "🏠"
            }
        ]
    },
    {
        "group": "Vehicle Management",
        "items": [
            {
                "title": "Vehicles",
                "route": "vehicles",
                "icon": "🚗"
            },
            {
                "title": "Add Vehicle",
                "route": "add_vehicle",
                "icon": "➕"
            },
            {
                "title": "Assign Vehicle",
                "route": "assign_vehicle",
                "icon": "📋"
            },
            {
                "title": "Edit Vehicle",
                "route": "edit_vehicle",
                "icon": "✏️"
            }
        ]
    }
]