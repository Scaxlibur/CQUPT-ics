import json
import logging
import os

import requests_html

from providers.basetype import ProviderBaseType

REQUEST_EXCEPTIONS = requests_html.requests.exceptions


class RedrockProvider(ProviderBaseType):
    APIROOT = os.getenv("REDROCK_APIROOT", "https://be-prod.redrock.cqupt.edu.cn")
    USER_AGENT = "CyxbsMobile/6.1.1 (iPhone; iOS 14.6; Scale/3.00)"
    HEADERS = {"User-Agent": USER_AGENT}
    TOKEN_ENV = "REDROCK_TOKEN"
    PASSWORD_ENV = "REDROCK_IDNUM"

    @staticmethod
    def _headers(token=None):
        headers = dict(RedrockProvider.HEADERS)
        token = token or os.getenv(RedrockProvider.TOKEN_ENV)
        if token:
            headers["Authorization"] = f"Bearer {token}"
        return headers

    @staticmethod
    def _auth_hint():
        return (
            "Redrock 数据源需要掌上重邮认证；请通过环境变量 REDROCK_TOKEN 传入 Bearer token，"
            "或通过 REDROCK_IDNUM 传入身份证/统一认证码后 6 位以临时登录。"
        )

    @staticmethod
    async def _session():
        return requests_html.AsyncHTMLSession(
            loop=requests_html.asyncio.get_event_loop(), mock_browser=False
        )

    @staticmethod
    async def _login_token(session, student_id: str):
        token = os.getenv(RedrockProvider.TOKEN_ENV)
        if token:
            return token, None

        password = os.getenv(RedrockProvider.PASSWORD_ENV)
        if not password:
            return None, None

        try:
            response = await session.post(
                url=RedrockProvider.APIROOT + "/magipoke/token",
                data=json.dumps({"stuNum": str(student_id), "idNum": password}),
                headers={**RedrockProvider.HEADERS, "Content-Type": "application/json"},
                verify=False,
                timeout=10,
            )
            response.raise_for_status()
            response_json = response.json()
        except REQUEST_EXCEPTIONS.Timeout:
            return None, "Redrock 登录请求超时"
        except REQUEST_EXCEPTIONS.HTTPError as err:
            err_code = err.response.status_code
            return None, f"Redrock 登录请求返回了 HTTP {err_code} 错误"
        except Exception as e:
            return None, f"Redrock 登录请求发生了其他网络错误: {e}"

        if response_json.get("status") != 10000:
            message = response_json.get("data") or response_json.get("message") or "认证失败"
            return None, f"Redrock 登录失败: {message}"
        token = response_json.get("data", {}).get("token")
        if not token:
            return None, "Redrock 登录响应缺少 token"
        return token, None

    @staticmethod
    def _auth_error(kind: str, status_code: int):
        if status_code in (401, 403):
            return f"{kind}请求返回了 HTTP {status_code} 错误。{RedrockProvider._auth_hint()}"
        return f"{kind}请求返回了 HTTP {status_code} 错误"

    @staticmethod
    async def _post_json(session, path: str, data: dict, kind: str, token=None, timeout=10):
        try:
            response = await session.post(
                url=RedrockProvider.APIROOT + path,
                data=data,
                headers=RedrockProvider._headers(token),
                verify=False,
                timeout=timeout,
            )
            response.raise_for_status()
            return response.json(), None
        except REQUEST_EXCEPTIONS.Timeout:
            error_msg = f"{kind}请求超时"
            logging.debug(error_msg)
        except REQUEST_EXCEPTIONS.HTTPError as err:
            err_code = err.response.status_code
            error_msg = RedrockProvider._auth_error(kind, err_code)
            logging.debug(error_msg)
        except Exception as e:
            error_msg = f"{kind}请求发生了其他网络错误: {e}"
            logging.debug(error_msg)
        return None, error_msg

    @staticmethod
    def _parse_classes(response_json):
        return [
            [
                "CLASS",
                item["course"],
                item["teacher"],
                item["type"],
                item["rawWeek"],
                item["classroom"],
                item["course_num"],
                item["week"],
                item["hash_day"] + 1,
                [item["begin_lesson"], item["begin_lesson"] + item["period"] - 1],
            ]
            for item in response_json["data"]
        ]

    @staticmethod
    def _parse_exams(response_json):
        return [
            [
                "TEST",
                item["course"],
                item["begin_time"],
                item["end_time"],
                item["status"],
                item["classroom"],
                item["type"],
                [int(item["week"])],
                int(item["weekday"]),
                item["seat"],
            ]
            for item in response_json["data"]
        ]

    @staticmethod
    async def class_schedule(student_id: str):
        session = await RedrockProvider._session()
        token, login_error = await RedrockProvider._login_token(session, student_id)
        if login_error:
            return [], 0, login_error

        response_json, error_msg = await RedrockProvider._post_json(
            session,
            "/magipoke-jwzx/kebiao",
            {"stu_num": str(student_id)},
            "课表",
            token=token,
            timeout=10,
        )
        if error_msg:
            return [], 0, error_msg
        try:
            return RedrockProvider._parse_classes(response_json), response_json["nowWeek"], None
        except Exception:
            return [], 0, "数据异常"

    @staticmethod
    async def exam_schedule(student_id: str):
        session = await RedrockProvider._session()
        token, login_error = await RedrockProvider._login_token(session, student_id)
        if login_error:
            return [], 0, login_error

        response_json, error_msg = await RedrockProvider._post_json(
            session,
            "/magipoke-jwzx/examSchedule",
            {"stuNum": str(student_id)},
            "考试",
            token=token,
            timeout=10,
        )
        if error_msg:
            return [], 0, error_msg
        try:
            return RedrockProvider._parse_exams(response_json), response_json["nowWeek"], None
        except Exception:
            return [], 0, "数据异常"
