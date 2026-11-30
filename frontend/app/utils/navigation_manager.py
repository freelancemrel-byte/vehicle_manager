class NavigationManager:

    def __init__(self, container):
        self.container = container
        self.pages = {}
        self.current_frame = None
        self.history = []
        self.current_kwargs = None
        self.current_page_name = None

    def register(self, name, page_class):
        self.pages[name] = page_class

    def navigate(self, page_name, **kwargs):

        if page_name not in self.pages:
            raise ValueError(
                f"Page '{page_name}' not registered."
            )

        if self.current_page_name:
            self.history.append(
                self.current_page_name
            )

        if self.current_frame:
            self.current_frame.destroy()

        self.current_frame = self.pages[page_name](
            self.container,
            **kwargs
        )

        self.current_frame.pack(
            fill="both",
            expand=True
        )

        self.current_page_name = page_name

    def back(self):

        if not self.history:
            return

        page_name = self.history.pop()

        if self.current_frame:
            self.current_frame.destroy()

        self.current_frame = self.pages[page_name](
            self.container
        )

        self.current_frame.pack(
            fill="both",
            expand=True
        )

        self.current_page_name = page_name