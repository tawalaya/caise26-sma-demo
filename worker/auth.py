"""Basic-auth gRPC channel for Camunda 8.8+ self-managed.

pyzeebe ships OAuth2 client-credentials channels only. Camunda 8.8 also accepts
HTTP Basic auth (e.g. the default `demo`/`demo` Identity user). We add an
`Authorization: Basic <base64>` header to every gRPC call via aio interceptors,
so it works over a plaintext (insecure) channel without TLS.

NOTE: grpc.aio buckets interceptors by type with an `elif` chain, so a single
object inheriting all four interceptor types only ends up in the unary-unary
bucket. We therefore register one *separate* interceptor instance per RPC type.
"""

from __future__ import annotations

import base64

import grpc
from grpc.aio import (
    ClientCallDetails,
    StreamStreamClientInterceptor,
    StreamUnaryClientInterceptor,
    UnaryStreamClientInterceptor,
    UnaryUnaryClientInterceptor,
)

from pyzeebe.channel.channel_options import get_channel_options


class _AuthMixin:
    def __init__(self, header: tuple[str, str]) -> None:
        self._auth = header

    def _with_auth(self, details: ClientCallDetails) -> ClientCallDetails:
        metadata = grpc.aio.Metadata(*(details.metadata or ()))
        metadata.add(*self._auth)
        return ClientCallDetails(
            details.method,
            details.timeout,
            metadata,
            details.credentials,
            details.wait_for_ready,
        )


class _UnaryUnaryAuth(_AuthMixin, UnaryUnaryClientInterceptor):
    async def intercept_unary_unary(self, continuation, client_call_details, request):
        return await continuation(self._with_auth(client_call_details), request)


class _UnaryStreamAuth(_AuthMixin, UnaryStreamClientInterceptor):
    async def intercept_unary_stream(self, continuation, client_call_details, request):
        return await continuation(self._with_auth(client_call_details), request)


class _StreamUnaryAuth(_AuthMixin, StreamUnaryClientInterceptor):
    async def intercept_stream_unary(self, continuation, client_call_details, request_iterator):
        return await continuation(self._with_auth(client_call_details), request_iterator)


class _StreamStreamAuth(_AuthMixin, StreamStreamClientInterceptor):
    async def intercept_stream_stream(self, continuation, client_call_details, request_iterator):
        return await continuation(self._with_auth(client_call_details), request_iterator)


def create_basic_auth_channel(
    grpc_address: str, username: str, password: str, channel_options=None
) -> grpc.aio.Channel:
    """Insecure (plaintext) gRPC channel that sends HTTP Basic auth on every call."""
    token = base64.b64encode(f"{username}:{password}".encode()).decode()
    header = ("authorization", f"Basic {token}")
    interceptors = [
        _UnaryUnaryAuth(header),
        _UnaryStreamAuth(header),
        _StreamUnaryAuth(header),
        _StreamStreamAuth(header),
    ]
    return grpc.aio.insecure_channel(
        target=grpc_address,
        options=get_channel_options(channel_options),
        interceptors=interceptors,
    )
