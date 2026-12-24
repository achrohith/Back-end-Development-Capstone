import json
import os
from urllib.request import urlopen

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.http import HttpResponseRedirect
from django.shortcuts import render
from django.urls import reverse

from concert.forms import LoginForm, SignUpForm
from concert.models import Concert, ConcertAttending

SONGS_URL = os.environ.get(
    "SONGS_URL",
    "https://raw.githubusercontent.com/achrohith/Back-End-Development-Songs/main/backend/data/songs.json")
PHOTOS_URL = os.environ.get(
    "PHOTOS_URL",
    "https://raw.githubusercontent.com/achrohith/Back-End-Development-Pictures/main/backend/data/pictures.json")


def fetch_json(url):
    with urlopen(url, timeout=10) as response:
        return json.load(response)


def signup(request):
    message = ""
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        if User.objects.filter(username=username).exists():
            message = "User already exists"
        else:
            user = User.objects.create_user(username=username, password=password)
            login(request, user)
            return HttpResponseRedirect(reverse("index"))
    return render(request, "signup.html", {"form": SignUpForm, "message": message})


def index(request):
    return render(request, "index.html")


def songs(request):
    data = fetch_json(SONGS_URL)
    if isinstance(data, dict):
        data = data["songs"]
    return render(request, "songs.html", {"songs": data})


def photos(request):
    return render(request, "photos.html", {"photos": fetch_json(PHOTOS_URL)})


def login_view(request):
    if request.method == "POST":
        user = authenticate(username=request.POST.get("username"),
                            password=request.POST.get("password"))
        if user:
            login(request, user)
            return HttpResponseRedirect(reverse("index"))
    return render(request, "login.html", {"form": LoginForm})


def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse("login"))


def concerts(request):
    if not request.user.is_authenticated:
        return HttpResponseRedirect(reverse("login"))
    items = []
    for concert in Concert.objects.all():
        record = concert.attendee.filter(user=request.user).first()
        items.append({"concert": concert, "status": record.attending if record else "-"})
    return render(request, "concerts.html", {"concerts": items})


def concert_detail(request, id):
    if not request.user.is_authenticated:
        return HttpResponseRedirect(reverse("login"))
    concert = Concert.objects.get(pk=id)
    record = concert.attendee.filter(user=request.user).first()
    return render(request, "concert_detail.html", {
        "concert_details": concert,
        "status": record.attending if record else "-",
        "attending_choices": ConcertAttending.AttendingChoices.choices})


def concert_attendee(request):
    if not request.user.is_authenticated:
        return HttpResponseRedirect(reverse("index"))
    if request.method == "POST":
        ConcertAttending.objects.update_or_create(
            concert_id=request.POST.get("concert_id"), user=request.user,
            defaults={"attending": request.POST.get("attendee_choice")})
    return HttpResponseRedirect(reverse("concerts"))
