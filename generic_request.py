import pycurl
import json
import zlib
from .utils import gen_l_dev_info


class GrindrRequestError(Exception):
    """Raised when Grindr's API returns something other than a decodable JSON body."""

    def __init__(self, message, status_code=None, raw_body=b""):
        super().__init__(message)
        self.status_code = status_code
        self.raw_body = raw_body


def _decode_response(response_bytes, status_code):
    """Best-effort decode of a Grindr response body into JSON.

    Real responses are gzip-compressed JSON, but blocked/rate-limited/error
    responses (e.g. from Cloudflare in front of grindr.mobi) can come back
    empty or as plain, uncompressed text. Surface the real HTTP status and a
    body preview instead of letting a raw zlib/json exception leak out.
    """
    if not response_bytes:
        raise GrindrRequestError(
            f"Grindr returned an empty response (HTTP {status_code}). "
            "This usually means the request was blocked or rate-limited.",
            status_code=status_code,
            raw_body=response_bytes,
        )

    try:
        decompressed = zlib.decompress(response_bytes, zlib.MAX_WBITS | 16)
    except zlib.error:
        # Not gzip after all (e.g. a plain-text error/HTML page) - try raw.
        decompressed = response_bytes

    try:
        return json.loads(decompressed)
    except json.JSONDecodeError as e:
        preview = decompressed[:200]
        raise GrindrRequestError(
            f"Grindr returned a non-JSON response (HTTP {status_code}): {preview!r}",
            status_code=status_code,
            raw_body=decompressed,
        ) from e


def generic_jpeg_upload(path, image_io, auth_token=None, proxy=None, proxy_port=None):
    buffer = image_io.read()

    response_data = []

    c = pycurl.Curl()

    if proxy is not None and proxy_port is not None:
        c.setopt(c.PROXY, proxy)
        c.setopt(c.PROXYPORT, proxy_port)
        c.setopt(c.PROXYTYPE, pycurl.PROXYTYPE_HTTP)

    c.setopt(c.URL, "https://grindr.mobi" + path)
    c.setopt(c.CUSTOMREQUEST, "POST")

    headers = [
        "accept: application/json",
        "accept-encoding: gzip",
        "accept-language: en-US",
        "connection: Keep-Alive",
        "content-type: image/jpeg",
        "host: grindr.mobi",
        f"l-device-info: {gen_l_dev_info()}",
        "l-locale: en_US",
        "l-time-zone: Europe/Oslo",
        "requirerealdeviceinfo: true",
        "user-agent: grindr3/24.17.1.131488;131488;Free;Android 14;sdk_gphone64_x86_64;Google",
    ]

    if auth_token is not None:
        headers.append("authorization: Grindr3 " + auth_token)

    c.setopt(c.HTTPHEADER, headers)

    c.setopt(c.POSTFIELDS, buffer)

    def handle_response(data):
        response_data.append(data)

    c.setopt(c.WRITEFUNCTION, handle_response)
    c.perform()
    status_code = c.getinfo(pycurl.RESPONSE_CODE)
    c.close()

    response_data = b"".join(response_data)
    return _decode_response(response_data, status_code)


def generic_post(path, data, auth_token=None, proxy=None, proxy_port=None):
    response_data = []

    request_data = data

    data_json = json.dumps(request_data)
    c = pycurl.Curl()

    if proxy is not None and proxy_port is not None:
        c.setopt(c.PROXY, proxy)
        c.setopt(c.PROXYPORT, proxy_port)
        c.setopt(c.PROXYTYPE, pycurl.PROXYTYPE_HTTP)

    c.setopt(c.URL, "https://grindr.mobi" + path)
    c.setopt(c.CUSTOMREQUEST, "POST")

    headers = [
        "accept: application/json",
        "accept-encoding: gzip",
        "accept-language: en-US",
        "connection: Keep-Alive",
        "content-type: application/json; charset=UTF-8",
        "host: grindr.mobi",
        f"l-device-info: {gen_l_dev_info()}",
        "l-locale: en_US",
        "l-time-zone: Europe/Oslo",
        "requirerealdeviceinfo: true",
        "user-agent: grindr3/24.17.1.131488;131488;Free;Android 14;sdk_gphone64_x86_64;Google",
    ]

    if auth_token is not None:
        headers.append("authorization: Grindr3 " + auth_token)

    c.setopt(c.HTTPHEADER, headers)

    c.setopt(c.POSTFIELDS, data_json)

    def handle_response(data):
        response_data.append(data)

    c.setopt(c.WRITEFUNCTION, handle_response)
    c.perform()
    status_code = c.getinfo(pycurl.RESPONSE_CODE)
    c.close()

    response_data = b"".join(response_data)
    return _decode_response(response_data, status_code)


