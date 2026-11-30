import customtkinter as ctk

from app.config.settings import (
    APPLICATION_TITLE,
    APPLICATION_DIMENSION,
    Navigation
)
from app.views.edit_vehicle import EditVehicle
from app.views.pages.assign_vehicle import AssignVehicle

from ..views.add_vehicle import AddVehicle
from app.views.pages.login import LoginPage
from app.views.pages.dashboard import Dashboard
from ..views.pages.vehicles import ListOfVehicles

from app.views.components.sidebar import Sidebar

from app.services.auth_services import AuthService
from app.utils.login_manger import LoginManager
from app.utils.navigation_manager import NavigationManager


class MainView(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title(APPLICATION_TITLE)
        self.geometry(APPLICATION_DIMENSION)

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self._configure_services()
        self._configure_layout()
        self._configure_navigation()

    def _configure_services(self):

        self.auth_service = AuthService()

        self.login_manager = LoginManager(
            self.auth_service
        )

    def _configure_layout(self):

        self.layout = ctk.CTkFrame(self)
        self.layout.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        self.layout.grid_rowconfigure(0, weight=1)
        self.layout.grid_columnconfigure(1, weight=1)

        self.content_frame = ctk.CTkFrame(
            self.layout,
            fg_color="transparent"
        )

        self.content_frame.grid(
            row=0,
            column=1,
            sticky="nsew"
        )

    def _configure_navigation(self):

        self.navigation_manager = NavigationManager(
            self.content_frame
        )

        self.navigation_manager.register(
            "login",
            LoginPage
        )

        self.navigation_manager.register(
            Navigation.DASHBOARD,
            Dashboard
        )
        self.navigation_manager.register(
            Navigation.VEHICLES,
            ListOfVehicles
        )
        self.navigation_manager.register(
            Navigation.ADD_VEHICLE,
            AddVehicle
        )
        self.navigation_manager.register(
            Navigation.EDIT_VEHICLE,
            EditVehicle
        )

        self.navigation_manager.register(
            Navigation.ASSIGN_VEHICLE,
            AssignVehicle
        )

        self.navigation_manager.navigate(
            "login",
            login_manager=self.login_manager,
            navigation_manager=self.navigation_manager,
            main_view=self
        )

    def show_sidebar(self):

        if hasattr(self, "sidebar"):
            return

        self.sidebar = Sidebar(
            self.layout,
            self.navigation_manager
        )

        self.sidebar.grid(
            row=0,
            column=0,
            sticky="ns"
        )