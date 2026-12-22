"""Bounds on untrusted inputs: names, saved or fetched weather, HTTP bodies, images."""

from __future__ import annotations

import contextlib
import dataclasses
import http.server
import io
import json
import signal
import struct
import tempfile
import threading
import unicodedata
import unittest
import urllib.error
import zlib
from io import BytesIO
from pathlib import Path
from unittest import mock

from PIL import Image, ImageDraw

from codex_pet_weather import weather as weather_module
from codex_pet_weather.atlas import ATLAS_HEIGHT, ATLAS_WIDTH, AtlasError, iter_cells, load_atlas, save_atlas, split_cells
from codex_pet_weather.cli import main
from codex_pet_weather.demo import make_demo_atlas
from codex_pet_weather.effects import weatherize_cell
from codex_pet_weather.weather import fetch_weather, load_weather_json, manual_weather, read_json_url

CONDITIONS = ["clear", "cloud", "rain", "fog", "snow", "storm", "heat", "wind"]
NUMERIC_FIELDS = [
    "temperature_c",
    "precipitation_mm",
    "cloud_cover",
    "wind_speed_kmh",
    "wind_direction_deg",
    "humidity",
    "pressure_hpa",
    "intensity",
]
DRAW_METHODS = ["line", "ellipse", "rectangle", "rounded_rectangle", "arc", "point", "polygon", "pieslice", "chord"]
# Per-cell drawing budget. The positive control below checks that ordinary
# heavy weather stays well under it, so the bound is not vacuous.
CELL_DRAW_BUDGET = 5_000
HOSTILE_INPUT = "Evil\x1b[31mRed\x07\x9b2J\rTail\x7f"


def control_characters(text: str) -> list[str]:
    return [char for char in text if char != "\n" and unicodedata.category(char) == "Cc"]


class _DrawBudgetExceeded(Exception):
    pass


class _RenderTimeout(Exception):
    pass


# Rendering one cell normally takes well under a second; huge coordinates can
# make a single draw call crawl, so time is bounded as well as the call count.
RENDER_SECONDS_LIMIT = 10


def _raise_render_timeout(signum, frame):
    raise _RenderTimeout


@contextlib.contextmanager
def counted_drawing(budget: int):
    counter = {"calls": 0}
    originals = {name: getattr(ImageDraw.ImageDraw, name) for name in DRAW_METHODS if hasattr(ImageDraw.ImageDraw, name)}

    def wrap(original):
        def counted(self, *args, **kwargs):
            counter["calls"] += 1
            if counter["calls"] > budget:
                raise _DrawBudgetExceeded
            return original(self, *args, **kwargs)

        return counted

    with contextlib.ExitStack() as stack:
        for name, original in originals.items():
            stack.enter_context(mock.patch.object(ImageDraw.ImageDraw, name, wrap(original)))
        yield counter


def sample_cell():
    cells = split_cells(make_demo_atlas())
    ref = next(ref for ref in iter_cells() if ref.used and ref.state == "idle")
    return ref, cells[ref]


def saved_weather(**overrides) -> dict:
    payload = {
        "source": "manual",
        "label": "manual",
        "condition": "rain",
        "temperature_c": 12,
        "precipitation_mm": 1,
        "cloud_cover": 50,
        "wind_speed_kmh": 8,
        "wind_direction_deg": 270,
        "humidity": 70,
        "pressure_hpa": 1013,
        "is_day": True,
        "intensity": 0.5,
        "latitude": None,
        "longitude": None,
    }
    payload.update(overrides)
    return payload


def write_weather(directory: str, payload: dict) -> Path:
    path = Path(directory) / "weather.json"
    path.write_text(json.dumps(payload))
    return path


class _Response:
    def __init__(self, body: bytes) -> None:
        self.data = body
        self.position = 0
        self.headers = {"Content-Length": str(len(body))}
        self.status = 200

    def read(self, amount: int | None = -1) -> bytes:
        if amount is None or amount < 0:
            chunk = self.data[self.position :]
        else:
            chunk = self.data[self.position : self.position + amount]
        self.position += len(chunk)
        return chunk

    def __enter__(self) -> "_Response":
        return self

    def __exit__(self, *args: object) -> bool:
        return False

    def getcode(self) -> int:
        return 200


def png_header_only(width: int, height: int) -> bytes:
    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IEND", b"")


