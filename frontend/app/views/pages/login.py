import customtkinter as ctk

from app.config.settings import Navigation


class LoginPage(ctk.CTkFrame):

    def __init__(
        self,
        parent,
        login_manager=None,
        navigation_manager=None,
        main_view=None,
        **kwargs
    ):
        super().__init__(parent, fg_color="transparent")

        self.login_manager = login_manager
        self.navigation_manager = navigation_manager
        self.main_view = main_view

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self._create_form()

    def _create_form(self):

        card = ctk.CTkFrame(self, width=340)
        card.grid(row=0, column=0)

        ctk.CTkLabel(
            card,
            text="VMS",
            font=("Arial", 32, "bold")
        ).pack(padx=40, pady=(30, 5))

        ctk.CTkLabel(
            card,
            text="Sign in to continue",
            font=("Arial", 13),
            text_color="gray"
        ).pack(pady=(0, 20))

        self.username_entry = ctk.CTkEntry(
            card,
            placeholder_text="Username",
            width=260
        )
        self.username_entry.pack(pady=8, padx=40)

        self.password_entry = ctk.CTkEntry(
            card,
            placeholder_text="Password",
            show="*",
            width=260
        )
        self.password_entry.pack(pady=8, padx=40)

        self.error_label = ctk.CTkLabel(
            card,
            text="",
            text_color="#e74c3c"
        )
        self.error_label.pack(pady=(4, 0))

        self.login_button = ctk.CTkButton(
            card,
            text="Login",
            width=260,
            command=self._handle_login
        )
        self.login_button.pack(pady=(10, 30), padx=40)

        self.username_entry.bind("<Return>", self._handle_login)
        self.password_entry.bind("<Return>", self._handle_login)
        self.username_entry.focus()

    def _handle_login(self, event=None):

        username = self.username_entry.get().strip()
        password = self.password_entry.get()

        if not username or not password:
            self.error_label.configure(
                text="Enter username and password."
            )
            return

        try:
            success = self.login_manager.login(username, password)
        except Exception as error:
            self.error_label.configure(text=str(error))
            return

        if not success:
            self.error_label.configure(
                text="Invalid username or password."
            )
            return

        # Grab references first: navigate() destroys this page.
        navigation_manager = self.navigation_manager
        main_view = self.main_view

        navigation_manager.navigate(Navigation.DASHBOARD)
        main_view.show_sidebar()