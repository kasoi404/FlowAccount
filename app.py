"""Flask application for managing online leave requests."""
from __future__ import annotations

from datetime import date, datetime
from typing import List, Optional

from flask import Flask, flash, redirect, render_template, request, url_for
from flask_sqlalchemy import SQLAlchemy
from werkzeug.datastructures import ImmutableMultiDict

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///leave_requests.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = "flowaccount-secret-key"


db = SQLAlchemy(app)


class LeaveRequest(db.Model):
    """Model representing a leave request submitted by an employee."""

    id = db.Column(db.Integer, primary_key=True)
    employee_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    leave_type = db.Column(db.String(80), nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    reason = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), default="Pending", nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def __repr__(self) -> str:  # pragma: no cover - debug helper
        return f"<LeaveRequest {self.employee_name} {self.start_date} - {self.end_date}>"


@app.before_first_request
def create_tables() -> None:
    """Ensure database tables exist before the first request is handled."""

    db.create_all()


@app.route("/")
def index() -> str:
    """Show a list of leave requests sorted by creation time."""

    status_filter = request.args.get("status")
    query = LeaveRequest.query.order_by(LeaveRequest.created_at.desc())
    if status_filter:
        query = query.filter(LeaveRequest.status == status_filter)
    requests_list: List[LeaveRequest] = query.all()
    statuses = ["Pending", "Approved", "Rejected"]
    return render_template(
        "index.html",
        requests=requests_list,
        statuses=statuses,
        selected_status=status_filter,
    )


@app.route("/request/new", methods=["GET", "POST"])
def new_request() -> str:
    """Create a new leave request."""

    if request.method == "POST":
        form_data = _validate_form(request.form)
        if form_data is None:
            return render_template("new_request.html", errors=["Invalid data."], form=request.form)
        errors = _validate_date_range(form_data["start_date"], form_data["end_date"])
        if errors:
            return render_template("new_request.html", errors=errors, form=request.form)

        leave_request = LeaveRequest(**form_data)
        db.session.add(leave_request)
        db.session.commit()
        flash("Leave request submitted successfully!", "success")
        return redirect(url_for("index"))

    return render_template("new_request.html", errors=None, form=None)


@app.route("/request/<int:request_id>")
def request_detail(request_id: int) -> str:
    """View details for a specific leave request."""

    leave_request = LeaveRequest.query.get_or_404(request_id)
    return render_template("request_detail.html", leave_request=leave_request)


@app.route("/request/<int:request_id>/status", methods=["POST"])
def update_status(request_id: int) -> str:
    """Update the status of an existing leave request."""

    leave_request = LeaveRequest.query.get_or_404(request_id)
    new_status = request.form.get("status")
    if new_status not in {"Pending", "Approved", "Rejected"}:
        flash("Invalid status provided.", "danger")
        return redirect(url_for("request_detail", request_id=request_id))

    leave_request.status = new_status
    db.session.commit()
    flash("Leave request status updated.", "success")
    return redirect(url_for("request_detail", request_id=request_id))


def _validate_form(form: "ImmutableMultiDict[str, str]") -> Optional[dict]:
    """Validate and convert form data to model attributes."""

    required_fields = [
        "employee_name",
        "email",
        "leave_type",
        "start_date",
        "end_date",
        "reason",
    ]
    missing = [field for field in required_fields if not form.get(field)]
    if missing:
        flash(f"Missing required fields: {', '.join(missing)}", "danger")
        return None

    try:
        start_date = datetime.strptime(form["start_date"], "%Y-%m-%d").date()
        end_date = datetime.strptime(form["end_date"], "%Y-%m-%d").date()
    except ValueError:
        flash("Dates must be in YYYY-MM-DD format.", "danger")
        return None

    return {
        "employee_name": form["employee_name"].strip(),
        "email": form["email"].strip(),
        "leave_type": form["leave_type"].strip(),
        "start_date": start_date,
        "end_date": end_date,
        "reason": form["reason"].strip(),
        "status": "Pending",
    }


def _validate_date_range(start: date, end: date) -> List[str]:
    """Validate that the requested leave dates form a valid range."""

    errors: List[str] = []
    if end < start:
        errors.append("End date cannot be before start date.")
    if start < date.today():
        errors.append("Start date cannot be in the past.")
    return errors


if __name__ == "__main__":
    app.run(debug=True)
