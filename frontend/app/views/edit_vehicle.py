from datetime import datetime

import customtkinter as ctk

from app.services.vehicle_services import VehicleService


class EditVehicle(ctk.CTkScrollableFrame):

    MIN_YEAR = 1980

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

    HOVER_COLOR = ("gray85", "gray28")

    def __init__(self, parent, vehicle_service=None, **kwargs):
        super().__init__(parent, fg_color="transparent")

        self.vehicle_service = vehicle_service or VehicleService()
        self.selected_id = None

        self.grid_columnconfigure(0, weight=1)

        self._create_header()
        self._create_search_section()

        self.form_section = ctk.CTkFrame(self)

        self.refresh()

    # ---------- shared layout ----------

    def _create_header(self):

        self.title_label = ctk.CTkLabel(
            self,
            text="Edit Vehicle",
            font=("Arial", 28, "bold")
        )
        self.title_label.grid(
            row=0, column=0, sticky="w", padx=20, pady=(20, 5)
        )

        self.message_label = ctk.CTkLabel(self, text="", anchor="w")
        self.message_label.grid(
            row=1, column=0, sticky="w", padx=20, pady=(0, 5)
        )

    def _show_message(self, text, error=False):

        self.message_label.configure(
            text=text,
            text_color="#e74c3c" if error else "#2ecc71"
        )

    # ---------- search view ----------

    def _create_search_section(self):

        self.search_section = ctk.CTkFrame(self, fg_color="transparent")
        self.search_section.grid(row=2, column=0, sticky="ew")
        self.search_section.grid_columnconfigure(0, weight=1)

        bar = ctk.CTkFrame(self.search_section, fg_color="transparent")
        bar.grid(row=0, column=0, sticky="ew", padx=20, pady=(0, 10))
        bar.grid_columnconfigure(0, weight=1)

        self.search_var = ctk.StringVar()
        self.search_var.trace_add("write", lambda *_: self.refresh())

        self.search_entry = ctk.CTkEntry(
            bar,
            textvariable=self.search_var,
            placeholder_text="Search plate, make, model or year, then click a vehicle to edit..."
        )
        self.search_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))

        self.status_filter = ctk.CTkOptionMenu(
            bar,
            values=["All"] + VehicleService.STATUSES,
            width=140,
            command=lambda _: self.refresh()
        )
        self.status_filter.grid(row=0, column=1)

        table = ctk.CTkFrame(self.search_section)
        table.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 20))
        table.grid_columnconfigure(0, weight=1)

        header = ctk.CTkFrame(
            table, corner_radius=0, fg_color=("gray80", "gray25")
        )
        header.grid(row=0, column=0, sticky="ew")
        self._configure_columns(header)

        for col, (title, _) in enumerate(self.COLUMNS):
            ctk.CTkLabel(
                header,
                text=title,
                font=("Arial", 13, "bold"),
                anchor="w"
            ).grid(row=0, column=col, sticky="ew", padx=10, pady=8)

        self.rows_frame = ctk.CTkFrame(table, fg_color="transparent")
        self.rows_frame.grid(row=1, column=0, sticky="ew")
        self.rows_frame.grid_columnconfigure(0, weight=1)

    def _configure_columns(self, frame):
        for col, (_, weight) in enumerate(self.COLUMNS):
            frame.grid_columnconfigure(col, weight=weight, uniform="cols")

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

        base_color = ("gray95", "gray17") if index % 2 == 0 else "transparent"

        row = ctk.CTkFrame(
            self.rows_frame, corner_radius=0, fg_color=base_color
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

        self._make_clickable(row, base_color, vehicle.id)

    def _make_clickable(self, row, base_color, vehicle_id):

        def bind_all(widget):
            widget.bind("<Button-1>", lambda e: self._select_vehicle(vehicle_id))
            widget.bind("<Enter>", lambda e: row.configure(fg_color=self.HOVER_COLOR))
            widget.bind("<Leave>", lambda e: self._on_row_leave(row, base_color))
            for child in widget.winfo_children():
                bind_all(child)

        bind_all(row)

    def _on_row_leave(self, row, base_color):
        """Only reset the color when the pointer has really left the row."""

        try:
            x, y = row.winfo_pointerxy()
            widget = row.winfo_containing(x, y)
        except Exception:
            widget = None

        if widget is None or not str(widget).startswith(str(row)):
            row.configure(fg_color=base_color)

    # ---------- edit view ----------

    def _select_vehicle(self, vehicle_id):

        matches = self.vehicle_service.get({"id": vehicle_id})

        if not matches:
            self._show_message("That vehicle no longer exists.", error=True)
            self.refresh()
            return

        self.selected_id = vehicle_id
        self._show_form(matches[0])

    def _show_form(self, vehicle):

        self.search_section.grid_remove()
        self._show_message("")
        self.title_label.configure(text=f"Edit Vehicle  ·  {vehicle.plate_number}")

        for child in self.form_section.winfo_children():
            child.destroy()

        self.form_section.grid(
            row=2, column=0, sticky="nw", padx=20, pady=10
        )

        card = self.form_section
        card.grid_columnconfigure(0, weight=1)

        self.plate_entry = self._add_field(card, 0, "Plate number", vehicle.plate_number)
        self.make_entry = self._add_field(card, 1, "Make", vehicle.make)
        self.model_entry = self._add_field(card, 2, "Model", vehicle.model)
        self.year_entry = self._add_field(card, 3, "Year", str(vehicle.year))

        ctk.CTkLabel(card, text="Status", anchor="w").grid(
            row=8, column=0, sticky="w", padx=30, pady=(10, 2)
        )

        self.status_menu = ctk.CTkOptionMenu(
            card, values=VehicleService.STATUSES, width=320
        )
        self.status_menu.set(vehicle.status)
        self.status_menu.grid(row=9, column=0, sticky="w", padx=30)

        buttons = ctk.CTkFrame(card, fg_color="transparent")
        buttons.grid(row=10, column=0, sticky="w", padx=30, pady=(25, 30))

        ctk.CTkButton(
            buttons,
            text="Save Changes",
            width=150,
            command=self._handle_save
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            buttons,
            text="Back to search",
            width=130,
            fg_color="transparent",
            border_width=1,
            text_color=("gray10", "gray90"),
            command=self._back_to_search
        ).pack(side="left")

    def _add_field(self, parent, index, label, value):

        row = index * 2

        ctk.CTkLabel(parent, text=label, anchor="w").grid(
            row=row, column=0, sticky="w",
            padx=30, pady=(20 if index == 0 else 10, 2)
        )

        entry = ctk.CTkEntry(parent, width=320)
        entry.insert(0, value)
        entry.grid(row=row + 1, column=0, sticky="w", padx=30)

        return entry

    def _back_to_search(self):

        self.selected_id = None
        self.form_section.grid_remove()
        self.title_label.configure(text="Edit Vehicle")
        self.search_section.grid(row=2, column=0, sticky="ew")
        self.refresh()
        self.search_entry.focus()

    # ---------- saving ----------

    def _handle_save(self):

        plate = self.plate_entry.get().strip().upper()
        make = self.make_entry.get().strip()
        model = self.model_entry.get().strip()
        year_text = self.year_entry.get().strip()

        if not all([plate, make, model, year_text]):
            self._show_message("All fields are required.", error=True)
            return

        if not year_text.isdigit():
            self._show_message("Year must be a number.", error=True)
            return

        year = int(year_text)
        max_year = datetime.now().year + 1

        if not self.MIN_YEAR <= year <= max_year:
            self._show_message(
                f"Year must be between {self.MIN_YEAR} and {max_year}.",
                error=True
            )
            return

        if self._plate_taken(plate):
            self._show_message(
                f"Another vehicle already uses plate {plate}.",
                error=True
            )
            return

        try:
            updated = self.vehicle_service.update(self.selected_id, {
                "plate_number": plate,
                "make": make,
                "model": model,
                "year": year,
                "status": self.status_menu.get()
            })
        except Exception as error:
            self._show_message(f"Could not save changes: {error}", error=True)
            return

        if updated is None:
            self._show_message("That vehicle no longer exists.", error=True)
            return

        self._back_to_search()
        self._show_message(f"Vehicle {plate} updated successfully.")

    def _plate_taken(self, plate):

        matches = self.vehicle_service.get({"search": plate})

        return any(
            vehicle.plate_number.upper() == plate
            and vehicle.id != self.selected_id
            for vehicle in matches
        )