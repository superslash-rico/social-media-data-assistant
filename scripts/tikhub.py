"""Discover and call TikHub social-data endpoints with a fresh balance receipt."""

import argparse
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
import json
import os
from pathlib import Path
import re
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "references" / "endpoints.json"
BASE_URL = "https://api.tikhub.io"
ACCOUNT_PATH = "/api/v1/tikhub/user/get_user_info"
PRICE_PATH = "/api/v1/tikhub/user/get_endpoint_info"
MAX_RESPONSE = 12 * 1024 * 1024
SECRET_FIELDS = {
    "authorization", "bearer", "cookie", "cookies", "setcookie", "apikey",
    "password", "accesstoken", "refreshtoken", "sessiontoken", "cacheurl",
}
SOCIAL_HOSTS = {
    "b23.tv", "bilibili.com", "douyin.com", "iesdouyin.com", "instagram.com",
    "kuaishou.com", "lemon8-app.com", "linkedin.com", "pipix.com", "reddit.com",
    "redd.it", "t.me", "threads.com", "threads.net", "tiktok.com", "toutiao.com",
    "twitter.com", "weibo.cn", "weibo.com", "weixin.qq.com", "x.com",
    "xiaohongshu.com", "xhslink.com", "ixigua.com", "youtube.com", "youtu.be",
    "zhihu.com",
}


class RequestError(Exception):
    def __init__(self, reason, status=None):
        super().__init__(reason)
        self.reason = reason
        self.status = status


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def read_key():
    key = os.environ.get("TIKHUB_API_KEY", "").strip()
    if not key:
        return None
    if not key.isascii() or any(char.isspace() for char in key) or not key.isprintable():
        raise ValueError("TIKHUB_API_KEY 格式无效")
    return key


def request(method, path, key, query=None, body=None):
    url = BASE_URL + path
    if query:
        url += "?" + urlencode(query, doseq=True)
    headers = {"Accept": "application/json", "Authorization": f"Bearer {key}"}
    data = None
    if body is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(body, ensure_ascii=False, allow_nan=False).encode("utf-8")
    req = Request(url, method=method, headers=headers, data=data)
    try:
        with build_opener(NoRedirect()).open(req, timeout=35) as response:
            raw = response.read(MAX_RESPONSE + 1)
            status = response.status
    except HTTPError as error:
        status = error.code
        error.close()
        raise RequestError("http_error", status) from None
    except (TimeoutError, URLError, OSError):
        raise RequestError("network_error") from None
    if len(raw) > MAX_RESPONSE:
        raise RequestError("response_too_large", status)
    try:
        result = json.loads(raw)
    except (ValueError, UnicodeError):
        raise RequestError("invalid_json", status) from None
    if not isinstance(result, dict):
        raise RequestError("unexpected_response", status)
    if result.get("code", 200) not in (200, "200"):
        raise RequestError("api_error", status)
    return status, result


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def usd(value):
    if value is None or isinstance(value, bool):
        raise ValueError("Missing balance")
    amount = Decimal(str(value))
    if not amount.is_finite():
        raise ValueError("Invalid balance")
    return format(amount, "f")


def get_balance(key):
    try:
        _, result = request("GET", ACCOUNT_PATH, key)
        account = result.get("user_data")
        if not isinstance(account, dict):
            raise ValueError("Missing account object")
        receipt = {
            "status": "fresh", "checked_at": now(), "currency": "USD",
            "paid_balance": usd(account.get("balance")),
            "free_credit": usd(account.get("free_credit")),
        }
        return receipt
    except RequestError as error:
        return {
            "status": "unavailable", "attempted_at": now(),
            "reason": error.reason, "http_status": error.status,
        }
    except (ValueError, InvalidOperation):
        return {
            "status": "unavailable", "attempted_at": now(),
            "reason": "unexpected_balance_schema",
        }


def sensitive(name):
    return re.sub(r"[^a-z]", "", name.casefold()) in SECRET_FIELDS


def sanitize(value, key):
    if isinstance(value, str):
        return value.replace(key, "[REDACTED]")
    if isinstance(value, list):
        return [sanitize(item, key) for item in value]
    if isinstance(value, dict):
        return {
            name.replace(key, "[REDACTED]"): sanitize(item, key)
            for name, item in value.items()
            if not sensitive(name)
        }
    return value


def validate_input(value, schema, name):
    choices = schema.get("anyOf") or schema.get("oneOf")
    if choices:
        for choice in choices:
            try:
                validate_input(value, choice, name)
                return
            except ValueError:
                pass
        raise ValueError(f"{name} 的类型与接口文档不符")
    for choice in schema.get("allOf", []):
        validate_input(value, choice, name)
    expected = schema.get("type")
    matches = {
        "integer": type(value) is int,
        "number": type(value) in (int, float),
        "object": isinstance(value, dict),
        "array": isinstance(value, list),
        "string": isinstance(value, str),
        "boolean": type(value) is bool,
        "null": value is None,
    }
    if expected in matches and not matches[expected]:
        raise ValueError(f"{name} 应为 {expected}")
    if "enum" in schema and value not in schema["enum"]:
        raise ValueError(f"{name} 不在接口允许的选项内")
    if isinstance(value, str):
        if not schema.get("minLength", 0) <= len(value) <= schema.get("maxLength", 8192):
            raise ValueError(f"{name} 字符长度不在接口允许范围内")
        if (name.endswith(("_url", "_link")) or name in ("url", "link", "share_text")) and value:
            urls = re.findall(r"https?://[^\s，。；）】<>]+", value, flags=re.I)
            if (name != "share_text" and urls != [value]) or not urls:
                raise ValueError(f"{name} 需要可识别的社媒 HTTPS 链接")
            for url in urls:
                clean = urlsplit(url)
                host = clean.hostname or ""
                if (
                    clean.scheme != "https" or clean.username or clean.password or clean.port
                    or not any(host == domain or host.endswith("." + domain) for domain in SOCIAL_HOSTS)
                ):
                    raise ValueError(f"{name} 需要受支持的社媒 HTTPS 链接")
    if type(value) in (int, float):
        if not schema.get("minimum", float("-inf")) <= value <= schema.get("maximum", float("inf")):
            raise ValueError(f"{name} 不在接口允许范围内")
    if isinstance(value, list):
        if not schema.get("minItems", 0) <= len(value) <= schema.get("maxItems", 100):
            raise ValueError(f"{name} 数量不在接口允许范围内")
        for item in value:
            validate_input(item, schema.get("items", {}), name)
    if isinstance(value, dict):
        properties = schema.get("properties")
        if not set(schema.get("required", [])) <= value.keys():
            raise ValueError(f"{name} 缺少必填字段")
        for prop, item in value.items():
            if sensitive(prop) or (properties is not None and prop not in properties):
                raise ValueError(f"{name} 含未声明或需单独认证的字段")
            validate_input(item, (properties or {}).get(prop, {}), prop)


