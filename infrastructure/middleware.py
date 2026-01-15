class JWTAuthCookieMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Intentamos obtener la cookie 'access_token'
        access_token = request.COOKIES.get('access_token')

        # Si existe y NO hay ya un header de autorización
        if access_token and 'HTTP_AUTHORIZATION' not in request.META:
            # Inyectamos el token en el formato que espera SimpleJWT
            request.META['HTTP_AUTHORIZATION'] = f'Bearer {access_token}'

        response = self.get_response(request)
        return response
