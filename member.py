"""Member model for the Library Management GUI app."""


class Member:
    """Represents a registered library member."""

    def __init__(self, member_id, member_name):
        self.member_id = str(member_id).strip()
        self.member_name = str(member_name).strip()

    def to_dict(self):
        """Convert the member object into a dictionary for CSV storage."""
        return {
            "member_id": self.member_id,
            "member_name": self.member_name,
        }

    @classmethod
    def from_dict(cls, row):
        """Create a Member object from a CSV row dictionary."""
        return cls(row.get("member_id", ""), row.get("member_name", ""))

