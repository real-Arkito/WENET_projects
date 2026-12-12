from tkinter import filedialog, messagebox, ttk
from tkintermapview import TkinterMapView
from typing import List, Optional, Tuple
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path
import tkinter as tk
import math

def validate_wgs84(latitude: float, longitude: float) -> None:
    """Validate latitude and longitude ranges in WGS84."""
    if not (-90.0 <= latitude <= 90.0):
        raise ValueError("Latitude must be between -90 and 90.")
    if not (-180.0 <= longitude <= 180.0):
        raise ValueError("Longitude must be between -180 and 180.")

@dataclass(frozen=True)
class Pharmacy:
    """Represents a pharmacy POI with WGS84 coordinates."""
    name: str
    latitude: float
    longitude: float


class GeoCalculator:
    """Geospatial distance calculations on WGS84."""
    EARTH_RADIUS_KM = 6371.0

    @classmethod
    def haversine_distance_km(
        cls, lat1: float, lon1: float, lat2: float, lon2: float
    ) -> float:
        """Calculate great-circle distance between two WGS84 points in km."""
        phi1, phi2 = math.radians(lat1), math.radians(lat2)
        delta_phi = math.radians(lat2 - lat1)
        delta_lambda = math.radians(lon2 - lon1)

        a = (
            math.sin(delta_phi / 2) ** 2
            + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2) ** 2
        )
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        return cls.EARTH_RADIUS_KM * c


class KmlPharmacyRepository:
    """Reads and parses pharmacy points from a KML file."""
    KML_NAMESPACE = {"kml": "http://www.opengis.net/kml/2.2"}

    def __init__(self, kml_path: Path) -> None:
        self.kml_path = kml_path

    def load_pharmacies(self) -> List[Pharmacy]:
        """Parse the KML file and return a list of Pharmacy objects."""
        if not self.kml_path.exists():
            raise FileNotFoundError(f"File not found: {self.kml_path}")

        try:
            tree = ET.parse(self.kml_path)
        except ET.ParseError as err:
            raise ValueError(f"Invalid or corrupted KML file: {err}") from err

        root = tree.getroot()
        pharmacies: List[Pharmacy] = []
        for placemark in root.findall(".//kml:Placemark", self.KML_NAMESPACE):
            pharmacy = self._parse_placemark(placemark)
            if pharmacy:
                pharmacies.append(pharmacy)
        return pharmacies

    def _parse_placemark(self, placemark: ET.Element) -> Optional[Pharmacy]:
        coords_el = placemark.find(".//kml:Point/kml:coordinates", self.KML_NAMESPACE)
        if coords_el is None or not coords_el.text:
            return None

        try:
            parts = coords_el.text.strip().split(",")
            longitude, latitude = float(parts[0]), float(parts[1])
            validate_wgs84(latitude, longitude)
        except (ValueError, IndexError):
            return None

        name = self._extract_name(placemark)
        return Pharmacy(name=name, latitude=latitude, longitude=longitude)

    def _extract_name(self, placemark: ET.Element) -> str:
        name_el = placemark.find("kml:name", self.KML_NAMESPACE)
        if name_el is not None and name_el.text and name_el.text.strip():
            return name_el.text.strip()

        for simple_data in placemark.findall(".//kml:SimpleData", self.KML_NAMESPACE):
            if simple_data.attrib.get("name") == "name" and simple_data.text:
                return simple_data.text.strip()

        return "Anonymous pharmacy"


class PharmacyFinderService:
    """Finds the nearest pharmacy to a given WGS84 coordinate."""

    def __init__(self, pharmacies: List[Pharmacy]) -> None:
        self.pharmacies = pharmacies

    def find_nearest(self, user_lat: float, user_lon: float) -> Tuple[Pharmacy, float]:
        """Return the nearest Pharmacy and its distance in kilometers."""
        validate_wgs84(user_lat, user_lon)
        if not self.pharmacies:
            raise ValueError("No pharmacy found in this file.")

        nearest_pharmacy = min(
            self.pharmacies,
            key=lambda p: GeoCalculator.haversine_distance_km(
                user_lat, user_lon, p.latitude, p.longitude
            ),
        )
        distance_km = GeoCalculator.haversine_distance_km(
            user_lat, user_lon, nearest_pharmacy.latitude, nearest_pharmacy.longitude
        )
        return nearest_pharmacy, distance_km


