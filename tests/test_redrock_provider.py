import asyncio
from unittest.mock import Mock

from providers.redrock import RedrockProvider


def test_redrock_headers_add_bearer_token(monkeypatch):
    monkeypatch.setenv("REDROCK_TOKEN", "test-token")
    assert RedrockProvider._headers()["Authorization"] == "Bearer test-token"


def test_redrock_auth_error_explains_credentials():
    message = RedrockProvider._auth_error("课表", 403)
    assert "REDROCK_TOKEN" in message
    assert "REDROCK_IDNUM" in message


def test_redrock_login_without_credentials_is_optional(monkeypatch):
    monkeypatch.delenv("REDROCK_TOKEN", raising=False)
    monkeypatch.delenv("REDROCK_IDNUM", raising=False)

    token, error = asyncio.run(RedrockProvider._login_token(Mock(), "2023000000"))
    assert token is None
    assert error is None


def test_redrock_parse_classes_shape():
    response = {
        "data": [
            {
                "course": "测试课程",
                "teacher": "测试老师",
                "type": "必修",
                "rawWeek": "1-2周",
                "classroom": "测试教室",
                "course_num": "COURSE-1",
                "week": [1, 2],
                "hash_day": 0,
                "begin_lesson": 1,
                "period": 2,
            }
        ]
    }
    assert RedrockProvider._parse_classes(response) == [[
        "CLASS", "测试课程", "测试老师", "必修", "1-2周", "测试教室",
        "COURSE-1", [1, 2], 1, [1, 2]
    ]]
