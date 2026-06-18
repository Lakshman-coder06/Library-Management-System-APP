"""Professional Tkinter interface for the Library Management System."""

import tkinter as tk
from tkinter import messagebox, ttk

from library import Library


class LibraryManagementApp:
    """Main GUI application."""

    def __init__(self, root):
        self.root = root
        self.library = Library()
        self.colors = {
            "bg": "#f5f7fb",
            "panel": "#ffffff",
            "text": "#172033",
            "muted": "#6b7280",
            "primary": "#2563eb",
            "success": "#059669",
            "danger": "#dc2626",
            "warning": "#d97706",
            "line": "#d7dee8",
        }
        self.stat_vars = {}
        self.service_stat_vars = {}
        self._configure_window()
        self._configure_styles()
        self._build_layout()
        self.refresh_all()

    def _configure_window(self):
        self.root.title("Library Management System")
        self.root.geometry("1180x760")
        self.root.minsize(1020, 650)
        self.root.configure(bg=self.colors["bg"])

    def _configure_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background=self.colors["bg"])
        style.configure("Panel.TFrame", background=self.colors["panel"])
        style.configure("Header.TLabel", background=self.colors["bg"], foreground=self.colors["text"], font=("Segoe UI", 22, "bold"))
        style.configure("Subheader.TLabel", background=self.colors["bg"], foreground=self.colors["muted"], font=("Segoe UI", 10))
        style.configure("Title.TLabel", background=self.colors["panel"], foreground=self.colors["text"], font=("Segoe UI", 13, "bold"))
        style.configure("Muted.TLabel", background=self.colors["panel"], foreground=self.colors["muted"], font=("Segoe UI", 9))
        style.configure("Value.TLabel", background=self.colors["panel"], foreground=self.colors["primary"], font=("Segoe UI", 22, "bold"))
        style.configure("TLabel", background=self.colors["panel"], foreground=self.colors["text"], font=("Segoe UI", 10))
        style.configure("TButton", font=("Segoe UI", 10), padding=(12, 7))
        style.configure("Primary.TButton", background=self.colors["primary"], foreground="#ffffff")
        style.map("Primary.TButton", background=[("active", "#1d4ed8")])
        style.configure("Danger.TButton", background=self.colors["danger"], foreground="#ffffff")
        style.map("Danger.TButton", background=[("active", "#b91c1c")])
        style.configure("Success.TButton", background=self.colors["success"], foreground="#ffffff")
        style.map("Success.TButton", background=[("active", "#047857")])
        style.configure("Treeview", rowheight=28, font=("Segoe UI", 10), background="#ffffff", fieldbackground="#ffffff")
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"), background="#e8edf5", foreground=self.colors["text"])
        style.configure("TNotebook", background=self.colors["bg"], borderwidth=0)
        style.configure("TNotebook.Tab", padding=(18, 9), font=("Segoe UI", 10, "bold"))

    def _build_layout(self):
        header = ttk.Frame(self.root, padding=(22, 18, 22, 8))
        header.pack(fill="x")
        ttk.Label(header, text="Library Management System", style="Header.TLabel").pack(anchor="w")
        ttk.Label(header, text="Books, members, issuing, returns, history, and branch services", style="Subheader.TLabel").pack(anchor="w", pady=(4, 0))

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=22, pady=(8, 22))

        self.dashboard_tab = ttk.Frame(self.notebook, padding=14)
        self.books_tab = ttk.Frame(self.notebook, padding=14)
        self.members_tab = ttk.Frame(self.notebook, padding=14)
        self.issue_tab = ttk.Frame(self.notebook, padding=14)
        self.services_tab = ttk.Frame(self.notebook, padding=14)

        self.notebook.add(self.dashboard_tab, text="Dashboard")
        self.notebook.add(self.books_tab, text="Books")
        self.notebook.add(self.members_tab, text="Members")
        self.notebook.add(self.issue_tab, text="Issue & Return")
        self.notebook.add(self.services_tab, text="Services")

        self._build_dashboard_tab()
        self._build_books_tab()
        self._build_members_tab()
        self._build_issue_tab()
        self._build_services_tab()
        self.notebook.bind("<<NotebookTabChanged>>", lambda event: self.refresh_all())

    def _panel(self, parent, padding=14):
        frame = ttk.Frame(parent, style="Panel.TFrame", padding=padding)
        return frame

    def _field(self, parent, label, text_variable):
        ttk.Label(parent, text=label).pack(anchor="w", pady=(8, 3))
        entry = ttk.Entry(parent, textvariable=text_variable)
        entry.pack(fill="x")
        return entry

    def _create_tree(self, parent, columns, headings, widths, height=10, auto_pack=True):
        container = ttk.Frame(parent, style="Panel.TFrame")
        if auto_pack:
            container.pack(fill="both", expand=True)
        tree = ttk.Treeview(container, columns=columns, show="headings", height=height)
        scroll_y = ttk.Scrollbar(container, orient="vertical", command=tree.yview)
        scroll_x = ttk.Scrollbar(container, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)

        for column, heading, width in zip(columns, headings, widths):
            tree.heading(column, text=heading)
            tree.column(column, width=width, anchor="w", stretch=True)

        tree.grid(row=0, column=0, sticky="nsew")
        scroll_y.grid(row=0, column=1, sticky="ns")
        scroll_x.grid(row=1, column=0, sticky="ew")
        container.rowconfigure(0, weight=1)
        container.columnconfigure(0, weight=1)
        return tree

    def _build_dashboard_tab(self):
        stats_frame = ttk.Frame(self.dashboard_tab)
        stats_frame.pack(fill="x")
        cards = [
            ("total_books", "Total Books"),
            ("available_books", "Available Books"),
            ("issued_books", "Issued Books"),
            ("total_members", "Members"),
            ("service_branches", "Service Branches"),
        ]

        for index, (key, title) in enumerate(cards):
            card = self._panel(stats_frame, padding=16)
            card.grid(row=0, column=index, sticky="nsew", padx=(0 if index == 0 else 10, 0))
            ttk.Label(card, text=title, style="Muted.TLabel").pack(anchor="w")
            self.stat_vars[key] = tk.StringVar(value="0")
            ttk.Label(card, textvariable=self.stat_vars[key], style="Value.TLabel").pack(anchor="w", pady=(6, 0))
            stats_frame.columnconfigure(index, weight=1)

        content = ttk.Frame(self.dashboard_tab)
        content.pack(fill="both", expand=True, pady=(14, 0))
        content.columnconfigure(0, weight=1)
        content.columnconfigure(1, weight=2)
        content.rowconfigure(0, weight=1)

        category_panel = self._panel(content)
        category_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        ttk.Label(category_panel, text="Books by Category", style="Title.TLabel").pack(anchor="w", pady=(0, 10))
        self.category_tree = self._create_tree(category_panel, ("category", "count"), ("Category", "Books"), (220, 90), height=12)

        history_panel = self._panel(content)
        history_panel.grid(row=0, column=1, sticky="nsew")
        ttk.Label(history_panel, text="Recent Transactions", style="Title.TLabel").pack(anchor="w", pady=(0, 10))
        self.recent_history_tree = self._create_tree(
            history_panel,
            ("member", "book", "issue", "return"),
            ("Member", "Book", "Issue Date", "Return Date"),
            (180, 260, 110, 110),
            height=12,
        )

    def _build_books_tab(self):
        self.books_tab.columnconfigure(0, weight=0)
        self.books_tab.columnconfigure(1, weight=1)
        self.books_tab.rowconfigure(0, weight=1)

        form = self._panel(self.books_tab)
        form.grid(row=0, column=0, sticky="ns", padx=(0, 14))
        ttk.Label(form, text="Book Details", style="Title.TLabel").pack(anchor="w")

        self.book_id_var = tk.StringVar()
        self.book_title_var = tk.StringVar()
        self.book_author_var = tk.StringVar()
        self.book_category_var = tk.StringVar()
        self.book_status_var = tk.StringVar(value=Library.AVAILABLE)

        self._field(form, "Book ID", self.book_id_var)
        self._field(form, "Title", self.book_title_var)
        self._field(form, "Author", self.book_author_var)
        self._field(form, "Category", self.book_category_var)
        ttk.Label(form, text="Availability").pack(anchor="w", pady=(8, 3))
        ttk.Combobox(form, textvariable=self.book_status_var, values=[Library.AVAILABLE, Library.ISSUED], state="readonly").pack(fill="x")

        ttk.Button(form, text="Add Book", style="Primary.TButton", command=self.add_book).pack(fill="x", pady=(14, 6))
        ttk.Button(form, text="Update Book", command=self.update_book).pack(fill="x", pady=6)
        ttk.Button(form, text="Delete Book", style="Danger.TButton", command=self.delete_book).pack(fill="x", pady=6)
        ttk.Button(form, text="Clear", command=self.clear_book_form).pack(fill="x", pady=6)

        right = self._panel(self.books_tab)
        right.grid(row=0, column=1, sticky="nsew")
        right.rowconfigure(2, weight=1)
        right.columnconfigure(0, weight=1)

        ttk.Label(right, text="Book Catalog", style="Title.TLabel").grid(row=0, column=0, sticky="w")
        search = ttk.Frame(right, style="Panel.TFrame")
        search.grid(row=1, column=0, sticky="ew", pady=(10, 10))
        search.columnconfigure(0, weight=1)
        self.book_search_var = tk.StringVar()
        self.book_search_mode_var = tk.StringVar(value="Title")
        ttk.Entry(search, textvariable=self.book_search_var).grid(row=0, column=0, sticky="ew", padx=(0, 8))
        ttk.Combobox(search, textvariable=self.book_search_mode_var, values=["Title", "ID", "Author", "Category", "All"], state="readonly", width=12).grid(row=0, column=1, padx=(0, 8))
        ttk.Button(search, text="Search", command=self.search_books).grid(row=0, column=2, padx=(0, 8))
        ttk.Button(search, text="Reset", command=self.refresh_books).grid(row=0, column=3)

        self.books_tree = self._create_tree(
            right,
            ("id", "title", "author", "category", "status"),
            ("Book ID", "Title", "Author", "Category", "Status"),
            (90, 250, 210, 160, 100),
            height=15,
            auto_pack=False,
        )
        self.books_tree.master.grid(row=2, column=0, sticky="nsew")
        self.books_tree.bind("<<TreeviewSelect>>", self.load_selected_book)

    def _build_members_tab(self):
        self.members_tab.columnconfigure(0, weight=0)
        self.members_tab.columnconfigure(1, weight=1)
        self.members_tab.rowconfigure(0, weight=1)

        form = self._panel(self.members_tab)
        form.grid(row=0, column=0, sticky="ns", padx=(0, 14))
        ttk.Label(form, text="Member Details", style="Title.TLabel").pack(anchor="w")

        self.member_id_var = tk.StringVar()
        self.member_name_var = tk.StringVar()
        self._field(form, "Member ID", self.member_id_var)
        self._field(form, "Member Name", self.member_name_var)
        ttk.Button(form, text="Add Member", style="Primary.TButton", command=self.add_member).pack(fill="x", pady=(14, 6))
        ttk.Button(form, text="Clear", command=self.clear_member_form).pack(fill="x", pady=6)

        list_panel = self._panel(self.members_tab)
        list_panel.grid(row=0, column=1, sticky="nsew")
        ttk.Label(list_panel, text="Registered Members", style="Title.TLabel").pack(anchor="w", pady=(0, 10))
        self.members_tree = self._create_tree(list_panel, ("id", "name"), ("Member ID", "Member Name"), (160, 420), height=15)
        self.members_tree.bind("<<TreeviewSelect>>", self.load_selected_member)

    def _build_issue_tab(self):
        top = ttk.Frame(self.issue_tab)
        top.pack(fill="x")
        top.columnconfigure(0, weight=1)
        top.columnconfigure(1, weight=1)

        issue_panel = self._panel(top)
        issue_panel.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        ttk.Label(issue_panel, text="Issue Book", style="Title.TLabel").pack(anchor="w")
        self.issue_book_id_var = tk.StringVar()
        self.issue_member_id_var = tk.StringVar()
        self._field(issue_panel, "Book ID", self.issue_book_id_var)
        self._field(issue_panel, "Member ID", self.issue_member_id_var)
        ttk.Button(issue_panel, text="Issue Book", style="Success.TButton", command=self.issue_book).pack(fill="x", pady=(14, 0))

        return_panel = self._panel(top)
        return_panel.grid(row=0, column=1, sticky="ew")
        ttk.Label(return_panel, text="Return Book", style="Title.TLabel").pack(anchor="w")
        self.return_book_id_var = tk.StringVar()
        self._field(return_panel, "Book ID", self.return_book_id_var)
        ttk.Button(return_panel, text="Return Book", style="Primary.TButton", command=self.return_book).pack(fill="x", pady=(14, 0))

        bottom = ttk.Frame(self.issue_tab)
        bottom.pack(fill="both", expand=True, pady=(14, 0))
        bottom.columnconfigure(0, weight=1)
        bottom.columnconfigure(1, weight=1)
        bottom.rowconfigure(0, weight=1)

        active_panel = self._panel(bottom)
        active_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        ttk.Label(active_panel, text="Active Issues", style="Title.TLabel").pack(anchor="w", pady=(0, 10))
        self.active_issue_tree = self._create_tree(
            active_panel,
            ("member_id", "member", "book_id", "book", "issue"),
            ("Member ID", "Member", "Book ID", "Book", "Issue Date"),
            (90, 150, 90, 210, 100),
            height=12,
        )
        self.active_issue_tree.bind("<<TreeviewSelect>>", self.load_selected_active_issue)

        history_panel = self._panel(bottom)
        history_panel.grid(row=0, column=1, sticky="nsew")
        ttk.Label(history_panel, text="Issue History", style="Title.TLabel").pack(anchor="w", pady=(0, 10))
        self.issue_history_tree = self._create_tree(
            history_panel,
            ("member", "book", "issue", "return"),
            ("Member", "Book", "Issue Date", "Return Date"),
            (170, 230, 100, 100),
            height=12,
        )

    def _build_services_tab(self):
        stats = ttk.Frame(self.services_tab)
        stats.pack(fill="x")
        cards = [
            ("branches", "Branches"),
            ("wifi", "Wi-Fi"),
            ("charging", "Charging"),
            ("computers", "Computers"),
        ]
        for index, (key, title) in enumerate(cards):
            card = self._panel(stats, padding=14)
            card.grid(row=0, column=index, sticky="nsew", padx=(0 if index == 0 else 10, 0))
            ttk.Label(card, text=title, style="Muted.TLabel").pack(anchor="w")
            self.service_stat_vars[key] = tk.StringVar(value="0")
            ttk.Label(card, textvariable=self.service_stat_vars[key], style="Value.TLabel").pack(anchor="w", pady=(4, 0))
            stats.columnconfigure(index, weight=1)

        body = ttk.Frame(self.services_tab)
        body.pack(fill="both", expand=True, pady=(14, 0))
        body.columnconfigure(0, weight=2)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)

        list_panel = self._panel(body)
        list_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        ttk.Label(list_panel, text="Library Services Dataset", style="Title.TLabel").pack(anchor="w")

        search = ttk.Frame(list_panel, style="Panel.TFrame")
        search.pack(fill="x", pady=(10, 10))
        search.columnconfigure(0, weight=1)
        self.service_search_var = tk.StringVar()
        ttk.Entry(search, textvariable=self.service_search_var).grid(row=0, column=0, sticky="ew", padx=(0, 8))
        ttk.Button(search, text="Search", command=self.refresh_services).grid(row=0, column=1, padx=(0, 8))
        ttk.Button(search, text="Reset", command=self.clear_service_search).grid(row=0, column=2)

        self.services_tree = self._create_tree(
            list_panel,
            ("branch", "city", "address", "phone", "wifi", "computers"),
            ("Branch", "City", "Address", "Phone", "Wi-Fi", "Computers"),
            (150, 130, 260, 130, 70, 90),
            height=13,
        )
        self.services_tree.bind("<<TreeviewSelect>>", self.load_selected_service)

        details_panel = self._panel(body)
        details_panel.grid(row=0, column=1, sticky="nsew")
        ttk.Label(details_panel, text="Branch Details", style="Title.TLabel").pack(anchor="w", pady=(0, 10))
        self.service_details = tk.Text(details_panel, wrap="word", height=20, font=("Segoe UI", 10), relief="flat", padx=10, pady=10)
        self.service_details.pack(fill="both", expand=True)
        self.service_details.configure(state="disabled")

    def _show_success(self, message):
        messagebox.showinfo("Success", message)

    def _show_error(self, error):
        messagebox.showerror("Library Management System", str(error))

    def _clear_tree(self, tree):
        for item in tree.get_children():
            tree.delete(item)

    def refresh_all(self):
        self.refresh_dashboard()
        self.refresh_books()
        self.refresh_members()
        self.refresh_issues()
        self.refresh_services()

    def refresh_dashboard(self):
        stats = self.library.dashboard_stats()
        for key, value in stats.items():
            if key in self.stat_vars:
                self.stat_vars[key].set(str(value))

        self._clear_tree(self.category_tree)
        for category, count in self.library.category_stats():
            self.category_tree.insert("", "end", values=(category, count))

        self._clear_tree(self.recent_history_tree)
        history = self.library.get_issue_history()
        for record in history[-10:][::-1]:
            self.recent_history_tree.insert(
                "",
                "end",
                values=(
                    record.get("member_name", ""),
                    record.get("book_title", ""),
                    record.get("issue_date", ""),
                    record.get("return_date", "") or "Not returned",
                ),
            )

    def refresh_books(self):
        self.book_search_var.set("")
        self._load_books_into_tree(self.library.get_books())

    def _load_books_into_tree(self, books):
        self._clear_tree(self.books_tree)
        for book in books:
            status = book.get("availability_status", Library.AVAILABLE)
            self.books_tree.insert(
                "",
                "end",
                values=(book.get("book_id", ""), book.get("title", ""), book.get("author", ""), book.get("category", ""), status),
            )

    def search_books(self):
        books = self.library.search_books(self.book_search_var.get(), self.book_search_mode_var.get())
        self._load_books_into_tree(books)

    def clear_book_form(self):
        self.book_id_var.set("")
        self.book_title_var.set("")
        self.book_author_var.set("")
        self.book_category_var.set("")
        self.book_status_var.set(Library.AVAILABLE)
        self.books_tree.selection_remove(self.books_tree.selection())

    def load_selected_book(self, _event=None):
        selection = self.books_tree.selection()
        if not selection:
            return
        values = self.books_tree.item(selection[0], "values")
        self.book_id_var.set(values[0])
        self.book_title_var.set(values[1])
        self.book_author_var.set(values[2])
        self.book_category_var.set(values[3])
        self.book_status_var.set(values[4])

    def add_book(self):
        try:
            message = self.library.add_book(
                self.book_id_var.get(),
                self.book_title_var.get(),
                self.book_author_var.get(),
                self.book_category_var.get(),
            )
            self._show_success(message)
            self.clear_book_form()
            self.refresh_all()
        except Exception as error:
            self._show_error(error)

    def update_book(self):
        try:
            message = self.library.update_book(
                self.book_id_var.get(),
                self.book_title_var.get(),
                self.book_author_var.get(),
                self.book_category_var.get(),
                self.book_status_var.get(),
            )
            self._show_success(message)
            self.refresh_all()
        except Exception as error:
            self._show_error(error)

    def delete_book(self):
        book_id = self.book_id_var.get().strip()
        if not book_id:
            self._show_error("Select or enter a Book ID.")
            return
        if not messagebox.askyesno("Confirm Delete", "Delete this book record?"):
            return

        try:
            message = self.library.delete_book(book_id)
            self._show_success(message)
            self.clear_book_form()
            self.refresh_all()
        except Exception as error:
            self._show_error(error)

    def refresh_members(self):
        self._clear_tree(self.members_tree)
        for member in self.library.get_members():
            self.members_tree.insert("", "end", values=(member.get("member_id", ""), member.get("member_name", "")))

    def clear_member_form(self):
        self.member_id_var.set("")
        self.member_name_var.set("")
        self.members_tree.selection_remove(self.members_tree.selection())

    def load_selected_member(self, _event=None):
        selection = self.members_tree.selection()
        if not selection:
            return
        values = self.members_tree.item(selection[0], "values")
        self.member_id_var.set(values[0])
        self.member_name_var.set(values[1])

    def add_member(self):
        try:
            message = self.library.add_member(self.member_id_var.get(), self.member_name_var.get())
            self._show_success(message)
            self.clear_member_form()
            self.refresh_all()
        except Exception as error:
            self._show_error(error)

    def refresh_issues(self):
        self._clear_tree(self.active_issue_tree)
        for record in self.library.active_issue_records():
            self.active_issue_tree.insert(
                "",
                "end",
                values=(
                    record.get("member_id", ""),
                    record.get("member_name", ""),
                    record.get("book_id", ""),
                    record.get("book_title", ""),
                    record.get("issue_date", ""),
                ),
            )

        self._clear_tree(self.issue_history_tree)
        for record in self.library.get_issue_history()[::-1]:
            self.issue_history_tree.insert(
                "",
                "end",
                values=(
                    record.get("member_name", ""),
                    record.get("book_title", ""),
                    record.get("issue_date", ""),
                    record.get("return_date", "") or "Not returned",
                ),
            )

    def load_selected_active_issue(self, _event=None):
        selection = self.active_issue_tree.selection()
        if not selection:
            return
        values = self.active_issue_tree.item(selection[0], "values")
        self.issue_member_id_var.set(values[0])
        self.issue_book_id_var.set(values[2])
        self.return_book_id_var.set(values[2])

    def issue_book(self):
        try:
            message = self.library.issue_book(self.issue_book_id_var.get(), self.issue_member_id_var.get())
            self._show_success(message)
            self.issue_book_id_var.set("")
            self.issue_member_id_var.set("")
            self.refresh_all()
        except Exception as error:
            self._show_error(error)

    def return_book(self):
        try:
            message = self.library.return_book(self.return_book_id_var.get())
            self._show_success(message)
            self.return_book_id_var.set("")
            self.refresh_all()
        except Exception as error:
            self._show_error(error)

    def refresh_services(self):
        service_stats = self.library.service_stats()
        for key, value in service_stats.items():
            if key in self.service_stat_vars:
                self.service_stat_vars[key].set(str(value))

        search_text = self.service_search_var.get().strip().lower()
        services = self.library.get_services()
        if search_text:
            services = [
                service
                for service in services
                if search_text
                in " ".join(
                    [
                        service.get("Branch", ""),
                        service.get("City", ""),
                        service.get("Address", ""),
                        service.get("Phone", ""),
                    ]
                ).lower()
            ]

        self._clear_tree(self.services_tree)
        for service in services:
            self.services_tree.insert(
                "",
                "end",
                values=(
                    service.get("Branch", ""),
                    service.get("City", ""),
                    service.get("Address", ""),
                    service.get("Phone", ""),
                    service.get("Wi-Fi", ""),
                    service.get("Computers", ""),
                ),
            )

    def clear_service_search(self):
        self.service_search_var.set("")
        self.refresh_services()

    def load_selected_service(self, _event=None):
        selection = self.services_tree.selection()
        if not selection:
            return
        branch = self.services_tree.item(selection[0], "values")[0]
        service = next((row for row in self.library.get_services() if row.get("Branch", "") == branch), None)
        if not service:
            return

        hours = [
            ("Sunday", service.get("Sunday Open", ""), service.get("Sunday Close", "")),
            ("Monday", service.get("Monday Open", ""), service.get("Monday Close", "")),
            ("Tuesday", service.get("Tuesday Open", ""), service.get("Tuesday Close", "")),
            ("Wednesday", service.get("Wednesday Open", ""), service.get("Wednesday Close", "")),
            ("Thursday", service.get("Thursday Open", ""), service.get("Thursday Close", "")),
            ("Friday", service.get("Friday Open", ""), service.get("Friday Close", "")),
            ("Saturday", service.get("Saturday Open", ""), service.get("Saturday Close", "")),
        ]
        hours_text = "\n".join(
            f"{day}: {start} - {end}" if start and end else f"{day}: Closed"
            for day, start, end in hours
        )

        features = []
        for field in ["Wi-Fi", "Charging", "Go Kits", "Literacy After School", "Discovery Room", "3D printers", "makerspace", "E-Reader", "Laptops"]:
            value = service.get(field, "").strip().lower()
            if value in ["y", "yes", "1", "true"]:
                features.append(field)

        details = (
            f"{service.get('Branch', '')}\n"
            f"{service.get('Address', '')}, {service.get('City', '')} {service.get('Zip', '')}\n\n"
            f"Phone: {service.get('Phone', '') or 'N/A'}\n"
            f"Square Feet: {service.get('Square Feet', '') or 'N/A'}\n"
            f"Inventory: {service.get('Inventory', '') or 'N/A'}\n"
            f"Computers: {service.get('Computers', '') or 'N/A'}\n\n"
            f"Hours\n{hours_text}\n\n"
            f"Features\n{', '.join(features) if features else 'N/A'}\n\n"
            f"Metro Station: {service.get('Metro Station', '') or 'N/A'}\n"
            f"Latitude: {service.get('Latitude', '') or 'N/A'}\n"
            f"Longitude: {service.get('Longitude', '') or 'N/A'}"
        )

        self.service_details.configure(state="normal")
        self.service_details.delete("1.0", "end")
        self.service_details.insert("1.0", details)
        self.service_details.configure(state="disabled")


def main():
    root = tk.Tk()
    LibraryManagementApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
