from collections.abc import Iterator

import grpc
from sc.game.telemetry.v1 import api_pb2, api_pb2_grpc


class TelemetryClient:
    """Thin wrapper around GameTelemetryService.

    `target` is "host:port". The game's local services server defaults to
    plaintext; pass `tls=True` if `grpc.server.transport.security` is on.
    """

    def __init__(self, target: str, tls: bool = False, timeout: float = 5.0):
        self.target = target
        self.timeout = timeout
        if tls:
            self._channel = grpc.secure_channel(target, grpc.ssl_channel_credentials())
        else:
            self._channel = grpc.insecure_channel(target)
        self._stub = api_pb2_grpc.GameTelemetryServiceStub(self._channel)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

    def close(self):
        self._channel.close()

    def wait_ready(self, timeout: float | None = None):
        grpc.channel_ready_future(self._channel).result(timeout=timeout or self.timeout)

    def stream(self) -> Iterator[api_pb2.TelemetryStreamResponse]:
        """Yield telemetry frames until the server ends the stream or the channel closes."""
        yield from self._stub.TelemetryStream(api_pb2.TelemetryStreamRequest())

    def list_actions(self) -> list[api_pb2.TriggerableAction]:
        resp = self._stub.ListTriggerableActions(
            api_pb2.ListTriggerableActionsRequest(), timeout=self.timeout
        )
        return list(resp.actions)

    def trigger(self, action_name: str, hold_ms: int | None = None) -> api_pb2.TriggerGameActionResponse:
        req = api_pb2.TriggerGameActionRequest(action_name=action_name)
        if hold_ms is not None:
            req.hold_ms = hold_ms
        return self._stub.TriggerGameAction(req, timeout=self.timeout)
