import asyncio
from datetime import datetime

import cqupt_ics
from cqupt_ics.ical import content_line, escape_text, fold_ical_line
from cqupt_ics.location import get_location


class FakeProviderWithLongText:
    @staticmethod
    async def class_schedule(student_id: str):
        return [
            (
                "CLASS",
                "超长课程名称" * 8 + ";含逗号,反斜杠\\和\n换行",
                "测试教师;甲,乙",
                "必修",
                "第1周,第2周",
                "综合实验实训室1234\n不应污染位置",
                "TEST-COURSE-ICS-001",
                [1],
                1,
                [1, 2],
            )
        ], 0, None

    @staticmethod
    async def exam_schedule(student_id: str):
        return [], 0, None


def test_escape_text_escapes_rfc5545_special_characters():
    assert escape_text("a\\b;c,d\r\ne") == r"a\\b\;c\,d\ne"


def test_fold_ical_line_is_utf8_byte_safe_and_within_75_octets():
    folded = fold_ical_line("SUMMARY:" + "重庆邮电大学" * 20)
    assert "\r\n " in folded
    for physical_line in folded.split("\r\n"):
        assert len(physical_line.encode("utf-8")) <= 75
        physical_line.encode("utf-8").decode("utf-8")


def test_content_line_escapes_and_folds_summary():
    line = content_line("SUMMARY", "课程;地点,老师\\备注\n下一行" * 5)
    assert "\\;" in line
    assert "\\," in line
    assert "\\\\" in line
    assert "\\n" in line
    for physical_line in line.split("\r\n"):
        assert len(physical_line.encode("utf-8")) <= 75


def test_generated_ics_text_fields_are_escaped_folded_and_location_is_clean():
    ics = asyncio.run(
        cqupt_ics.get_ics(
            student_id="0000000000",
            mode=cqupt_ics.ICS_CLASS,
            enable_geo=True,
            provider=FakeProviderWithLongText,
            start_day=datetime(2026, 3, 2),
        )
    )

    assert "\n不应污染位置" not in ics
    assert "URL;VALUE=URI:" not in ics
    assert "LOCATION:综合实验实训室1234\\n不应污染位置" in ics
    assert "X-APPLE-STRUCTURED-LOCATION;VALUE=URI;X-TITLE=" in ics
    assert "GEO:" in ics
    assert "\\;" in ics
    assert "\\," in ics
    assert "\\\\" in ics

    for physical_line in ics.split("\r\n"):
        assert len(physical_line.encode("utf-8")) <= 75, physical_line
        physical_line.encode("utf-8").decode("utf-8")


def test_location_helper_does_not_emit_explicit_newline_text_or_location_property():
    geo = get_location("九教学楼9101\n额外文本")
    assert not geo.startswith("\r\n")
    assert "LOCATION:" not in geo
    assert "\\n" not in geo
    assert "\n" not in geo.replace("\r\n", "")
    for physical_line in geo.split("\r\n"):
        assert len(physical_line.encode("utf-8")) <= 75