class TerminalOutputTests(unittest.TestCase):
    def run_cli(self, argv: list[str]) -> tuple[int | None, str, str]:
        stdout, stderr = io.StringIO(), io.StringIO()
        code: int | None
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            try:
                code = main(argv)
            except SystemExit as exc:
                code = exc.code if isinstance(exc.code, int) else 1
        return code, stdout.getvalue(), stderr.getvalue()

    def test_install_output_has_no_control_characters(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            code, out, _ = self.run_cli(
                ["install", "--codex-home", temporary, "--pet-name", "hostile", "--condition", "fog", "--display-name", HOSTILE_INPUT]
            )
        self.assertEqual(code, 0)
        self.assertEqual(control_characters(out), [])
        self.assertIn("Evil", out)
        self.assertIn("Tail", out)

    def test_installed_pet_metadata_has_no_control_characters(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            code, _, _ = self.run_cli(
                [
                    "install",
                    "--codex-home",
                    temporary,
                    "--pet-name",
                    "hostile",
                    "--condition",
                    "fog",
                    "--display-name",
                    HOSTILE_INPUT,
                    "--description",
                    HOSTILE_INPUT,
                ]
            )
            self.assertEqual(code, 0)
            pet = json.loads((Path(temporary) / "pets" / "hostile" / "pet.json").read_text())
        self.assertEqual(control_characters(pet["displayName"]), [])
        self.assertEqual(control_characters(pet["description"]), [])
        self.assertIn("Red", pet["displayName"])

    def test_install_keeps_ordinary_names_intact(self) -> None:
        # Positive control: printable text, including non-ASCII, is unchanged.
        name = "雨のペット Weather Daemon"
        with tempfile.TemporaryDirectory() as temporary:
            code, out, _ = self.run_cli(
                ["install", "--codex-home", temporary, "--pet-name", "ordinary", "--condition", "fog", "--display-name", name]
            )
            pet = json.loads((Path(temporary) / "pets" / "ordinary" / "pet.json").read_text())
        self.assertEqual(code, 0)
        self.assertIn(name, out)
        self.assertEqual(pet["displayName"], name)

    def test_render_output_from_saved_weather_label_has_no_control_characters(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            path = write_weather(temporary, saved_weather(label=HOSTILE_INPUT))
            output = Path(temporary) / "out.png"
            code, out, _ = self.run_cli(["render", "--weather-json", str(path), "--output", str(output), "--seed", "t"])
        self.assertEqual(code, 0)
        self.assertEqual(control_characters(out), [])
        self.assertIn("Evil", out)

    def test_geocode_error_message_has_no_control_characters(self) -> None:
        with mock.patch.object(weather_module, "read_json_url", return_value={"results": []}):
            code, out, err = self.run_cli(["render", "--place", HOSTILE_INPUT, "--output", "unused.png"])
        self.assertEqual(code, 1)
        self.assertEqual(control_characters(out + err), [])


class WeatherBoundsTests(unittest.TestCase):
    def render_cell_calls(self, state) -> int:
        ref, cell = sample_cell()
        previous = signal.signal(signal.SIGALRM, _raise_render_timeout)
        signal.alarm(RENDER_SECONDS_LIMIT)
        try:
            with counted_drawing(CELL_DRAW_BUDGET) as counter:
                try:
                    weatherize_cell(ref, cell, state, seed="bounded")
                except _DrawBudgetExceeded:
                    self.fail(f"drawing exceeded {CELL_DRAW_BUDGET} calls for {state.condition}")
                except _RenderTimeout:
                    self.fail(f"rendering one cell took over {RENDER_SECONDS_LIMIT}s for {state.condition}")
        finally:
            signal.alarm(0)
            signal.signal(signal.SIGALRM, previous)
        return counter["calls"]

    def test_ordinary_heavy_weather_is_well_under_budget(self) -> None:
        # Positive control for the budget itself: ordinary heavy weather draws
        # particles, and stays well under the bound.
        total = 0
        for condition in CONDITIONS:
            with self.subTest(condition=condition):
                state = manual_weather(condition, precipitation_mm=50, wind_speed_kmh=120, cloud_cover=100, humidity=100, intensity=1)
                calls = self.render_cell_calls(state)
                total += calls
                self.assertLess(calls, CELL_DRAW_BUDGET // 2)
        self.assertGreater(total, 0, "the draw counter saw no drawing at all")

    def test_saved_weather_with_huge_values_stays_bounded(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            for condition in CONDITIONS:
                payload = saved_weather(condition=condition, **{field: 1_000_000_000 for field in NUMERIC_FIELDS})
                with self.subTest(condition=condition):
                    try:
                        state = load_weather_json(write_weather(temporary, payload))
                    except ValueError:
                        continue  # rejecting the file is also acceptable
                    self.render_cell_calls(state)

    def test_saved_weather_with_non_finite_or_negative_values_is_rejected_or_bounded(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            for value in (float("nan"), float("inf"), float("-inf"), -1_000_000_000):
                for field in NUMERIC_FIELDS:
                    for condition in ("rain", "snow", "wind"):
                        payload = saved_weather(condition=condition, **{field: value})
                        with self.subTest(field=field, value=value, condition=condition):
                            try:
                                state = load_weather_json(write_weather(temporary, payload))
                            except ValueError:
                                continue
                            self.render_cell_calls(state)

    def test_saved_weather_with_unknown_condition_or_fields_raises_value_error(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            for payload in (
                saved_weather(condition="lava"),
                {**saved_weather(), "unexpected": 1},
                {key: value for key, value in saved_weather().items() if key != "intensity"},
                saved_weather(precipitation_mm="heavy"),
            ):
                with self.subTest(payload=payload):
                    with self.assertRaises(ValueError):
                        load_weather_json(write_weather(temporary, payload))

    def test_saved_weather_without_coordinates_still_loads(self) -> None:
        # Coordinates are optional in WeatherState, so files that omit them stay valid.
        for omitted in (("latitude",), ("longitude",), ("latitude", "longitude")):
            payload = {key: value for key, value in saved_weather().items() if key not in omitted}
            with self.subTest(omitted=omitted):
                with tempfile.TemporaryDirectory() as temporary:
                    state = load_weather_json(write_weather(temporary, payload))
                for key in omitted:
                    self.assertIsNone(getattr(state, key))

    def test_saved_weather_keeps_ordinary_values(self) -> None:
        # Positive control: valid saved weather round-trips unchanged.
        payload = saved_weather(condition="snow", temperature_c=-4.5, precipitation_mm=2.5, intensity=0.75)
        with tempfile.TemporaryDirectory() as temporary:
            state = load_weather_json(write_weather(temporary, payload))
        self.assertEqual(state.to_json(), payload)

    def test_fetched_weather_with_huge_values_stays_bounded(self) -> None:
        current = {
            "temperature_2m": 1e9,
            "relative_humidity_2m": 1e9,
            "precipitation": 1e9,
            "weather_code": 65,
            "cloud_cover": 1e9,
            "surface_pressure": 1e9,
            "wind_speed_10m": 1e9,
            "wind_direction_10m": 1e9,
            "is_day": 1,
        }
        with mock.patch.object(weather_module, "read_json_url", return_value={"current": current}):
            state = fetch_weather(None, 1.0, 2.0)
        self.render_cell_calls(state)


class HttpBodyLimitTests(unittest.TestCase):
    def test_oversized_response_is_rejected_without_reading_it_all(self) -> None:
        total = 64 * 1024 * 1024
        response = _Response(b" " * total)
        with mock.patch("codex_pet_weather.weather.open_url", return_value=response):
            with self.assertRaises(ValueError):
                read_json_url("https://example.invalid/forecast")
        self.assertLess(response.position, total)

    def test_oversized_response_with_valid_json_prefix_is_rejected(self) -> None:
        # The first megabyte alone is valid JSON, so only the size check can reject it.
        response = _Response(b"{}" + b" " * (2 * 1024 * 1024))
        with mock.patch("codex_pet_weather.weather.open_url", return_value=response):
            with self.assertRaises(ValueError):
                read_json_url("https://example.invalid/forecast")

    def test_deeply_nested_response_raises_value_error(self) -> None:
        response = _Response(b"[" * 200_000)
        with mock.patch("codex_pet_weather.weather.open_url", return_value=response):
            with self.assertRaises(ValueError):
                read_json_url("https://example.invalid/forecast")

    def test_deeply_nested_saved_weather_raises_value_error(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "weather.json"
            path.write_text("[" * 200_000)
            with self.assertRaises(ValueError):
                load_weather_json(path)

    def test_small_response_is_parsed(self) -> None:
        # Positive control.
        response = _Response(json.dumps({"current": {"temperature_2m": 3}}).encode())
        with mock.patch("codex_pet_weather.weather.open_url", return_value=response):
            self.assertEqual(read_json_url("https://example.invalid/forecast"), {"current": {"temperature_2m": 3}})


class _FullDecode(Exception):
    pass


class AtlasDecodeTests(unittest.TestCase):
    def wrong_size_png(self, directory: str) -> Path:
        path = Path(directory) / "wrong.png"
        Image.new("RGBA", (100, 100), (1, 2, 3, 255)).save(path)
        return path

    def test_wrong_size_atlas_is_rejected_before_decoding_pixels(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            path = self.wrong_size_png(temporary)
            with mock.patch.object(Image.Image, "load", side_effect=_FullDecode):
                with self.assertRaises(AtlasError):
                    load_atlas(path)

    def test_validate_command_rejects_wrong_size_before_decoding_pixels(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            path = self.wrong_size_png(temporary)
            stderr = io.StringIO()
            with mock.patch.object(Image.Image, "load", side_effect=_FullDecode), contextlib.redirect_stderr(stderr):
                with self.assertRaises(SystemExit) as raised:
                    main(["validate", str(path)])
        self.assertEqual(raised.exception.code, 1)

    def test_huge_declared_dimensions_raise_atlas_error(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "huge.png"
            path.write_bytes(png_header_only(60_000, 60_000))
            with self.assertRaises(AtlasError):
                load_atlas(path)

    def test_truncated_image_raises_atlas_error(self) -> None:
        buffer = BytesIO()
        Image.new("RGB", (ATLAS_WIDTH, ATLAS_HEIGHT), (1, 2, 3)).save(buffer, "PNG")
        data = buffer.getvalue()
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "truncated.png"
            path.write_bytes(data[: len(data) // 2])
            with self.assertRaises(AtlasError):
                load_atlas(path)

    def test_correct_size_atlas_still_loads(self) -> None:
        # Positive control.
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "atlas.png"
            save_atlas(make_demo_atlas(), path)
            image = load_atlas(path)
        self.assertEqual(image.size, (ATLAS_WIDTH, ATLAS_HEIGHT))
        self.assertEqual(image.mode, "RGBA")


class SavedLabelAndResponseShapeTests(unittest.TestCase):
    ORDINARY_CURRENT = {
        "temperature_2m": 10,
        "relative_humidity_2m": 60,
        "precipitation": 0,
        "weather_code": 3,
        "cloud_cover": 80,
        "surface_pressure": 1010,
        "wind_speed_10m": 5,
        "wind_direction_10m": 200,
        "is_day": 1,
    }

    def geocode_then_forecast(self, name: str):
        responses = iter(
            [
                {"results": [{"name": name, "admin1": None, "country": None, "latitude": 1.0, "longitude": 2.0}]},
                {"current": dict(self.ORDINARY_CURRENT)},
            ]
        )
        return mock.patch.object(weather_module, "read_json_url", side_effect=lambda url: next(responses))

    def test_geocoded_label_is_saved_without_control_characters(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            with self.geocode_then_forecast(HOSTILE_INPUT), contextlib.redirect_stdout(io.StringIO()):
                status = main(["install", "--codex-home", temporary, "--pet-name", "geo", "--place", "somewhere"])
            self.assertEqual(status, 0)
            state = json.loads((Path(temporary) / "pets" / "geo" / "weather-state.json").read_text())
        self.assertEqual(control_characters(state["label"]), [])
        self.assertIn("Evil", state["label"])

    def test_render_state_output_label_has_no_control_characters(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            state_path = Path(temporary) / "state.json"
            with self.geocode_then_forecast(HOSTILE_INPUT), contextlib.redirect_stdout(io.StringIO()):
                status = main(
                    ["render", "--place", "somewhere", "--output", str(Path(temporary) / "out.png"), "--state-output", str(state_path)]
                )
            self.assertEqual(status, 0)
            state = json.loads(state_path.read_text())
        self.assertEqual(control_characters(state["label"]), [])

    def test_loaded_saved_label_has_no_control_characters(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            state = load_weather_json(write_weather(temporary, saved_weather(label=HOSTILE_INPUT)))
        self.assertEqual(control_characters(state.label), [])
        self.assertIn("Tail", state.label)

    def test_place_label_given_with_coordinates_has_no_control_characters(self) -> None:
        with mock.patch.object(weather_module, "read_json_url", return_value={"current": dict(self.ORDINARY_CURRENT)}):
            state = fetch_weather(HOSTILE_INPUT, 1.0, 2.0)
        self.assertEqual(control_characters(state.label), [])
        self.assertIn("Evil", state.label)

    def test_geocoded_ordinary_label_is_unchanged(self) -> None:
        # Positive control.
        with self.geocode_then_forecast("東京 Tokyo"):
            state = fetch_weather("somewhere", None, None)
        self.assertEqual(state.label, "東京 Tokyo")

    def test_malformed_forecast_responses_raise_value_error(self) -> None:
        for response in (
            {},
            {"current": []},
            {"current": "cloudy"},
            {"current": {**self.ORDINARY_CURRENT, "weather_code": float("inf")}},
            {"current": {**self.ORDINARY_CURRENT, "weather_code": float("nan")}},
            {"current": {**self.ORDINARY_CURRENT, "weather_code": "three"}},
            [],
        ):
            with self.subTest(response=response):
                with mock.patch.object(weather_module, "read_json_url", return_value=response):
                    with self.assertRaises(ValueError):
                        fetch_weather(None, 1.0, 2.0)

    def test_malformed_geocode_responses_raise_value_error(self) -> None:
        for response in (
            {"results": [{"name": "x", "latitude": None, "longitude": 2.0}]},
            {"results": [{"name": "x", "latitude": "north", "longitude": 2.0}]},
            {"results": [{"name": "x"}]},
            {"results": ["x"]},
            {"results": "x"},
            [],
        ):
            with self.subTest(response=response):
                with mock.patch.object(weather_module, "read_json_url", return_value=response):
                    with self.assertRaises(ValueError):
                        fetch_weather("somewhere", None, None)

    def test_malformed_response_exits_cleanly_from_the_cli(self) -> None:
        stderr = io.StringIO()
        with mock.patch.object(weather_module, "read_json_url", return_value={"current": []}):
            with contextlib.redirect_stderr(stderr), self.assertRaises(SystemExit) as raised:
                main(["render", "--lat", "1", "--lon", "2", "--output", "unused.png"])
        self.assertEqual(raised.exception.code, 1)
        self.assertIn("codex-pet-weather: error:", stderr.getvalue())


class RedirectTests(unittest.TestCase):
    """Weather requests stay on the address that was asked for."""

    def serve(self, status: int) -> tuple[str, list[str]]:
        seen: list[str] = []

        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self) -> None:
                seen.append(self.path)
                body = b'{"ok": 1}'
                if self.path == "/start" and status != 200:
                    self.send_response(status)
                    self.send_header("Location", "/moved")
                    body = b""
                else:
                    self.send_response(200)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *args: object) -> None:
                pass

        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        return f"http://127.0.0.1:{server.server_port}/start", seen

    def test_redirect_is_reported_and_not_followed(self) -> None:
        for status in (301, 302, 303, 307, 308):
            with self.subTest(status=status):
                url, seen = self.serve(status)
                with self.assertRaises(urllib.error.HTTPError) as raised:
                    read_json_url(url)
                self.assertEqual(raised.exception.code, status)
                self.assertTrue(raised.exception.fp.closed)
                self.assertEqual(seen, ["/start"])

    def test_direct_answer_is_read(self) -> None:
        url, seen = self.serve(200)
        self.assertEqual(read_json_url(url), {"ok": 1})
        self.assertEqual(seen, ["/start"])


class AtlasFormatTests(unittest.TestCase):
    def test_only_the_documented_formats_are_opened(self) -> None:
        atlas = make_demo_atlas()
        with tempfile.TemporaryDirectory() as folder:
            for name, accepted in (("PNG", True), ("WEBP", True), ("TIFF", False), ("BMP", False)):
                with self.subTest(format=name):
                    path = Path(folder) / f"atlas.{name.lower()}"
                    options = {"lossless": True} if name == "WEBP" else {}
                    atlas.save(path, format=name, **options)
                    if accepted:
                        self.assertEqual(load_atlas(path).size, (ATLAS_WIDTH, ATLAS_HEIGHT))
                    else:
                        with self.assertRaises(AtlasError):
                            load_atlas(path)


class HugeIntegerTests(unittest.TestCase):
    def test_integer_too_large_for_a_float_is_a_value_error(self) -> None:
        saved = json.loads(json.dumps(dataclasses.asdict(manual_weather("rain"))))
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "weather.json"
            path.write_text(json.dumps(saved))
            self.assertEqual(load_weather_json(path).condition, "rain")  # Positive control.
            for field in [*NUMERIC_FIELDS, "latitude", "longitude"]:
                with self.subTest(field=field):
                    path.write_text(json.dumps({**saved, field: 10**400}))
                    with self.assertRaisesRegex(ValueError, field):
                        load_weather_json(path)


if __name__ == "__main__":
    unittest.main()