class NearestPharmacyApp(tk.Tk):
    """Tkinter GUI with embedded OpenStreetMap background."""

    DEFAULT_CENTER = (35.6892, 51.3890)  # Tehran
    DEFAULT_ZOOM = 12
    BBOX_PADDING = 0.005

    def __init__(self) -> None:
        super().__init__()
        self.pharmacies: List[Pharmacy] = []
        self.finder: Optional[PharmacyFinderService] = None
        self._user_marker = None
        self._nearest_marker = None
        self._connection_path = None

        self.title("Nearest Pharmacy Finder")
        self.geometry("920x600")
        self._build_widgets()

    def _build_widgets(self) -> None:
        main_frame = ttk.Frame(self, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Left control panel
        sidebar = ttk.Frame(main_frame, width=280)
        sidebar.pack(side=tk.LEFT, fill=tk.Y)
        sidebar.pack_propagate(False)

        ttk.Button(sidebar, text="Choose KML File", command=self._on_select_file).pack(
            fill=tk.X
        )
        self.status_var = tk.StringVar(value="No KML file loaded.")
        ttk.Label(
            sidebar, textvariable=self.status_var, foreground="gray", wraplength=260
        ).pack(anchor=tk.W, pady=(5, 15))

        ttk.Label(sidebar, text="Latitude (WGS84):").pack(anchor=tk.W)
        self.lat_entry = ttk.Entry(sidebar)
        self.lat_entry.pack(fill=tk.X, pady=(2, 8))

        ttk.Label(sidebar, text="Longitude (WGS84):").pack(anchor=tk.W)
        self.lon_entry = ttk.Entry(sidebar)
        self.lon_entry.pack(fill=tk.X, pady=(2, 12))

        ttk.Button(
            sidebar, text="Find Nearest Pharmacy", command=self._on_find_click
        ).pack(fill=tk.X, pady=(0, 10))

        ttk.Label(
            sidebar,
            text="Tip: Left-click anywhere on the map to pick a location.",
            foreground="#3521CB",
            wraplength=260,
        ).pack(anchor=tk.W, pady=(0, 15))

        self.result_var = tk.StringVar(value="Load a KML file to start.")
        ttk.Label(
            sidebar, textvariable=self.result_var, justify=tk.LEFT, wraplength=260
        ).pack(anchor=tk.W)

        # Right OpenStreetMap widget
        self.map_widget = TkinterMapView(main_frame, corner_radius=0)
        self.map_widget.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        self.map_widget.set_tile_server(
            "https://a.tile.openstreetmap.org/{z}/{x}/{y}.png"
        )
        self.map_widget.set_position(*self.DEFAULT_CENTER)
        self.map_widget.set_zoom(self.DEFAULT_ZOOM)
        self.map_widget.add_left_click_map_command(self._on_map_click)

    def _on_select_file(self) -> None:
        file_path = filedialog.askopenfilename(
            title="Choose KML file",
            filetypes=[("KML Files", "*.kml"), ("All Files", "*.*")],
        )
        if not file_path:
            return

        try:
            kml_path = Path(file_path)
            pharmacies = KmlPharmacyRepository(kml_path).load_pharmacies()
            if not pharmacies:
                messagebox.showwarning("Warning", "No pharmacies found in this file.")
                return

            self.pharmacies = pharmacies
            self.finder = PharmacyFinderService(pharmacies)
            self._draw_all_pharmacies(pharmacies)

            lats = [p.latitude for p in pharmacies]
            lons = [p.longitude for p in pharmacies]
            self.status_var.set(
                f"{kml_path.name} ({len(pharmacies)} pharmacies)\n"
                f"Lat: {min(lats):.4f} to {max(lats):.4f}\n"
                f"Lon: {min(lons):.4f} to {max(lons):.4f}"
            )
            self.result_var.set("Enter coordinates or click on the map.")
        except Exception as err:
            messagebox.showerror("Error", str(err))

    def _draw_all_pharmacies(self, pharmacies: List[Pharmacy]) -> None:
        """Clear previous map items, fit map view to data bounds, and plot all pharmacies."""
        self._clear_all_map_items()

        lats = [p.latitude for p in pharmacies]
        lons = [p.longitude for p in pharmacies]

        self.update_idletasks()
        self.map_widget.fit_bounding_box(
            (max(lats) + self.BBOX_PADDING, min(lons) - self.BBOX_PADDING),
            (min(lats) - self.BBOX_PADDING, max(lons) + self.BBOX_PADDING),
        )

        for pharmacy in pharmacies:
            self.map_widget.set_marker(
                pharmacy.latitude,
                pharmacy.longitude,
                marker_color_circle="#1f77b4",
                marker_color_outside="#0d47a1",
            )

    def _on_map_click(self, coords: Tuple[float, float]) -> None:
        if not self.finder:
            messagebox.showwarning("Warning", "Please choose a KML file first.")
            return

        user_lat, user_lon = coords
        self._run_search(user_lat, user_lon, center_map=False)

    def _on_find_click(self) -> None:
        if not self.finder:
            messagebox.showwarning("Warning", "Please choose a KML file first.")
            return

        try:
            user_lat = float(self.lat_entry.get().strip())
            user_lon = float(self.lon_entry.get().strip())
        except ValueError:
            messagebox.showerror("Invalid Input", "Please enter valid numeric coordinates.")
            return

        self._run_search(user_lat, user_lon, center_map=True)

    def _run_search(self, user_lat: float, user_lon: float, center_map: bool) -> None:
        if not self.finder:
            return

        try:
            nearest, distance_km = self.finder.find_nearest(user_lat, user_lon)
        except ValueError as err:
            messagebox.showerror("Invalid Input", str(err))
            return

        self.lat_entry.delete(0, tk.END)
        self.lat_entry.insert(0, f"{user_lat:.6f}")
        self.lon_entry.delete(0, tk.END)
        self.lon_entry.insert(0, f"{user_lon:.6f}")

        self.result_var.set(
            f"Nearest pharmacy: {nearest.name}\n"
            f"Coordinates: ({nearest.latitude:.6f}, {nearest.longitude:.6f})\n"
            f"Distance: {distance_km:.2f} km ({distance_km * 1000:.0f} m)"
        )
        self._draw_on_map(user_lat, user_lon, nearest, center_map)

    def _draw_on_map(
        self, user_lat: float, user_lon: float, nearest: Pharmacy, center_map: bool
    ) -> None:
        self._clear_selection_overlay()

        self._user_marker = self.map_widget.set_marker(
            user_lat,
            user_lon,
            text="Your Location",
            marker_color_circle="#d62728",
            marker_color_outside="#8c1d1d",
        )
        self._nearest_marker = self.map_widget.set_marker(
            nearest.latitude,
            nearest.longitude,
            text=nearest.name,
            marker_color_circle="#2ca02c",
            marker_color_outside="#1b5e20",
        )
        self._connection_path = self.map_widget.set_path(
            [(user_lat, user_lon), (nearest.latitude, nearest.longitude)],
            color="#d62728",
            width=3,
        )

        if center_map:
            self.map_widget.set_position(user_lat, user_lon)
            self.map_widget.set_zoom(15)

    def _clear_selection_overlay(self) -> None:
        if self._user_marker:
            self._user_marker.delete()
            self._user_marker = None
        if self._nearest_marker:
            self._nearest_marker.delete()
            self._nearest_marker = None
        if self._connection_path:
            self._connection_path.delete()
            self._connection_path = None

    def _clear_all_map_items(self) -> None:
        self.map_widget.delete_all_marker()
        self.map_widget.delete_all_path()
        self._user_marker = None
        self._nearest_marker = None
        self._connection_path = None


if __name__ == "__main__":
    app = NearestPharmacyApp()
    app.mainloop()