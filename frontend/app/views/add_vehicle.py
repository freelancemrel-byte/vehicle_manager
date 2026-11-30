from datetime import datetime

import customtkinter as ctk

from app.services.vehicle_services import VehicleService


class AddVehicle(ctk.CTkScrollableFrame):

    MIN_YEAR = 1980

    def __init__(self, parent, vehicle_service=None, **kwargs):
        super().__init__(parent, fg_color="transparent")

        self.vehicle_service = vehicle_service or VehicleService()

        self.grid_columnconfigure(0, weight=1)

        self._create_header()
        self._create_form()

    # ---------- layout ----------

    def _create_header(self):

        ctk.CTkLabel(
            self,
            text="Add Vehicle",
            font=("Arial", 28, "bold")
        ).grid(row=0, column=0, sticky="w", padx=20, pady=(20, 10))

    def _create_form(self):

        card = ctk.CTkFrame(self)
        card.grid(row=1, column=0, sticky="nw", padx=20, pady=10)
        card.grid_columnconfigure(0, weight=1)

        self.plate_entry = self._add_field(
            card, 0, "Plate number", "e.g. ABC-1234"
        )
        self.make_entry = self._add_field(
            card, 1, "Make", "e.g. Toyota"
        )
        self.model_entry = self._add_field(
            card, 2, "Model", "e.g. Hilux"
        )
        self.year_entry = self._add_field(
            card, 3, "Year", f"e.g. {datetime.now().year}"
        )

        ctk.CTkLabel(
            card, text="Status", anchor="w"
        ).grid(row=8, column=0, sticky="w", padx=30, pady=(10, 2))

        self.status_menu = ctk.CTkOptionMenu(
            card,
            values=VehicleService.STATUSES,
            width=320
        )
        self.status_menu.grid(row=9, column=0, sticky="w", padx=30)

        self.message_label = ctk.CTkLabel(card, text="", anchor="w")
        self.message_label.grid(
            row=10, column=0, sticky="w", padx=30, pady=(15, 0)
        )

        buttons = ctk.CTkFrame(card, fg_color="transparent")
        buttons.grid(row=11, column=0, sticky="w", padx=30, pady=(10, 30))

        ctk.CTkButton(
            buttons,
            text="Save Vehicle",
            width=150,
            command=self._handle_save
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            buttons,
            text="Clear",
            width=100,
            fg_color="transparent",
            border_width=1,
            text_color=("gray10", "gray90"),
            command=self._clear_form
        ).pack(side="left")

        self.plate_entry.focus()

    def _add_field(self, parent, index, label, placeholder):
        """Label at row index*2, entry at row index*2 + 1."""

        row = index * 2

        ctk.CTkLabel(
            parent, text=label, anchor="w"
        ).grid(
            row=row, column=0, sticky="w",
            padx=30, pady=(20 if index == 0 else 10, 2)
        )

        entry = ctk.CTkEntry(parent, placeholder_text=placeholder, width=320)
        entry.grid(row=row + 1, column=0, sticky="w", padx=30)

        return entry

    # ---------- actions ----------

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

        if self._plate_exists(plate):
            self._show_message(
                f"A vehicle with plate {plate} already exists.",
                error=True
            )
            return

        try:
            self.vehicle_service.create({
                "plate_number": plate,
                "make": make,
                "model": model,
                "year": year,
                "status": self.status_menu.get()
            })
        except Exception as error:
            self._show_message(f"Could not save vehicle: {error}", error=True)
            return

        self._clear_form()
        self._show_message(f"Vehicle {plate} added successfully.")

    def _plate_exists(self, plate):

        matches = self.vehicle_service.get({"search": plate})

        return any(
            vehicle.plate_number.upper() == plate
            for vehicle in matches
        )

    def _clear_form(self):

        for entry in (
            self.plate_entry,
            self.make_entry,
            self.model_entry,
            self.year_entry
        ):
            entry.delete(0, "end")

        self.status_menu.set(VehicleService.STATUSES[0])
        self.message_label.configure(text="")
        self.plate_entry.focus()

    def _show_message(self, text, error=False):

        self.message_label.configure(
            text=text,
            text_color="#e74c3c" if error else "#2ecc71"
        )