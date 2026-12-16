from pysimplesoap.server import SoapDispatcher , SOAPHandler
from http.server import HTTPServer
from urllib.parse import urlparse , parse_qs
import math
dispatcher = SoapDispatcher(
    name="TrianglePerimeterService",
    location="http://127.0.0.1:8000/",
    action="http://127.0.0.1:8000/",
    namespace="http://example.com/triangle.wsdl",
    trace=True,
    ns=True,
)


def validate_wgs84_points(points):
    for lat, lon in points:
        if not (-90.0 <= lat <= 90.0):
            raise ValueError(f"Invalid latitude {lat}: must be between -90 and 90.")
        if not (-180.0 <= lon <= 180.0):
            raise ValueError(f"Invalid longitude {lon}: must be between -180 and 180.")
    if len(set(points)) < 3:
        raise ValueError("All three vertices must be distinct points.")


def haversine_km(lat1, lon1, lat2, lon2):
    r = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)

    a = (
        math.sin(dphi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return r * c


def calculate_triangle_perimeter(lat1, lon1, lat2, lon2, lat3, lon3):
    validate_wgs84_points([(lat1, lon1), (lat2, lon2), (lat3, lon3)])

    side_ab = haversine_km(lat1, lon1, lat2, lon2)
    side_bc = haversine_km(lat2, lon2, lat3, lon3)
    side_ca = haversine_km(lat3, lon3, lat1, lon1)

    perimeter_km = side_ab + side_bc + side_ca
    return {
        "perimeter_km": round(perimeter_km, 4),
        "perimeter_m": round(perimeter_km * 1000, 2),
    }


dispatcher.register_function(
    name="calculate_triangle_perimeter",
    fn=calculate_triangle_perimeter,
    returns={"perimeter_km": float, "perimeter_m": float},
    args={"lat1": float,"lon1": float,"lat2": float,"lon2": float,"lat3": float,
          "lon3": float,},
)

class SOAPRequestHandler(SOAPHandler):
    def do_GET(self):
        parsed_path = urlparse(self.path)
        path = parsed_path.path.strip('/')
        query_params = parse_qs(parsed_path.query)
        
        if path == '' and ('wsdl' in query_params or not query_params):
            wsdl_xml = dispatcher.wsdl()  
            self.send_response(200)
            self.send_header('Content-type', 'text/xml; charset=utf-8')
            self.send_header('Content-Length', len(wsdl_xml))
            self.end_headers()
            self.wfile.write(wsdl_xml)
            return
        
        self.send_response(404)
        self.end_headers()

    def do_POST(self):
        data_bytes = self.rfile.read(int(self.headers['content-length']))
        data = data_bytes.decode('utf-8')
        response = dispatcher.dispatch(data)
        self.send_response(200)
        self.send_header('Content-type', 'text/xml; charset=utf-8')
        self.end_headers()
        self.wfile.write(response)


if __name__ == '__main__':
        httpd = HTTPServer(('127.0.0.1', 8000), SOAPRequestHandler)
        print("The GeoPoint SOAP service was running on http://127.0.0.1:8000/.")
        print("For WSDL, go to http://127.0.0.1:8000/?wsdl.")
        httpd.serve_forever()