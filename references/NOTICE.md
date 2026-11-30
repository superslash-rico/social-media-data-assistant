# TikHub API 目录来源

`endpoints.json` 由 `scripts/build_catalog.py` 从 [TikHub Python SDK 的公开 OpenAPI 文件](https://github.com/TikHub/TikHub-API-Python-SDK/blob/1ede56bcc53f8c037744cbe2b70c93541b5cf840/spec/openapi.json) 生成。原始规范随 SDK 按 Apache 2.0 发布，许可证副本见 [TikHub-SDK-LICENSE.txt](TikHub-SDK-LICENSE.txt)。

本项目从原始规范筛选查询接口，仅保留请求所需的结构、摘要和简短参数说明，生成供 Skill 检索和校验的目录。原始来源和指纹记录在目录文件中。
