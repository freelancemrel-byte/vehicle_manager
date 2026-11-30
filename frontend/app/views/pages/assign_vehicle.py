import customtkinter as ctk

from app.models.assingments import PENDING
from app.services.assignment_services import AssignmentService
from app.services.user_services import UserService
from app.services.vehicle_services import VehicleService
from app.utils.sessions import Session
from app.views.components.search_picker import SearchPicker


class AssignVehicle(ctk.CTkScrollableFrame):

    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color="transparent")

        self.vehicle_service = VehicleService()
        self.user_service = UserService()
        self.assignment_service = AssignmentService(self.vehicle_service)
        self.actor = Session.get_user()

        self.grid_columnconfigure(0, weight=1)

        self._create_header()
        self._create_pickers()
        self._create_action_bar()

        if self.is_admin:
            self._create_pending_section()
            self._refresh_pending()

    @property
    def is_admin(self):
        return self.actor is not None and self.actor.is_admin

    # ---------- layout ----------

    def _create_header(self):

        ctk.CTkLabel(
            self,
            text="Assign Vehicle",
            font=("Arial", 28, "bold")
        ).grid(row=0, column=0, sticky="w", padx=20, pady=(20, 5))

        if self.actor is None:
            text, color = "No signed-in user. Please log in again.", "#e74c3c"
        elif self.is_admin:
            text, color = (
                f"Signed in as {self.actor.full_name} (admin). "
                "Assignments are saved immediately.",
                "gray"
            )
        else:
            text, color = (
                f"Signed in as {self.actor.full_name}. "
                "Your assignment will be sent as a request for admin approval.",
                "gray"
            )

        ctk.CTkLabel(
            self, text=text, text_color=color, anchor="w"
        ).grid(row=1, column=0, sticky="w", padx=20, pady=(0, 10))

    def _create_pickers(self):

        frame = ctk.CTkFrame(self, fg_color="transparent")
        frame.grid(row=2, column=0, sticky="ew", padx=10)
        frame.grid_columnconfigure((0, 1), weight=1, uniform="pickers")

        self.user_picker = SearchPicker(
            frame,
            title="1. Select user",
            placeholder="Search by name or username...",
            search_fn=lambda text: self.user_service.get({"search": text}),
            display_fn=lambda u: f"{u.full_name}  ·  @{u.username}",
            on_select=lambda _: self._update_summary()
        )
        self.user_picker.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

        self.vehicle_picker = SearchPicker(
            frame,
            title="2. Select vehicle",
            placeholder="Search plate, make, model or year...",
            search_fn=lambda text: self.vehicle_service.get({
                "search": text,
                "status": "Available"
            }),
            display_fn=lambda v: (
                f"{v.plate_number}  ·  {v.make} {v.model} ({v.year})"
            ),
            on_select=lambda _: self._update_summary()
        )
        self.vehicle_picker.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)

    def _create_action_bar(self):

        bar = ctk.CTkFrame(self)
        bar.grid(row=3, column=0, sticky="ew", padx=20, pady=(10, 10))
        bar.grid_columnconfigure(0, weight=1)

        self.summary_label = ctk.CTkLabel(
            bar, text="", anchor="w", wraplength=600, justify="left"
        )
        self.summary_label.grid(row=0, column=0, sticky="ew", padx=15, pady=(15, 5))

        self.submit_button = ctk.CTkButton(
            bar,
            text="Assign Vehicle" if self.is_admin else "Send Request",
            width=160,
            command=self._handle_submit,
            state="normal" if self.actor else "disabled"
        )
        self.submit_button.grid(row=1, column=0, sticky="w", padx=15, pady=5)

        self.message_label = ctk.CTkLabel(bar, text="", anchor="w")
        self.message_label.grid(row=2, column=0, sticky="ew", padx=15, pady=(5, 15))

        self._update_summary()

    def _show_message(self, text, error=False):

        self.message_label.configure(
            text=text,
            text_color="#e74c3c" if error else "#2ecc71"
        )

    def _update_summary(self):

        user = self.user_picker.selected
        vehicle = self.vehicle_picker.selected

        if not user or not vehicle:
            self.summary_label.configure(
                text="Select a user and a vehicle to continue.",
                text_color="gray"
            )
            return

        verb = "Assign" if self.is_admin else "Request"
        self.summary_label.configure(
            text=(
                f"{verb} {vehicle.make} {vehicle.model} "
                f"({vehicle.plate_number}) to {user.full_name}"
            ),
            text_color=("gray10", "gray90")
        )

    # ---------- submit ----------

    def _handle_submit(self):

        user = self.user_picker.selected
        vehicle = self.vehicle_picker.selected

        if self.actor is None:
            self._show_message("No signed-in user.", error=True)
            return

        if not user or not vehicle:
            self._show_message("Select both a user and a vehicle.", error=True)
            return

        try:
            self.assignment_service.submit(vehicle.id, user.id, self.actor)
        except (ValueError, PermissionError) as error:
            self._show_message(str(error), error=True)
            self.vehicle_picker.clear_selection()
            self._update_summary()
            return

        if self.is_admin:
            message = (
                f"{vehicle.plate_number} assigned to {user.full_name}."
            )
        else:
            message = (
                f"Request sent: {vehicle.plate_number} for {user.full_name}. "
                "An admin will review it."
            )

        self.user_picker.clear_selection()
        self.vehicle_picker.clear_selection()
        self._update_summary()
        self._show_message(message)

        if self.is_admin:
            self._refresh_pending()

    # ---------- admin: pending requests ----------

    def _create_pending_section(self):

        section = ctk.CTkFrame(self)
        section.grid(row=4, column=0, sticky="ew", padx=20, pady=(10, 20))
        section.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            section,
            text="Pending requests",
            font=("Arial", 16, "bold")
        ).grid(row=0, column=0, sticky="w", padx=15, pady=(15, 5))

        self.pending_frame = ctk.CTkFrame(section, fg_color="transparent")
        self.pending_frame.grid(row=1, column=0, sticky="ew", padx=10, pady=(0, 15))
        self.pending_frame.grid_columnconfigure(0, weight=1)

    def _refresh_pending(self):

        for child in self.pending_frame.winfo_children():
            child.destroy()

        pending = self.assignment_service.get({"status": PENDING})

        if not pending:
            ctk.CTkLabel(
                self.pending_frame,
                text="No pending requests.",
                text_color="gray"
            ).grid(row=0, column=0, sticky="w", padx=5, pady=5)
            return

        for index, assignment in enumerate(pending):

            row = ctk.CTkFrame(self.pending_frame, fg_color=("gray95", "gray17"))
            row.grid(row=index, column=0, sticky="ew", pady=3)
            row.grid_columnconfigure(0, weight=1)

            text = (
                f"{self._vehicle_text(assignment.vehicle_id)}  →  "
                f"{self._user_name(assignment.user_id)}   "
                f"(requested by {self._user_name(assignment.requested_by)}, "
                f"{assignment.created_at})"
            )

            ctk.CTkLabel(
                row, text=text, anchor="w", wraplength=420, justify="left"
            ).grid(row=0, column=0, sticky="ew", padx=10, pady=8)

            ctk.CTkButton(
                row,
                text="Approve",
                width=80,
                command=lambda a=assignment.id: self._decide(a, True)
            ).grid(row=0, column=1, padx=(5, 5), pady=8)

            ctk.CTkButton(
                row,
                text="Reject",
                width=80,
                fg_color="#c0392b",
                hover_color="#992d22",
                command=lambda a=assignment.id: self._decide(a, False)
            ).grid(row=0, column=2, padx=(0, 10), pady=8)

    def _decide(self, assignment_id, approve):

        try:
            if approve:
                self.assignment_service.approve(assignment_id, self.actor)
            else:
                self.assignment_service.reject(assignment_id, self.actor)
        except (ValueError, PermissionError) as error:
            self._show_message(str(error), error=True)
        else:
            self._show_message(
                "Request approved." if approve else "Request rejected."
            )

        self._refresh_pending()
        self.vehicle_picker.refresh()

    def _vehicle_text(self, vehicle_id):

        matches = self.vehicle_service.get({"id": vehicle_id})
        if not matches:
            return f"Vehicle #{vehicle_id}"

        vehicle = matches[0]
        return f"{vehicle.plate_number} ({vehicle.make} {vehicle.model})"

    def _user_name(self, user_id):

        matches = self.user_service.get({"id": user_id})
        return matches[0].full_name if matches else f"User #{user_id}"