from datetime import date

from conftest import login, mutate, publish_editor_shift


def test_head_logs_daily_media_outputs_and_monthly_people_summary(system):
    client, users = system
    head_token = login(client, "head")
    month = date.today().strftime("%Y-%m")
    work_date = date.today().isoformat()
    for employee_id, programme, episodes, lives, stories, clients in (
        (users["employee"], "Jambo", 2, 1, 3, 0),
        (users["employee"], "Client production", 1, 0, 1, 1),
        (users["employee2"], "NBC", 0, 1, 2, 0),
    ):
        response = mutate(client, head_token, "post", "/api/media-output", json={
            "work_date": work_date, "employee_id": employee_id, "programme_name": programme,
            "episodes_count": episodes, "live_count": lives, "story_count": stories,
            "client_production_count": clients, "notes": "Desk-verified fixture"})
        assert response.status_code == 201, response.text
        assert response.json()["entered_by"] == "Head"

    summary = client.get(f"/api/media-output?month={month}&sort_by=story_count&direction=desc")
    assert summary.status_code == 200, summary.text
    data = summary.json()
    assert data["sort_by"] == "story_count" and data["direction"] == "desc"
    assert data["totals"] == {"episodes_count": 3, "live_count": 2, "story_count": 6, "client_production_count": 1}
    assert data["summary"][0]["employee_id"] == users["employee"]
    assert data["summary"][0]["episodes_count"] == 3
    assert data["summary"][0]["live_count"] == 1
    assert data["summary"][0]["story_count"] == 4
    assert len(data["entries"]) == 3

    bad_month = client.get("/api/media-output?month=2026-13")
    assert bad_month.status_code == 422
    negative = mutate(client, head_token, "post", "/api/media-output", json={
        "work_date": work_date, "employee_id": users["employee"], "episodes_count": -1})
    assert negative.status_code == 422

    employee_client = client.__class__(client.app)
    login(employee_client, "employee")
    assert employee_client.get(f"/api/media-output?month={month}").status_code == 403
    employee_client.close(); client.close()


def test_editor_media_desk_is_scoped_to_published_timetable(system):
    client, users = system
    token = publish_editor_shift(client, users)
    work_date = date.today().isoformat()
    eligible = client.get(f"/api/media-output/eligible?work_date={work_date}")
    assert eligible.status_code == 200
    assert {person["id"] for person in eligible.json()} == {users["editor"], users["employee"]}
    assert users["employee2"] not in {person["id"] for person in eligible.json()}
    denied = mutate(client, token, "post", "/api/media-output", json={
        "work_date": work_date, "employee_id": users["employee2"], "programme_name": "Outside roster",
        "episodes_count": 1})
    assert denied.status_code == 403
    accepted = mutate(client, token, "post", "/api/media-output", json={
        "work_date": work_date, "employee_id": users["employee"], "programme_name": "Jambo",
        "episodes_count": 1, "live_count": 0, "story_count": 2, "client_production_count": 0})
    assert accepted.status_code == 201, accepted.text
    client.close()
