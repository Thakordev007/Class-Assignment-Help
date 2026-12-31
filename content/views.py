from django.shortcuts import render


def home(request):
    return render(request, "content/home.html")


def services(request):
    return render(request, "placeholder.html", {
        "title": "Our Services",
        "message": "The full services list will be available here soon.",
    })


def pricing(request):
    return render(request, "placeholder.html", {
        "title": "Pricing",
        "message": "Pricing details will be available here soon.",
    })


def faq(request):
    return render(request, "placeholder.html", {
        "title": "Frequently Asked Questions",
        "message": "The complete FAQ will be available here soon.",
    })