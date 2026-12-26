import json
import math
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from .db import (
    authenticate_user,
    create_user,
    get_user_by_token,
    init_db,
    save_user_token,
)

init_db()


def home_page(request):
    return render(request, "login/index.html")

def parse_json_body(request):
    try:
        data = json.loads(request.body.decode("utf-8"))
        return data if isinstance(data, dict) else None
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None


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


@csrf_exempt
def register_api(request):
    if request.method != "POST":
        return JsonResponse(
            {"success": False, "error": "Only POST method is allowed."},
            status=405,
        )

    data = parse_json_body(request)
    if data is None:
        return JsonResponse(
            {"success": False, "error": "Invalid JSON body."},
            status=400,
        )

    username = str(data.get("username", "")).strip()
    password = str(data.get("password", ""))
    full_name = str(data.get("full_name", "")).strip()

    if not username or not password or not full_name:
        return JsonResponse(
            {"success": False, "error": "username, password and full_name are required."},
            status=400,
        )

    user = create_user(username, password, full_name)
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


@csrf_exempt
def login_api(request):
    if request.method != "POST":
        return JsonResponse(
            {"success": False, "error": "Only POST method is allowed."},
            status=405,
        )

    data = parse_json_body(request)
    if data is None:
        return JsonResponse(
            {"success": False, "error": "Invalid JSON body."},
            status=400,
        )

    username = str(data.get("username", "")).strip()
    password = str(data.get("password", ""))

    if not username or not password:
        return JsonResponse(
            {"success": False, "error": "Username and password are required."},
            status=400,
        )

    user = authenticate_user(username, password)
    if not user:
        return JsonResponse(
            {"success": False, "error": "Invalid username or password."},
            status=401,
        )

    token = save_user_token(user["id"])
    return JsonResponse(
        {
            "success": True,
            "message": "Login successful.",
            "token": token,
            "user": user,
        },
        status=200,
    )


@csrf_exempt
def sum_api(request):
    if request.method not in ("GET", "POST"):
        return JsonResponse(
            {"success": False, "error": "Only GET or POST method is allowed."},
            status=405,
        )

    token = extract_token(request)
    user = get_user_by_token(token)
    if not user:
        return JsonResponse(
            {"success": False, "error": "Unauthorized. Missing or invalid token."},
            status=401,
        )

    if request.method == "GET":
        raw_a = request.GET.get("num1")
        raw_b = request.GET.get("num2")
        success_status = 200
    else:
        data = parse_json_body(request)
        if data is None:
            return JsonResponse(
                {"success": False, "error": "Invalid JSON body."},
                status=400,
            )
        raw_a = data.get("num1")
        raw_b = data.get("num2")
        success_status = 201

    if raw_a is None or raw_b is None or isinstance(raw_a, bool) or isinstance(raw_b, bool):
        return JsonResponse(
            {"success": False, "error": "num1 and num2 are required numbers."},
            status=400,
        )

    try:
        a = float(raw_a)
        b = float(raw_b)
    except (ValueError, TypeError):
        return JsonResponse(
            {"success": False, "error": "num1 and num2 must be valid numbers."},
            status=400,
        )

    if not (math.isfinite(a) and math.isfinite(b)):
        return JsonResponse(
            {"success": False, "error": "num1 and num2 must be finite numbers."},
            status=400,
        )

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
