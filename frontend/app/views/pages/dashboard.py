import customtkinter as ctk
from app.services.vehicle_services import VehicleService

class Dashboard(ctk.CTkScrollableFrame):

    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color="transparent")

        self.grid_columnconfigure((0, 1, 2, 3), weight=1, uniform="stats")

        self._create_header()
        self._create_statistics()

    def _create_header(self):

        ctk.CTkLabel(
            self,
            text="Dashboard",
            font=("Arial", 28, "bold")
        ).grid(
            row=0,
            column=0,
            columnspan=4,
            sticky="w",
            padx=20,
            pady=(20, 10)
        )

    def _create_statistics(self):
        vehicleManager = VehicleService()
        totalVehicles = vehicleManager.get()
        assignedVehicles = vehicleManager.get({"status":"Assigned"})
        availableVehicles = vehicleManager.get({"status":"Available"})
        maintenaceDue = vehicleManager.get({"status":"Maintenance"})
        stats = [
            ("Total Vehicles", len(totalVehicles)),
            ("Assigned Vehicles", len(assignedVehicles)),
            ("Available Vehicles", len(availableVehicles)),
            ("Maintenance Due", len(maintenaceDue))
        ]

        for index, (title, value) in enumerate(stats):

            card = ctk.CTkFrame(self, height=120)
            card.grid(row=1, column=index, padx=10, pady=10, sticky="nsew")
            card.grid_propagate(False)
            card.grid_columnconfigure(0, weight=1)

            ctk.CTkLabel(
                card,
                text=title,
                font=("Arial", 14)
            ).grid(row=0, column=0, pady=(20, 5))

            ctk.CTkLabel(
                card,
                text=value,
                font=("Arial", 28, "bold")
            ).grid(row=1, column=0)