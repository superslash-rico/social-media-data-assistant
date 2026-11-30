"""Build a local endpoint index from a reviewed TikHub OpenAPI snapshot."""

import argparse
import hashlib
import json
import re
from pathlib import Path

PUBLIC_PLATFORMS = set(
    """bilibili douyin instagram kuaishou lemon8 linkedin pipixia reddit
       telegram threads tiktok toutiao twitter wechat_channels wechat_mp
       wechat_search weibo xiaohongshu xigua youtube zhihu""".split()
)
EXCLUDED_SERIES = {
    "creator", "creator_v2", "douplus", "huahuo", "pgy", "xingtu", "xingtu_v2"
}
READ_PREFIX = re.compile(r"^(?:fetch|get|search|list|query|check|parse|extract|resolve|shortcode_to|convert)_")
EXCLUDED_OPERATION = re.compile(
    r"(?:captcha|cookie|token|signature|fingerprint|login|logout|register|encrypt|decrypt"
    r"|anonymous|_sign_|get_sign|device|_wss_|geo_fenc|proxy|password|_session"
    r"|download_resource|comment_with_pic|account_health|fans_portrait|user_portrait)"
)
SECRET_FIELD = re.compile(r"cookie|authorization|bearer|password|api[_-]?key|access[_-]?token|session[_-]?token", re.I)


def resolve(document, value):
    while "$ref" in value:
        location = value["$ref"]
        if not location.startswith("#/"):
            raise ValueError(f"External OpenAPI reference: {location}")
        value = document
        for part in location[2:].split("/"):
            value = value[part.replace("~1", "/").replace("~0", "~")]
    return value


def schema_shape(document, value, depth=0):
    if depth >= 8:
        return {}
    value = resolve(document, value)
    result = {key: value[key] for key in (
        "type", "enum", "default", "required", "minimum", "maximum",
        "minLength", "maxLength", "maxItems", "minItems"
    ) if key in value}
    if "properties" in value:
        result["properties"] = {
            name: schema_shape(document, child, depth + 1)
            for name, child in value["properties"].items()
        }
    if "items" in value:
        result["items"] = schema_shape(document, value["items"], depth + 1)
    for alternatives in ("anyOf", "oneOf", "allOf"):
        if alternatives in value:
            result[alternatives] = [
                schema_shape(document, choice, depth + 1) for choice in value[alternatives]
            ]
    return result


def secret_schema(schema):
    for key, child in schema.get("properties", {}).items():
        if SECRET_FIELD.search(key) or secret_schema(child):
            return True
    return secret_schema(schema["items"]) if "items" in schema else any(
        secret_schema(choice)
        for group in ("anyOf", "oneOf", "allOf")
        for choice in schema.get(group, [])
    )


def make_endpoint(document, path, method, operation):
    segments = path.strip("/").split("/")
    platform, leaf = segments[2], segments[-1]
    if (
        platform not in PUBLIC_PLATFORMS
        or EXCLUDED_SERIES.intersection(segments[3:-1])
        or operation.get("deprecated")
        or not READ_PREFIX.search(leaf)
        or EXCLUDED_OPERATION.search(leaf.casefold())
    ):
        return None
    query = {}
    required = []
    for raw in operation.get("parameters", []):
        param = resolve(document, raw)
        name = param["name"]
        if param["in"] != "query" or SECRET_FIELD.search(name):
            return None
        query[name] = schema_shape(document, param.get("schema", {}))
        details = param.get("description") or param.get("schema", {}).get("description")
        if details:
            query[name]["description"] = details[:180]
        if param.get("required"):
            required.append(name)
    body = None
    if "requestBody" in operation:
        media = resolve(document, operation["requestBody"]).get("content", {})
        if "application/json" not in media:
            return None
        body = schema_shape(document, media["application/json"].get("schema", {}))
        if not body.get("properties") or secret_schema(body):
            return None
    return {
        "platform": platform, "path": path, "method": method.upper(),
        "summary": operation.get("summary") or leaf,
        "query": query, "required_query": required, "body": body,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--source", required=True)
    args = parser.parse_args()
    raw = args.spec.read_bytes()
    document = json.loads(raw)
    endpoints = []
    for path, operations in sorted(document["paths"].items()):
        for method in ("get", "post"):
            if method in operations:
                endpoint = make_endpoint(document, path, method, operations[method])
                if endpoint:
                    endpoints.append(endpoint)
    output = {
        "source": args.source,
        "source_version": document["info"]["version"],
        "source_sha256": hashlib.sha256(raw).hexdigest(),
        "source_paths": len(document["paths"]),
        "endpoints": endpoints,
    }
    args.output.write_text(
        json.dumps(output, ensure_ascii=False, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )
    print(f"{len(endpoints)} callable endpoints in the generated catalog")


if __name__ == "__main__":
    main()
