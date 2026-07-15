from django.http import JsonResponse

from .models import Note


def health(request):
    return JsonResponse({"status": "ok"})


def notes(request):
    if request.method == "POST":
        import json
        body = json.loads(request.body or "{}")
        note = Note.objects.create(text=body.get("text", ""))
        return JsonResponse({"id": note.id, "text": note.text}, status=201)
    return JsonResponse([{"id": n.id, "text": n.text} for n in Note.objects.all()], safe=False)
