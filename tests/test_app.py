from datetime import date

import pytest

from app import LeaveRequest, app, db


@pytest.fixture()
def client():
    app.config.update(
        TESTING=True,
        SQLALCHEMY_DATABASE_URI="sqlite:///:memory:",
        WTF_CSRF_ENABLED=False,
    )
    with app.app_context():
        db.drop_all()
        db.create_all()
    with app.test_client() as client:
        yield client
    with app.app_context():
        db.session.remove()
        db.drop_all()


def submit_form(client, **kwargs):
    data = {
        "employee_name": "Jane Doe",
        "email": "jane@example.com",
        "leave_type": "Vacation",
        "start_date": "2099-01-01",
        "end_date": "2099-01-05",
        "reason": "Family vacation",
    }
    data.update(kwargs)
    return client.post("/request/new", data=data, follow_redirects=True)


def test_submit_leave_request(client):
    response = submit_form(client)
    assert response.status_code == 200
    assert b"Leave request submitted successfully!" in response.data
    with app.app_context():
        saved = LeaveRequest.query.one()
        assert saved.employee_name == "Jane Doe"
        assert saved.status == "Pending"


def test_invalid_date_range(client):
    response = submit_form(client, start_date="2099-01-10", end_date="2099-01-05")
    assert response.status_code == 200
    assert b"End date cannot be before start date." in response.data
    with app.app_context():
        assert LeaveRequest.query.count() == 0


def test_update_status(client):
    with app.app_context():
        request_obj = LeaveRequest(
            employee_name="John Smith",
            email="john@example.com",
            leave_type="Sick",
            start_date=date(2099, 2, 1),
            end_date=date(2099, 2, 2),
            reason="Flu",
        )
        db.session.add(request_obj)
        db.session.commit()
        request_id = request_obj.id

    response = client.post(
        f"/request/{request_id}/status",
        data={"status": "Approved"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Leave request status updated." in response.data
    with app.app_context():
        updated = LeaveRequest.query.get(request_id)
        assert updated.status == "Approved"
