import json
import math
import random
import string
from django.http import JsonResponse
from django.shortcuts import render
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from .db import DatabaseManager


class RequestValidator:
    @staticmethod
    def parse_json_body(request) -> dict:
        try:
            data = json.loads(request.body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise ValueError("Invalid JSON body.")
        if not isinstance(data, dict):
            raise ValueError("JSON body must be an object.")
        return data

    @staticmethod
    def validate_username(raw_username) -> str:
        if not isinstance(raw_username, str):
            raise ValueError("Username must be a string.")
        username = raw_username.strip().lower()
        if not username:
            raise ValueError("Username is required.")
        if any(ch.isspace() for ch in username):
            raise ValueError("Username cannot contain spaces.")
        return username

    @staticmethod
    def validate_password(raw_password) -> str:
        if not isinstance(raw_password, str) or not raw_password:
            raise ValueError("Password is required and must be a string.")
        return raw_password

    @staticmethod
    def validate_full_name(raw_full_name) -> str:
        if not isinstance(raw_full_name, str):
            raise ValueError("Full name must be a string.")
        full_name = raw_full_name.strip()
        if not full_name:
            raise ValueError("Full name is required.")
        return full_name

    @classmethod
    def validate_login_data(cls, data: dict) -> tuple[str, str]:
        username = cls.validate_username(data.get("username"))
        password = cls.validate_password(data.get("password"))
        return username, password

    @classmethod
    def validate_register_data(cls, data: dict) -> tuple[str, str, str]:
        username = cls.validate_username(data.get("username"))
        password = cls.validate_password(data.get("password"))
        full_name = cls.validate_full_name(data.get("full_name"))
        return username, password, full_name

    @staticmethod
    def extract_token(request) -> str:
        auth_header = request.headers.get("Authorization", "").strip()
        if not auth_header:
            return ""
        parts = auth_header.split()
        if len(parts) == 2 and parts[0].lower() in ("bearer", "token"):
            return parts[1].strip()
        if len(parts) == 1:
            return parts[0].strip()
        return ""

    @staticmethod
    def validate_sum_numbers(raw_a, raw_b) -> tuple[float, float]:
        if raw_a is None or raw_b is None:
            raise ValueError("num1 and num2 are required.")
        if isinstance(raw_a, bool) or isinstance(raw_b, bool):
            raise ValueError("num1 and num2 must be valid numbers.")
        if isinstance(raw_a, str) and not raw_a.strip():
            raise ValueError("num1 and num2 cannot be empty.")
        if isinstance(raw_b, str) and not raw_b.strip():
            raise ValueError("num1 and num2 cannot be empty.")
        try:
            a = float(raw_a)
            b = float(raw_b)
        except (ValueError, TypeError):
            raise ValueError("num1 and num2 must be valid numbers.")
        if not (math.isfinite(a) and math.isfinite(b)):
            raise ValueError("num1 and num2 must be finite numbers.")
        return a, b


class AuthService:
    def __init__(self, db):
        self.db = db

    @staticmethod
    def generate_token(length: int = 32) -> str:
        chars = string.ascii_letters + string.digits
        return "".join(random.choices(chars, k=length))

    def register(self, username: str, password: str, full_name: str) -> dict | None:
        return self.db.create_user(username, password, full_name)

    def login(self, username: str, password: str) -> tuple[dict, str] | None:
        user = self.db.authenticate_user(username, password)
        if not user:
            return None
        token = self.generate_token(32)
        self.db.update_user_token(user["id"], token)
        return user, token

    def verify_token(self, token: str) -> dict | None:
        return self.db.get_user_by_token(token)


db = DatabaseManager()
auth_service = AuthService(db)


class HomePageView(View):
    def get(self, request):
        return render(request, "login/index.html")


@method_decorator(csrf_exempt, name="dispatch")
class BaseAPIView(View):
    service = auth_service

    def http_method_not_allowed(self, request, *args, **kwargs):
        return JsonResponse(
            {"success": False, "error": f"Method {request.method} is not allowed."},
            status=405,
        )


class RegisterAPIView(BaseAPIView):
    def post(self, request):
        try:
            data = RequestValidator.parse_json_body(request)
            username, password, full_name = RequestValidator.validate_register_data(data)
        except ValueError as err:
            return JsonResponse({"success": False, "error": str(err)}, status=400)

        user = self.service.register(username, password, full_name)
        if not user:
            return JsonResponse(
                {"success": False, "error": "Username already exists."},
                status=409,
            )

        return JsonResponse(
            {
                "success": True,
                "message": "User registered successfully.",
                "user": user,
            },
            status=201,
        )


class LoginAPIView(BaseAPIView):
    def post(self, request):
        try:
            data = RequestValidator.parse_json_body(request)
            username, password = RequestValidator.validate_login_data(data)
        except ValueError as err:
            return JsonResponse({"success": False, "error": str(err)}, status=400)

        result = self.service.login(username, password)
        if not result:
            return JsonResponse(
                {"success": False, "error": "Invalid username or password."},
                status=401,
            )

        user, token = result
        return JsonResponse(
            {
                "success": True,
                "message": "Login successful.",
                "token": token,
                "user": user,
            },
            status=200,
        )


class SumAPIView(BaseAPIView):
    def _authenticate(self, request):
        token = RequestValidator.extract_token(request)
        return self.service.verify_token(token)

    def _calculate_response(self, user, raw_a, raw_b, success_status):
        try:
            a, b = RequestValidator.validate_sum_numbers(raw_a, raw_b)
        except ValueError as err:
            return JsonResponse({"success": False, "error": str(err)}, status=400)

        return JsonResponse(
            {
                "success": True,
                "user": user["username"],
                "num1": a,
                "num2": b,
                "sum": a + b,
            },
            status=success_status,
        )

    def get(self, request):
        user = self._authenticate(request)
        if not user:
            return JsonResponse(
                {"success": False, "error": "Unauthorized. Missing or invalid token."},
                status=401,
            )
        return self._calculate_response(
            user,
            request.GET.get("num1"),
            request.GET.get("num2"),
            200,
        )

    def post(self, request):
        user = self._authenticate(request)
        if not user:
            return JsonResponse(
                {"success": False, "error": "Unauthorized. Missing or invalid token."},
                status=401,
            )
        try:
            data = RequestValidator.parse_json_body(request)
        except ValueError as err:
            return JsonResponse({"success": False, "error": str(err)}, status=400)

        return self._calculate_response(
            user,
            data.get("num1"),
            data.get("num2"),
            201,
        )