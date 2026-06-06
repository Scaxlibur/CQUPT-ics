from re import search

from cqupt_ics.ical import content_line


def _location_info(loc):
    try:
        room = search("[0-9]{4}", loc).group()
    except AttributeError:
        room = "6666"  # 不存在四位数以上的数字教室匹配

    if "YF" in loc:
        return "重庆邮电大学-逸夫科技楼", "29.535617", "106.607390"
    if "SL" in loc:
        return "重庆邮电大学数理学院", "29.530599", "106.605454"
    if "综合实验" in loc or "实验实训室" in loc:
        return "重庆邮电大学综合实验大楼", "29.524289", "106.605595"
    if "风华" in loc or loc == "运动场1":
        return "风华运动场", "29.532757", "106.607510"
    if "太极" in loc:
        return "重庆邮电大学-太极体育场", "29.532940", "106.609072"
    if "乒乓球" in loc:
        return "风雨操场(乒乓球馆)", "29.534230", "106.608516"
    if "篮球" in loc or "排球" in loc:
        return "重庆邮电大学篮球排球馆", "29.534025", "106.609148"
    if "仙桃A08" in loc:
        return "重庆仙桃数据谷A08", "29.739791", "106.55661"
    if "仙桃运动场" in loc:
        return "仙桃体育公园", "29.745789", "106.55749"
    if room[0] == "1":
        return "重庆邮电大学-光电工程学院", "29.531478", "106.605921"
    if room[0] == "2":
        return "重庆邮电大学二教学楼", "29.532703", "106.606747"
    if room[0] == "3":
        return "重庆邮电大学第三教学楼", "29.535119", "106.609114"
    if room[0] == "4":
        return "重庆邮电大学第四教学楼", "29.536107", "106.608759"
    if room[0] == "5":
        return "重庆邮电大学-国际学院", "29.536131", "106.610090"
    if room[0] == "8":
        return "重庆邮电大学八教学楼A栋", "29.535322", "106.611020"
    if room[0] == "9":
        return "重庆邮电大学九教学楼", "29.525881", "106.606184"
    return "重庆邮电大学", "29.530807", "106.607617"


def get_location(loc):
    title, lat, lon = _location_info(loc)
    return "\r\n".join(
        [
            content_line(
                "X-APPLE-STRUCTURED-LOCATION",
                f"geo:{lat},{lon}",
                params={"VALUE": "URI", "X-TITLE": title},
                escape=False,
            ),
            content_line("GEO", f"{lat};{lon}", escape=False),
        ]
    )