def generic_put(path, data, auth_token=None, proxy=None, proxy_port=None):
    response_data = []

    request_data = data

    data_json = json.dumps(request_data)
    c = pycurl.Curl()

    if proxy is not None and proxy_port is not None:
        c.setopt(c.PROXY, proxy)
        c.setopt(c.PROXYPORT, proxy_port)
        c.setopt(c.PROXYTYPE, pycurl.PROXYTYPE_HTTP)

    c.setopt(c.URL, "https://grindr.mobi" + path)
    c.setopt(c.CUSTOMREQUEST, "PUT")

    headers = [
        "accept: application/json",
        "accept-encoding: gzip",
        "accept-language: en-US",
        "connection: Keep-Alive",
        "content-type: application/json; charset=UTF-8",
        "host: grindr.mobi",
        f"l-device-info: {gen_l_dev_info()}",
        "l-locale: en_US",
        "l-time-zone: Europe/Oslo",
        "requirerealdeviceinfo: true",
        "user-agent: grindr3/24.17.1.131488;131488;Free;Android 14;sdk_gphone64_x86_64;Google",
        "Content-Length: " + str(len(data_json))
    ]

    if auth_token is not None:
        headers.append("authorization: Grindr3 " + auth_token)

    c.setopt(c.HTTPHEADER, headers)

    c.setopt(c.POSTFIELDS, data_json)

    def handle_response(data):
        response_data.append(data)

    c.setopt(c.WRITEFUNCTION, handle_response)
    c.perform()
    status_code = c.getinfo(pycurl.RESPONSE_CODE)
    c.close()

    response_data = b"".join(response_data)
    return _decode_response(response_data, status_code)


def generic_get(path, data, auth_token=None, proxy=None, proxy_port=None):
    response_data = []

    request_data = data

    c = pycurl.Curl()

    if proxy is not None and proxy_port is not None:
        c.setopt(c.PROXY, proxy)
        c.setopt(c.PROXYPORT, proxy_port)
        c.setopt(c.PROXYTYPE, pycurl.PROXYTYPE_HTTP)

    c.setopt(
        c.URL,
        "https://grindr.mobi"
        + path
        + "?"
        + "&".join([key + "=" + request_data[key] for key in request_data]),
    )
    c.setopt(c.CUSTOMREQUEST, "GET")

    headers = [
        "accept: application/json",
        "accept-encoding: gzip",
        "accept-language: en-US",
        "connection: Keep-Alive",
        "content-type: application/json; charset=UTF-8",
        "host: grindr.mobi",
        f"l-device-info: {gen_l_dev_info()}",
        "l-locale: en_US",
        "l-time-zone: Europe/Oslo",
        "requirerealdeviceinfo: true",
        "user-agent: grindr3/9.17.3.118538;118538;Free;Android 14;sdk_gphone64_x86_64;Google",
    ]

    if auth_token is not None:
        headers.append("authorization: Grindr3 " + auth_token)

    c.setopt(c.HTTPHEADER, headers)

    def handle_response(data):
        response_data.append(data)

    c.setopt(c.WRITEFUNCTION, handle_response)
    c.perform()
    status_code = c.getinfo(pycurl.RESPONSE_CODE)
    c.close()

    response_data = b"".join(response_data)
    return _decode_response(response_data, status_code)
