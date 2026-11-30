"""Opt-in experiment diagnostics and client timeout floor; no installed edits."""
import functools
import inspect
import json
import os

timeout_floor = os.environ.get("NEMOTRON30_CLIENT_TIMEOUT")
if timeout_floor:
    import http.client
    import socket
    import time

    original_connection_init = http.client.HTTPConnection.__init__
    original_putrequest = http.client.HTTPConnection.putrequest
    original_getresponse = http.client.HTTPConnection.getresponse
    original_response_close = http.client.HTTPResponse.close

    @functools.wraps(original_connection_init)
    def connection_init(self, host, port=None, timeout=socket._GLOBAL_DEFAULT_TIMEOUT,
                        source_address=None, blocksize=8192):
        floor = float(timeout_floor)
        effective = floor if timeout is socket._GLOBAL_DEFAULT_TIMEOUT or timeout is None else max(float(timeout), floor)
        return original_connection_init(self, host, port, effective, source_address, blocksize)

    @functools.wraps(original_putrequest)
    def putrequest(self, *args, **kwargs):
        self._nemotron30_started = time.monotonic()
        return original_putrequest(self, *args, **kwargs)

    @functools.wraps(original_getresponse)
    def getresponse(self, *args, **kwargs):
        response = original_getresponse(self, *args, **kwargs)
        response._nemotron30_started = self._nemotron30_started
        return response

    @functools.wraps(original_response_close)
    def response_close(self):
        started = self.__dict__.pop("_nemotron30_started", None)
        try:
            return original_response_close(self)
        finally:
            path = os.environ.get("NEMOTRON30_CLIENT_DURATIONS")
            if started is not None and path:
                fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
                try:
                    os.write(fd, (json.dumps({"seconds": time.monotonic() - started}) + "\n").encode())
                finally:
                    os.close(fd)

    http.client.HTTPConnection.__init__ = connection_init
    http.client.HTTPConnection.putrequest = putrequest
    http.client.HTTPConnection.getresponse = getresponse
    http.client.HTTPResponse.close = response_close

engine = os.environ.get("NEMOTRON30_LOAD_ENGINE")
if engine in ("vllm", "sglang"):
    if engine == "vllm":
        from vllm.model_executor.layers.quantization import modelopt as quant
        names = ["ModelOptLinearMethod"]
    else:
        from sglang.srt.layers.quantization import modelopt_quant as quant
        names = ["ModelOptNvFp4A16LinearMethod"]
    for cls in [c for _,c in inspect.getmembers(quant, inspect.isclass) if c.__module__ == quant.__name__]:
        if "get_quant_method" not in cls.__dict__:
            continue
        original = cls.get_quant_method
        @functools.wraps(original)
        def get_method(self, layer, prefix, *args, _original=original, **kwargs):
            result = _original(self, layer, prefix, *args, **kwargs)
            if result is not None:
                result._nemotron30_prefix = prefix
            return result
        cls.get_quant_method = get_method
    for name in names:
        cls = getattr(quant, name)
        original = cls.apply
        @functools.wraps(original)
        def apply(self, layer, *args, _original=original, **kwargs):
            result = _original(self, layer, *args, **kwargs)
            if not getattr(self, "_nemotron30_logged", False):
                self._nemotron30_logged = True
                print("NEMOTRON30-NATIVE-DENSE " + json.dumps({
                    "engine": engine, "prefix": getattr(self, "_nemotron30_prefix", getattr(layer, "prefix", None)),
                    "method": type(self).__name__, "spec": str(getattr(self, "spec", "W4A16_NVFP4")),
                    "kernel": type(self.kernel).__name__ if hasattr(self, "kernel") else "apply_fp4_marlin_linear",
                    "weight_dtype": str(layer.weight.dtype), "weight_shape": list(layer.weight.shape),
                    "is_w4a16_nvfp4": getattr(layer, "is_w4a16_nvfp4", engine == "sglang"),
                    "successful_apply": True}), flush=True)
            return result
        cls.apply = apply
