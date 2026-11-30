import customtkinter as ctk

from app.services.vehicle_services import VehicleService


class ListOfVehicles(ctk.CTkScrollableFrame):

    COLUMNS = [
        ("Plate", 2),
        ("Make", 2),
        ("Model", 2),
        ("Year", 1),
        ("Status", 2),
    ]

    STATUS_COLORS = {
        "Available": "#2ecc71",
        "Assigned": "#3498db",
        "Maintenance": "#e67e22",
    }

    def __init__(self, parent, vehicle_service=None, **kwargs):
        super().__init__(parent, fg_color="transparent")

        self.vehicle_service = vehicle_service or VehicleService()

        self.grid_columnconfigure(0, weight=1)

        self._create_header()
        self._create_filters()
        self._create_table()
        self.refresh()

    # ---------- layout ----------

    def _create_header(self):

        ctk.CTkLabel(
            self,
            text="Vehicles",
            font=("Arial", 28, "bold")
        ).grid(row=0, column=0, sticky="w", padx=20, pady=(20, 10))

    def _create_filters(self):

        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 10))
        bar.grid_columnconfigure(0, weight=1)

        self.search_var = ctk.StringVar()
        self.search_var.trace_add("write", lambda *_: self.refresh())

        ctk.CTkEntry(
            bar,
            textvariable=self.search_var,
            placeholder_text="Search plate, make, model or year..."
        ).grid(row=0, column=0, sticky="ew", padx=(0, 10))

        self.status_filter = ctk.CTkOptionMenu(
            bar,
            values=["All"] + VehicleService.STATUSES,
            width=140,
            command=lambda _: self.refresh()
        )
        self.status_filter.grid(row=0, column=1)

    def _create_table(self):

        self.table = ctk.CTkFrame(self)
        self.table.grid(row=2, column=0, sticky="nsew", padx=20, pady=(0, 20))
        self.table.grid_columnconfigure(0, weight=1)

        header = ctk.CTkFrame(self.table, corner_radius=0, fg_color=("gray80", "gray25"))
        header.grid(row=0, column=0, sticky="ew")
        self._configure_columns(header)

        for col, (title, _) in enumerate(self.COLUMNS):
            ctk.CTkLabel(
                header,
                text=title,
                font=("Arial", 13, "bold"),
                anchor="w"
            ).grid(row=0, column=col, sticky="ew", padx=10, pady=8)

        self.rows_frame = ctk.CTkFrame(self.table, fg_color="transparent")
        self.rows_frame.grid(row=1, column=0, sticky="ew")
        self.rows_frame.grid_columnconfigure(0, weight=1)

    def _configure_columns(self, frame):
        for col, (_, weight) in enumerate(self.COLUMNS):
            frame.grid_columnconfigure(col, weight=weight, uniform="cols")

    # ---------- data ----------

    def refresh(self):

        for child in self.rows_frame.winfo_children():
            child.destroy()

        vehicles = self.vehicle_service.get({
            "search": self.search_var.get(),
            "status": self.status_filter.get()
        })

        if not vehicles:
            ctk.CTkLabel(
                self.rows_frame,
                text="No vehicles found.",
                text_color="gray"
            ).grid(row=0, column=0, pady=30)
            return

        for index, vehicle in enumerate(vehicles):
            self._create_row(index, vehicle)

    def _create_row(self, index, vehicle):

        row = ctk.CTkFrame(
            self.rows_frame,
            corner_radius=0,
            fg_color=("gray95", "gray17") if index % 2 == 0 else "transparent"
        )
        row.grid(row=index, column=0, sticky="ew")
        self._configure_columns(row)

        values = [
            vehicle.plate_number,
            vehicle.make,
            vehicle.model,
            str(vehicle.year),
        ]

        for col, value in enumerate(values):
            ctk.CTkLabel(row, text=value, anchor="w").grid(
                row=0, column=col, sticky="ew", padx=10, pady=8
            )

        ctk.CTkLabel(
            row,
            text=f"● {vehicle.status}",
            text_color=self.STATUS_COLORS.get(vehicle.status, "gray"),
            anchor="w"
        ).grid(row=0, column=len(values), sticky="ew", padx=10, pady=8)