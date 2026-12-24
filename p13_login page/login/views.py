import json
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from .db import authenticate_user, create_user, init_db

init_db()


def home_page(request):
    return render(request, "login/index.html")


def parse_json_body(request) -> dict:
    try:
        data = json.loads(request.body.decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        raise ValueError("Invalid JSON body.")
    if not isinstance(data, dict):
        raise ValueError("JSON body must be an object.")
    return data


@csrf_exempt
def login_api(request):
    if request.method != "POST":
        return JsonResponse(
            {"success": False, "error": "Only POST method is allowed."},
            status=405,
        )

    try:
        data = parse_json_body(request)
    except ValueError as err:
        return JsonResponse({"success": False, "error": str(err)}, status=400)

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

    return JsonResponse(
        {"success": True, "message": "Login successful.", "user": user},
        status=200,
    )


@csrf_exempt
def register_api(request):
    if request.method != "POST":
        return JsonResponse(
            {"success": False, "error": "Only POST method is allowed."},
            status=405,
        )

    try:
        data = parse_json_body(request)
    except ValueError as err:
        return JsonResponse({"success": False, "error": str(err)}, status=400)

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
        {"success": True, "message": "User registered successfully.", "user": user},
        status=201,
    )