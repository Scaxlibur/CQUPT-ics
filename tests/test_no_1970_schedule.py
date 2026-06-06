import asyncio

import pytest

import cqupt_ics


class FakeProviderWithZeroWeek:
    @staticmethod
    async def class_schedule(student_id: str):
        return [
            (
                "CLASS",
                "离线测试课程",
                "测试教师",
                "必修",
                "第1周",
                "测试教室",
                "TEST-COURSE-001",
                [1],
                1,
                [1, 2],
            )
        ], 0, None

    @staticmethod
    async def exam_schedule(student_id: str):
        return [], 0, None


def test_zero_now_week_with_default_start_day_raises_instead_of_1970_schedule():
    with pytest.raises(Exception, match="未能获取周次"):
        asyncio.run(
            cqupt_ics.get_ics(
                student_id="0000000000",
                mode=cqupt_ics.ICS_CLASS,
                enable_geo=False,
                provider=FakeProviderWithZeroWeek,
            )
        )
