# Redrock 数据源

Redrock 数据源使用掌上重邮公开客户端源码中的接口：

- 登录：`POST /magipoke/token`，JSON 参数 `stuNum`、`idNum`
- 刷新：`POST /magipoke/token/refresh`，JSON 参数 `refreshToken`
- 课表：`POST /magipoke-jwzx/kebiao`，表单参数 `stu_num`
- 考试：`POST /magipoke-jwzx/examSchedule`，表单参数 `stuNum`

如果服务端要求认证，请使用以下环境变量之一：

- `REDROCK_TOKEN`：已经获取到的掌上重邮 Bearer token。程序会发送 `Authorization: Bearer <token>`。
- `REDROCK_IDNUM`：身份证/统一认证码后 6 位。程序会先用当前学号登录 `/magipoke/token`，再使用返回的 token 请求课表/考试。

也可用 `REDROCK_APIROOT` 覆盖默认 API 根地址，默认值为 `https://be-prod.redrock.cqupt.edu.cn`。

不要把 token、身份证/统一认证码后 6 位写进仓库、命令历史或公开日志。
