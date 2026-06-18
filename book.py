"""Book model for the Library Management GUI app."""


class Book:
    """Represents a single book in the library catalog."""

    def __init__(self, book_id, title, author, category, availability_status="Available"):
        self.book_id = str(book_id).strip()
        self.title = str(title).strip()
        self.author = str(author).strip()
        self.category = str(category).strip()
        self.availability_status = str(availability_status).strip() or "Available"

    def to_dict(self):
        """Convert the book object into a dictionary for CSV storage."""
        return {
            "book_id": self.book_id,
            "title": self.title,
            "author": self.author,
            "category": self.category,
            "availability_status": self.availability_status,
        }

    @classmethod
    def from_dict(cls, row):
        """Create a Book object from a CSV row dictionary."""
        return cls(
            row.get("book_id", ""),
            row.get("title", ""),
            row.get("author", ""),
            row.get("category", ""),
            row.get("availability_status", "Available"),
        )

