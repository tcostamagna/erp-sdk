"""Login por sesión de Django. El frontend usa cookie de sesión + token CSRF."""
from django.contrib.auth import authenticate, login, logout
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView


def datos_usuario(usuario) -> dict:
    return {
        "id": usuario.id,
        "usuario": usuario.username,
        "nombre": usuario.get_full_name() or usuario.username,
        "roles": list(usuario.groups.values_list("name", flat=True)),
        "permisos": sorted(usuario.get_all_permissions()),
        "es_superusuario": usuario.is_superuser,
    }


@method_decorator(ensure_csrf_cookie, name="dispatch")
class CsrfView(APIView):
    """El frontend la llama antes del login para recibir la cookie csrftoken."""

    permission_classes = [AllowAny]

    def get(self, request):
        return Response({"ok": True})


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        usuario = authenticate(
            request,
            username=request.data.get("usuario", ""),
            password=request.data.get("clave", ""),
        )
        if usuario is None or not usuario.is_active:
            return Response({"detail": "Usuario o clave incorrectos."}, status=status.HTTP_400_BAD_REQUEST)
        login(request, usuario)
        return Response(datos_usuario(usuario))


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        logout(request)
        return Response(status=status.HTTP_204_NO_CONTENT)


class YoView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(datos_usuario(request.user))
