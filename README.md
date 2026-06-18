# Library Management System GUI App

A professional desktop **Library Management System** built with Python 3, Tkinter, and CSV file storage. This version keeps the original beginner-friendly OOP and file-handling goals, while adding a clean graphical interface suitable for a final-year Computer Science portfolio project.

## Project Description

The app manages books, members, issue and return transactions, dashboard statistics, and a library services dataset imported from `archive.zip`. Data is stored in CSV files, so changes remain saved after closing and reopening the app.

## Features

- Professional Tkinter desktop interface
- Dashboard with total books, available books, issued books, members, and service branches
- Add, update, delete, view, and search books
- Add and view members
- Issue books to registered members
- Return books and update history automatically
- Prevent duplicate book IDs and member IDs
- Prevent issuing unavailable books
- Track issue and return history
- View library branch services from the ZIP dataset
- Search services by branch, city, address, or phone
- CSV-based persistent storage
- No external libraries required

## Technologies Used

- Python 3
- Tkinter
- CSV file handling
- ZIP file handling
- Object-Oriented Programming

## Folder Structure

```text
Library-Management-GUI-App/
│
├── main.py
├── library.py
├── book.py
├── member.py
├── books.csv
├── members.csv
├── issue_history.csv
├── run_app.bat
├── README.md
├── data/
│   ├── archive.zip
│   └── Library_Services_20240831.csv
└── screenshots/
```

## Installation Steps

1. Install Python 3 from `https://www.python.org/downloads/`.
2. During installation, select **Add Python to PATH**.
3. Download or clone this project.
4. Open the project folder.

## How to Run

Double-click:

```text
run_app.bat
```

Or run from a terminal:

```bash
python main.py
```

If `python` is not recognized on Windows, try:

```bash
py main.py
```

## Screenshots

Add screenshots of the running app inside the `screenshots/` folder.

Suggested screenshots:

- Dashboard
- Book management tab
- Member management tab
- Issue and return tab
- Services dataset tab

## Sample Data

The project includes sample records in:

- `books.csv`
- `members.csv`
- `issue_history.csv`
- `data/Library_Services_20240831.csv`

The services data is also included in `data/archive.zip`.

## Future Enhancements

- Add login system for admin and librarian roles
- Add due dates and fine calculation
- Add PDF or CSV report export
- Add SQLite or MySQL database support
- Add automated tests
- Package as a Windows `.exe`

## Author

**Your Name**

- GitHub: `https://github.com/your-username`
- LinkedIn: `https://www.linkedin.com/in/your-profile`

## License

This project is open-source and free to use for learning and portfolio purposes.

