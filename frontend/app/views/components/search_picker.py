import customtkinter as ctk


class SearchPicker(ctk.CTkFrame):
    """A search box with a short clickable result list and a selected item."""

    MAX_RESULTS = 6
    SELECTED_COLOR = ("#3b8ed0", "#1f6aa5")

    def __init__(
        self,
        parent,
        title,
        placeholder,
        search_fn,
        display_fn,
        on_select=None
    ):
        super().__init__(parent)

        self.search_fn = search_fn        # text -> list of items (with .id)
        self.display_fn = display_fn      # item -> str
        self.on_select = on_select
        self.selected = None

        self.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            self,
            text=title,
            font=("Arial", 16, "bold")
        ).grid(row=0, column=0, sticky="w", padx=15, pady=(15, 5))

        self.search_entry = ctk.CTkEntry(self, placeholder_text=placeholder)
        self.search_entry.grid(row=1, column=0, sticky="ew", padx=15, pady=5)
        self.search_entry.bind("<KeyRelease>", lambda e: self.refresh())

        self.selected_label = ctk.CTkLabel(
            self,
            text="Nothing selected",
            text_color="gray",
            anchor="w"
        )
        self.selected_label.grid(row=2, column=0, sticky="ew", padx=15, pady=(5, 5))

        self.results_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.results_frame.grid(row=3, column=0, sticky="ew", padx=10, pady=(0, 15))
        self.results_frame.grid_columnconfigure(0, weight=1)

        self.refresh()

    def refresh(self):

        for child in self.results_frame.winfo_children():
            child.destroy()

        items = self.search_fn(self.search_entry.get())

        if not items:
            ctk.CTkLabel(
                self.results_frame,
                text="No results.",
                text_color="gray"
            ).grid(row=0, column=0, pady=10)
            return

        for index, item in enumerate(items[:self.MAX_RESULTS]):

            is_selected = (
                self.selected is not None and self.selected.id == item.id
            )

            ctk.CTkButton(
                self.results_frame,
                text=self.display_fn(item),
                anchor="w",
                fg_color=self.SELECTED_COLOR if is_selected else "transparent",
                text_color="white" if is_selected else ("gray10", "gray90"),
                hover_color=("gray80", "gray30"),
                command=lambda i=item: self._select(i)
            ).grid(row=index, column=0, sticky="ew", pady=2)

        if len(items) > self.MAX_RESULTS:
            ctk.CTkLabel(
                self.results_frame,
                text=f"Showing {self.MAX_RESULTS} of {len(items)}. Type to narrow down.",
                text_color="gray",
                font=("Arial", 11)
            ).grid(row=self.MAX_RESULTS, column=0, pady=(5, 0))

    def _select(self, item):

        self.selected = item
        self.selected_label.configure(
            text=f"Selected: {self.display_fn(item)}",
            text_color=("gray10", "gray90")
        )
        self.refresh()

        if self.on_select:
            self.on_select(item)

    def clear_selection(self):

        self.selected = None
        self.selected_label.configure(
            text="Nothing selected",
            text_color="gray"
        )
        self.refresh()