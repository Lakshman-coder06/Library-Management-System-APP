"""Business logic and CSV storage for the Library Management GUI app."""

import csv
import zipfile
from datetime import datetime
from pathlib import Path

from book import Book
from member import Member


class Library:
    """Handles books, members, issue history, dashboard stats, and service data."""

    BOOK_HEADERS = ["book_id", "title", "author", "category", "availability_status"]
    MEMBER_HEADERS = ["member_id", "member_name"]
    HISTORY_HEADERS = ["member_id", "member_name", "book_id", "book_title", "issue_date", "return_date"]

    AVAILABLE = "Available"
    ISSUED = "Issued"

    SERVICE_FILE_NAME = "Library_Services_20240831.csv"
    ARCHIVE_FILE_NAME = "archive.zip"

    def __init__(self, base_path=None):
        self.base_path = Path(base_path) if base_path else Path(__file__).resolve().parent
        self.data_path = self.base_path / "data"
        self.books_file = self.base_path / "books.csv"
        self.members_file = self.base_path / "members.csv"
        self.issue_history_file = self.base_path / "issue_history.csv"
        self.services_file = self.data_path / self.SERVICE_FILE_NAME
        self.archive_file = self.data_path / self.ARCHIVE_FILE_NAME
        self._initialize_files()

    def _initialize_files(self):
        """Create missing CSV files and extract the services CSV from archive.zip if needed."""
        self.base_path.mkdir(parents=True, exist_ok=True)
        self.data_path.mkdir(parents=True, exist_ok=True)
        self._create_file_if_missing(self.books_file, self.BOOK_HEADERS)
        self._create_file_if_missing(self.members_file, self.MEMBER_HEADERS)
        self._create_file_if_missing(self.issue_history_file, self.HISTORY_HEADERS)
        self._extract_services_csv_if_available()

    def _create_file_if_missing(self, file_path, headers):
        if not file_path.exists() or file_path.stat().st_size == 0:
            with open(file_path, mode="w", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(file, fieldnames=headers)
                writer.writeheader()

    def _extract_services_csv_if_available(self):
        """Extract the ZIP dataset into the data folder when the CSV is not present."""
        if self.services_file.exists() or not self.archive_file.exists():
            return

        try:
            with zipfile.ZipFile(self.archive_file, "r") as archive:
                if self.SERVICE_FILE_NAME in archive.namelist():
                    archive.extract(self.SERVICE_FILE_NAME, self.data_path)
        except zipfile.BadZipFile:
            pass

    def _read_csv(self, file_path):
        """Read a CSV file and return a list of dictionaries."""
        try:
            if not file_path.exists():
                return []
            with open(file_path, mode="r", newline="", encoding="utf-8-sig") as file:
                return list(csv.DictReader(file))
        except Exception as error:
            raise RuntimeError(f"Could not read {file_path.name}: {error}") from error

    def _write_csv(self, file_path, headers, rows):
        """Write all rows to a CSV file."""
        try:
            with open(file_path, mode="w", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(file, fieldnames=headers)
                writer.writeheader()
                writer.writerows(rows)
        except Exception as error:
            raise RuntimeError(f"Could not write {file_path.name}: {error}") from error

    def _append_csv(self, file_path, headers, row):
        """Append one row to a CSV file."""
        try:
            with open(file_path, mode="a", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(file, fieldnames=headers)
                writer.writerow(row)
        except Exception as error:
            raise RuntimeError(f"Could not update {file_path.name}: {error}") from error

    def _require_text(self, value, field_name):
        value = str(value).strip()
        if not value:
            raise ValueError(f"{field_name} cannot be empty.")
        return value

    def _book_index_by_id(self, books=None):
        books = books if books is not None else self.get_books()
        return {book["book_id"].lower(): index for index, book in enumerate(books)}

    def _member_index_by_id(self, members=None):
        members = members if members is not None else self.get_members()
        return {member["member_id"].lower(): index for index, member in enumerate(members)}

    def _normalize_status(self, status):
        status = str(status).strip() or self.AVAILABLE
        if status.lower() == self.AVAILABLE.lower():
            return self.AVAILABLE
        if status.lower() == self.ISSUED.lower():
            return self.ISSUED
        raise ValueError("Availability status must be Available or Issued.")

    def get_books(self):
        """Return all book records."""
        books = self._read_csv(self.books_file)
        for book in books:
            book.setdefault("availability_status", self.AVAILABLE)
        return books

    def get_members(self):
        """Return all member records."""
        return self._read_csv(self.members_file)

    def get_issue_history(self):
        """Return all issue and return transaction records."""
        return self._read_csv(self.issue_history_file)

    def get_services(self):
        """Return library branch service records from the ZIP-provided CSV file."""
        self._extract_services_csv_if_available()
        return self._read_csv(self.services_file)

    def add_book(self, book_id, title, author, category):
        """Add a new book to the catalog after duplicate ID validation."""
        books = self.get_books()
        book_id = self._require_text(book_id, "Book ID")
        title = self._require_text(title, "Title")
        author = self._require_text(author, "Author")
        category = self._require_text(category, "Category")

        if book_id.lower() in self._book_index_by_id(books):
            raise ValueError("A book with this ID already exists.")

        book = Book(book_id, title, author, category, self.AVAILABLE)
        self._append_csv(self.books_file, self.BOOK_HEADERS, book.to_dict())
        return "Book added successfully."

    def update_book(self, book_id, title, author, category, availability_status):
        """Update an existing book record."""
        books = self.get_books()
        book_id = self._require_text(book_id, "Book ID")
        index = self._book_index_by_id(books).get(book_id.lower())

        if index is None:
            raise ValueError("Book not found.")

        books[index] = Book(
            book_id,
            self._require_text(title, "Title"),
            self._require_text(author, "Author"),
            self._require_text(category, "Category"),
            self._normalize_status(availability_status),
        ).to_dict()
        self._write_csv(self.books_file, self.BOOK_HEADERS, books)
        return "Book updated successfully."

    def delete_book(self, book_id):
        """Delete an available book from the catalog."""
        books = self.get_books()
        book_id = self._require_text(book_id, "Book ID")
        index = self._book_index_by_id(books).get(book_id.lower())

        if index is None:
            raise ValueError("Book not found.")
        if books[index]["availability_status"].lower() == self.ISSUED.lower():
            raise ValueError("This book is issued and cannot be deleted.")

        deleted_title = books[index]["title"]
        del books[index]
        self._write_csv(self.books_file, self.BOOK_HEADERS, books)
        return f"Book '{deleted_title}' deleted successfully."

    def search_books(self, search_text, search_by="Title"):
        """Search books by ID, title, author, category, or all fields."""
        search_text = str(search_text).strip().lower()
        books = self.get_books()
        if not search_text:
            return books

        search_by = str(search_by).lower()
        if search_by == "id":
            return [book for book in books if search_text in book["book_id"].lower()]
        if search_by == "title":
            return [book for book in books if search_text in book["title"].lower()]
        if search_by == "author":
            return [book for book in books if search_text in book["author"].lower()]
        if search_by == "category":
            return [book for book in books if search_text in book["category"].lower()]

        return [
            book
            for book in books
            if search_text in " ".join(
                [
                    book.get("book_id", ""),
                    book.get("title", ""),
                    book.get("author", ""),
                    book.get("category", ""),
                    book.get("availability_status", ""),
                ]
            ).lower()
        ]

    def add_member(self, member_id, member_name):
        """Add a new member after duplicate ID validation."""
        members = self.get_members()
        member_id = self._require_text(member_id, "Member ID")
        member_name = self._require_text(member_name, "Member Name")

        if member_id.lower() in self._member_index_by_id(members):
            raise ValueError("A member with this ID already exists.")

        member = Member(member_id, member_name)
        self._append_csv(self.members_file, self.MEMBER_HEADERS, member.to_dict())
        return "Member added successfully."

    def issue_book(self, book_id, member_id):
        """Issue an available book to a registered member."""
        books = self.get_books()
        members = self.get_members()
        book_id = self._require_text(book_id, "Book ID")
        member_id = self._require_text(member_id, "Member ID")

        book_index = self._book_index_by_id(books)
        member_index = self._member_index_by_id(members)
        book_position = book_index.get(book_id.lower())
        member_position = member_index.get(member_id.lower())

        if book_position is None:
            raise ValueError("Book not found.")
        if member_position is None:
            raise ValueError("Member not found.")

        book = books[book_position]
        member = members[member_position]

        if book["availability_status"].lower() == self.ISSUED.lower():
            raise ValueError("This book is already issued.")

        book["availability_status"] = self.ISSUED
        self._write_csv(self.books_file, self.BOOK_HEADERS, books)

        issue_record = {
            "member_id": member["member_id"],
            "member_name": member["member_name"],
            "book_id": book["book_id"],
            "book_title": book["title"],
            "issue_date": datetime.now().strftime("%Y-%m-%d"),
            "return_date": "",
        }
        self._append_csv(self.issue_history_file, self.HISTORY_HEADERS, issue_record)
        return f"Book '{book['title']}' issued to {member['member_name']}."

    def return_book(self, book_id):
        """Return an issued book and update its active history entry."""
        books = self.get_books()
        history = self.get_issue_history()
        book_id = self._require_text(book_id, "Book ID")
        book_position = self._book_index_by_id(books).get(book_id.lower())

        if book_position is None:
            raise ValueError("Book not found.")

        book = books[book_position]
        if book["availability_status"].lower() == self.AVAILABLE.lower():
            raise ValueError("This book is already available.")

        active_history_position = None
        for index in range(len(history) - 1, -1, -1):
            record = history[index]
            if record["book_id"].lower() == book_id.lower() and not record["return_date"].strip():
                active_history_position = index
                break

        book["availability_status"] = self.AVAILABLE
        self._write_csv(self.books_file, self.BOOK_HEADERS, books)

        if active_history_position is not None:
            history[active_history_position]["return_date"] = datetime.now().strftime("%Y-%m-%d")
            self._write_csv(self.issue_history_file, self.HISTORY_HEADERS, history)

        return f"Book '{book['title']}' returned successfully."

    def dashboard_stats(self):
        """Return dashboard statistics for books, members, and services."""
        books = self.get_books()
        members = self.get_members()
        services = self.get_services()
        available = sum(1 for book in books if book["availability_status"].lower() == self.AVAILABLE.lower())
        issued = sum(1 for book in books if book["availability_status"].lower() == self.ISSUED.lower())
        return {
            "total_books": len(books),
            "available_books": available,
            "issued_books": issued,
            "total_members": len(members),
            "service_branches": len(services),
        }

    def category_stats(self):
        """Return category-wise book counts."""
        categories = {}
        for book in self.get_books():
            category = book.get("category", "").strip() or "Uncategorized"
            categories[category] = categories.get(category, 0) + 1
        return sorted(categories.items())

    def active_issue_records(self):
        """Return currently active issue records."""
        return [record for record in self.get_issue_history() if not record.get("return_date", "").strip()]

    def service_stats(self):
        """Return basic statistics from the library services dataset."""
        services = self.get_services()
        total_computers = 0
        wifi_count = 0
        charging_count = 0

        for service in services:
            if service.get("Wi-Fi", "").strip().lower() in ["y", "yes", "1", "true"]:
                wifi_count += 1
            if service.get("Charging", "").strip().lower() in ["y", "yes", "1", "true"]:
                charging_count += 1
            try:
                total_computers += int(float(service.get("Computers", "") or 0))
            except ValueError:
                pass

        return {
            "branches": len(services),
            "wifi": wifi_count,
            "charging": charging_count,
            "computers": total_computers,
        }

