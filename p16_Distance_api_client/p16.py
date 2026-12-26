import math
from dataclasses import dataclass
from typing import Any
import requests


@dataclass(frozen=True)
class Point:
    x: float
    y: float

    def __post_init__(self) -> None:
        if not (math.isfinite(self.x) and math.isfinite(self.y)):
            raise ValueError("Coordinates must be finite numeric values.")


class CoordinateInputReader:
    @staticmethod
    def read_number(prompt: str) -> float:
        while True:
            raw_value = input(prompt).strip()
            try:
                value = float(raw_value)
                if not math.isfinite(value):
                    raise ValueError
                return value
            except ValueError:
                print("Invalid input. Please enter a valid finite number.")

    def read_point(self, label: str) -> Point:
        print(f"\n--- {label} ---")
        x = self.read_number("Enter x: ")
        y = self.read_number("Enter y: ")
        return Point(x=x, y=y)


class DistanceServiceClient:
    def __init__(self, service_url: str, timeout: int = 5) -> None:
        self.service_url = service_url
        self.timeout = timeout

    def calculate_distance(self, point1: Point, point2: Point) -> dict[str, Any]:
        params = {
            "x1": point1.x,
            "y1": point1.y,
            "x2": point2.x,
            "y2": point2.y,
        }
        response = requests.get(self.service_url, params=params, timeout=self.timeout)

        try:
            data = response.json()
        except ValueError as err:
            raise ValueError(
                f"Server did not return valid JSON (HTTP {response.status_code})."
            ) from err

        return {
            "url": response.url,
            "status_code": response.status_code,
            "data": data,
        }


class DistanceClientApp:
    def __init__(self, service_url: str) -> None:
        self.reader = CoordinateInputReader()
        self.client = DistanceServiceClient(service_url)

    def run(self) -> None:
        print("=== Project 16: Python Client for Project 10 Web Service ===")
        point1 = self.reader.read_point("Point 1")
        point2 = self.reader.read_point("Point 2")

        try:
            result = self.client.calculate_distance(point1, point2)
            self._display_result(result)
        except requests.exceptions.ConnectionError:
            print(
                "\nError: Could not connect to the server. Make sure Apache (XAMPP) is running."
            )
        except requests.exceptions.Timeout:
            print("\nError: The request timed out.")
        except ValueError as err:
            print(f"\nError: {err}")

    @staticmethod
    def _display_result(result: dict[str, Any]) -> None:
        print(f"\nRequest URL : {result['url']}")
        print(f"Status Code : {result['status_code']}")

        data = result["data"]
        if result["status_code"] == 200:
            p1 = data["point1"]
            p2 = data["point2"]
            print(f"Point 1     : ({p1['x']}, {p1['y']})")
            print(f"Point 2     : ({p2['x']}, {p2['y']})")
            print(f"Distance    : {data['distance']}")
        else:
            print(f"Server Error: {data.get('error', 'Unknown error')}")


if __name__ == "__main__":
    app = DistanceClientApp("http://localhost/p10/p10.php")
    app.run()