def prepare(endpoint, inputs):
    if not isinstance(inputs, dict) or set(inputs) - {"query", "body"}:
        raise ValueError("参数文件只支持 query 和 body 两个字段")
    query = inputs.get("query", {})
    validate_input(query, {
        "type": "object", "properties": endpoint["query"],
        "required": endpoint["required_query"],
    }, "query")
    body = inputs.get("body")
    if endpoint["body"] is not None:
        validate_input(body, endpoint["body"], "body")
    elif body is not None:
        raise ValueError("此接口没有请求体")
    return {name: value for name, value in query.items() if value is not None}, body


def execute(endpoint, key, query=None, body=None):
    started = now()
    try:
        status, data = request(endpoint["method"], endpoint["path"], key, query, body)
    except RequestError as error:
        result = {"ok": False, "error": error.reason, "http_status": error.status}
    else:
        result = {"ok": True, "http_status": status, "result": sanitize(data, key)}
    result["endpoint"] = endpoint["path"]
    result["requested_at"] = started
    result["balance"] = get_balance(key)
    return result


def read_params(path):
    if path is None:
        return {}
    with path.open(encoding="utf-8") as stream:
        content = stream.read(65537)
    if len(content) > 65536:
        raise ValueError("参数文件超过 64 KiB")
    return json.loads(content)


def emit(value):
    print(json.dumps(value, ensure_ascii=True, allow_nan=False))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("platforms")
    search = commands.add_parser("search")
    search.add_argument("terms", nargs="*")
    search.add_argument("--platform")
    search.add_argument("--limit", type=int, choices=range(1, 51), default=15)
    for name in ("describe", "price", "call"):
        command = commands.add_parser(name)
        command.add_argument("endpoint")
        if name == "call":
            command.add_argument("--params-file", type=Path)
            command.add_argument("--output", type=Path)
    commands.add_parser("balance")
    args = parser.parse_args()
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    entries = catalog["endpoints"]
    if args.command == "platforms":
        counts = {}
        for entry in entries:
            counts[entry["platform"]] = counts.get(entry["platform"], 0) + 1
        emit({
            "platforms": counts, "source": catalog["source"],
            "source_version": catalog["source_version"],
        })
        return 0
    if args.command == "search":
        found = []
        for entry in entries:
            needle = f"{entry['path']} {entry['summary']}".casefold()
            if (not args.platform or entry["platform"] == args.platform) and all(
                term.casefold() in needle for term in args.terms
            ):
                found.append({field: entry[field] for field in ("path", "method", "summary")})
        emit({"found": len(found), "items": found[:args.limit]})
        return 0
    try:
        endpoint = None
        if args.command != "balance":
            endpoint = next((entry for entry in entries if entry["path"] == args.endpoint), None)
            if endpoint is None:
                raise ValueError("此端点不在当前可调用的目录内")
        if args.command == "describe":
            emit(endpoint)
            return 0
        if args.command == "call":
            query, body = prepare(endpoint, read_params(args.params_file))
            if args.output and args.output.exists():
                raise ValueError("输出文件已存在，请使用新文件名")
        key = read_key()
        if key is None:
            emit({"ok": False, "error": "key_required", "called": False})
            return 2
    except json.JSONDecodeError:
        emit({"ok": False, "error": "invalid_json_params", "called": False})
        return 2
    except (OSError, ValueError) as error:
        # File errors may include sensitive paths, so print their type only.
        message = str(error) if isinstance(error, ValueError) else type(error).__name__
        emit({"ok": False, "error": "invalid_input", "detail": message, "called": False})
        return 2
    if args.command == "balance":
        receipt = get_balance(key)
        emit({"ok": receipt["status"] == "fresh", "balance": receipt})
        return 0 if receipt["status"] == "fresh" else 1
    if args.command == "price":
        result = execute({"method": "GET", "path": PRICE_PATH}, key, {"endpoint": endpoint["path"]})
        result["priced_endpoint"] = endpoint["path"]
    else:
        result = execute(endpoint, key, query, body)
        if args.output and result["ok"]:
            try:
                with args.output.open("x", encoding="utf-8") as stream:
                    json.dump(result, stream, ensure_ascii=False, allow_nan=False)
                    stream.write("\n")
            except (OSError, UnicodeError, ValueError) as error:
                result["output_error"] = type(error).__name__
            else:
                result.pop("result")
                result["output"] = str(args.output)
    emit(result)
    return 0 if result["ok"] and "output_error" not in result else 1


if __name__ == "__main__":
    sys.exit(main())
