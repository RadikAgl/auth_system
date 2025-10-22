from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .permissions import HasAccessFor
from .models import Permission

DOCUMENTS = [
    {"id": 1, "title": "Admin Doc", "owner_id": 1},
    {"id": 2, "title": "User Doc", "owner_id": 2},
]
_next_id = 3


def _find_doc(doc_id: int):
    return next((d for d in DOCUMENTS if d["id"] == doc_id), None)


class DocumentViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated, HasAccessFor("document")]

    def list(self, request):
        has_any = Permission.objects.filter(
            rolepermissionroleuserrole__user=request.user,
            resourcekey="document", actionkey="read", scope="any"
        ).exists()
        data = DOCUMENTS if has_any else [d for d in DOCUMENTS if d["owner_id"] == request.user.id]
        return Response(data)

    def retrieve(self, request, pk=None):
        doc = _find_doc(int(pk))
        if not doc:
            return Response(status=status.HTTP_404_NOT_FOUND)
        self.check_object_permissions(request, type("Obj", (), doc))
        return Response(doc)

    def create(self, request):
        global _next_id
        title = request.data.get("title", "Untitled")
        doc = {"id": _next_id, "title": title, "owner_id": request.user.id}
        _next_id += 1
        DOCUMENTS.append(doc)
        return Response(doc, status=status.HTTP_201_CREATED)

    def partial_update(self, request, pk=None):
        doc = _find_doc(int(pk))
        if not doc:
            return Response(status=status.HTTP_404_NOT_FOUND)
        self.check_object_permissions(request, type("Obj", (), doc))
        doc["title"] = request.data.get("title", doc["title"])
        return Response(doc)

    def destroy(self, request, pk=None):
        doc = _find_doc(int(pk))
        if not doc:
            return Response(status=status.HTTP_404_NOT_FOUND)
        self.check_object_permissions(request, type("Obj", (), doc))
        DOCUMENTS.remove(doc)
        return Response(status=status.HTTP_204_NO_CONTENT)
