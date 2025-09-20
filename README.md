# FlowAccount Leave Management

A lightweight Flask web application for managing online leave requests. Employees can submit a leave application, review previously submitted requests, and managers can approve or reject them from an intuitive dashboard.

## Features

- Submit leave requests with employee details, leave period, and reason.
- View a sortable list of all leave requests with status filters.
- Review individual leave requests and update their status to Pending, Approved, or Rejected.
- Responsive Bootstrap-based UI with custom styling.

## Getting Started

### Prerequisites

- Python 3.10+
- [pip](https://pip.pypa.io/en/stable/)

### Installation

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Running the Application

```bash
flask --app app run
```

The application will be available at http://127.0.0.1:5000/. The first request will automatically create the SQLite database (`leave_requests.db`).

### Running Tests

```bash
pytest
```

## Project Structure

```
.
├── app.py                # Flask application entry point
├── requirements.txt      # Python dependencies
├── static/
│   └── styles.css        # Custom styling
├── templates/            # HTML templates
│   ├── base.html
│   ├── index.html
│   ├── new_request.html
│   └── request_detail.html
└── tests/
    └── test_app.py       # Automated tests
```

## Screenshots

After starting the development server you can access the following pages:

- **Dashboard**: Displays all leave requests with filtering options.
- **Submit Leave Request**: Form for creating a new leave application.
- **Request Detail**: Detailed view for a single leave request with status controls.

## License

This project is provided for demonstration purposes.
