import customtkinter as ctk

from app.config.settings import SIDEBAR_ITEMS


class Sidebar(ctk.CTkFrame):

    ACTIVE_COLOR = ("gray75", "gray25")

    def __init__(self, parent, navigation_manager):
        super().__init__(parent, width=210, corner_radius=0)

        self.navigation_manager = navigation_manager
        self.buttons = {}

        self.grid_propagate(False)
        self.grid_columnconfigure(0, weight=1)

        self._build_sidebar()
        self.set_active(navigation_manager.current_page_name)

    def _build_sidebar(self):

        ctk.CTkLabel(
            self,
            text="VMS",
            font=("Arial", 24, "bold")
        ).grid(row=0, column=0, padx=20, pady=(25, 20), sticky="w")

        row = 1

        for group in SIDEBAR_ITEMS:

            ctk.CTkLabel(
                self,
                text=group["group"].upper(),
                font=("Arial", 11, "bold"),
                text_color="gray"
            ).grid(row=row, column=0, padx=20, pady=(15, 5), sticky="w")
            row += 1

            for item in group["items"]:

                button = ctk.CTkButton(
                    self,
                    text=f'{item["icon"]}  {item["title"]}',
                    anchor="w",
                    fg_color="transparent",
                    text_color=("gray10", "gray90"),
                    hover_color=("gray80", "gray30"),
                    command=lambda route=item["route"]: self._on_click(route)
                )
                button.grid(row=row, column=0, padx=10, pady=2, sticky="ew")

                self.buttons[item["route"]] = button
                row += 1

    def _on_click(self, route):

        manager = self.navigation_manager

        if route not in manager.pages:
            print(f"Page '{route}' is not registered yet.")
            return

        if route == manager.current_page_name:
            return

        manager.navigate(route)
        self.set_active(route)

    def set_active(self, route):

        for name, button in self.buttons.items():
            button.configure(
                fg_color=self.ACTIVE_COLOR if name == route else "transparent"
            )