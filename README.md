# Django Allauth JWT Authentication

Sistema de autenticación completo con Django, Django Allauth y JWT (JSON Web Tokens), incluyendo login social con Google OAuth 2.0.

## Características Principales

- ✅ Autenticación tradicional con email y contraseña
- ✅ Login social con Google OAuth (OAuth 2.0)
- ✅ Tokens JWT para autenticación stateless
- ✅ Modelo de usuario personalizado basado en UUID
- ✅ Sistema de onboarding con perfil de usuario extendido
- ✅ Verificación opcional de email
- ✅ Conexión automática de cuentas existentes con emails duplicados
- ✅ Interfaz web con JavaScript vanilla (sin frameworks frontend)

## Arquitectura

### Enfoque Híbrido

Este proyecto utiliza un enfoque híbrido que combina:

1. **Sesiones de Django** para el flujo de autenticación social (django-allauth)
2. **JWT Tokens** para todas las llamadas API subsecuentes

### Flujos de Autenticación

#### 1. Login Tradicional (Email/Password)

```
Usuario → Login Form → /api/auth/login/ → JWT Tokens → localStorage
```

- El usuario ingresa email y contraseña
- Backend valida credenciales y retorna tokens JWT
- Frontend guarda tokens en `localStorage`
- Todas las llamadas subsecuentes incluyen el token JWT en el header `Authorization: Bearer <token>`

#### 2. Login Social (Google OAuth)

```
Usuario → Click "Google" → Google OAuth → Callback de Allauth → Sesión Django →
/auth/social/callback/ (JS) → /api/get-tokens/ → JWT Tokens → localStorage
```

1. Usuario hace clic en "Continuar con Google"
2. Redirige a Google para autenticación OAuth
3. Google redirige de vuelta a `/accounts/google/login/callback/`
4. Django Allauth procesa la autenticación y crea una **sesión de Django** (cookies)
5. Adapter personalizado redirige a `/auth/social/callback/` (página HTML con JavaScript)
6. JavaScript llama a `/api/get-tokens/` enviando las cookies de sesión
7. Backend convierte la sesión de Django en tokens JWT
8. Frontend guarda tokens en `localStorage` y elimina dependencia de cookies
9. Usuario es redirigido al home o a completar perfil

**Ventaja de este enfoque:**
- Aprovecha el flujo maduro de django-allauth para social auth (maneja OAuth, callbacks, state, etc.)
- Una vez obtenidos los tokens JWT, la aplicación es 100% stateless
- No requiere configuración de CORS para cookies

### Gestión de Perfiles

- Los usuarios autenticados vía Google deben completar su perfil en `/complete-profile/`
- El campo `User.onboarding_completed` rastrea si el usuario completó el onboarding
- Los usuarios son redirigidos automáticamente hasta completar su perfil

## Tecnologías

### Backend
- **Django 5.2.8** - Framework web
- **django-allauth** - Autenticación social (Google, Microsoft, etc.)
- **djangorestframework** - API REST
- **djangorestframework-simplejwt** - Tokens JWT
- **dj-rest-auth** - Endpoints de autenticación REST
- **python-dotenv** - Variables de entorno

### Base de Datos
- **SQLite** (desarrollo) - Fácilmente reemplazable por PostgreSQL/MySQL en producción

### OAuth Provider
- **Google OAuth 2.0** - Login social con Google

### Frontend
- **JavaScript Vanilla** - Sin frameworks (React, Vue, etc.)
- **HTML5 + CSS3** - Templates renderizados por Django

## Instalación

### Requisitos Previos

- Python 3.10 o superior
- pip (gestor de paquetes de Python)
- Git

### 1. Clonar el repositorio

```bash
git clone https://github.com/tu-usuario/django-allauth-jwt.git
cd django-allauth-jwt
```

### 2. Crear entorno virtual

```bash
python3 -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
```

### 3. Instalar dependencias

```bash
pip install django djangorestframework django-allauth dj-rest-auth djangorestframework-simplejwt python-dotenv
```

O si hay un archivo `requirements.txt`:

```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno

1. Crea un archivo `.env` en la raíz del proyecto:

```bash
touch .env
```

2. Agrega las siguientes variables (reemplaza con tus credenciales reales):

```env
# Google OAuth Credentials
GOOGLE_OAUTH_CLIENT_ID=tu-client-id-aqui.apps.googleusercontent.com
GOOGLE_OAUTH_CLIENT_SECRET=tu-secret-aqui
```

### 5. Configurar Google OAuth

#### Paso 1: Crear proyecto en Google Cloud Console

1. Ve a [Google Cloud Console](https://console.cloud.google.com/)
2. Crea un nuevo proyecto o selecciona uno existente
3. Habilita la **Google+ API** (o People API)

#### Paso 2: Crear credenciales OAuth 2.0

1. Ve a **APIs & Services → Credentials**
2. Haz clic en **Create Credentials → OAuth client ID**
3. Tipo de aplicación: **Web application**
4. Nombre: `Django Allauth JWT` (o el que prefieras)

#### Paso 3: Configurar URIs de redirección

Agrega las siguientes **Authorized redirect URIs**:

```
http://127.0.0.1:8000/accounts/google/login/callback/
```

**IMPORTANTE:**
- Usa `127.0.0.1` NO `localhost` (Google los trata diferente)
- Incluye el puerto `:8000`
- Incluye la barra final `/`

#### Paso 4: Copiar credenciales

1. Copia el **Client ID** y **Client Secret**
2. Pégalos en el archivo `.env` creado anteriormente

### 6. Ejecutar migraciones

```bash
python manage.py migrate
```

Esto creará las tablas necesarias en la base de datos SQLite.

### 7. Crear superusuario

```bash
python manage.py createsuperuser
```

Ingresa email, username y contraseña cuando se te solicite.

### 8. Configurar el Site

Django Allauth requiere que configures el dominio del site:

```bash
python manage.py runserver
```

1. Ve a `http://127.0.0.1:8000/admin/`
2. Inicia sesión con el superusuario
3. Ve a **Sites → Sites**
4. Edita el Site con **ID=1**:
   - **Domain name:** `127.0.0.1:8000`
   - **Display name:** `127.0.0.1:8000`
5. Guarda los cambios

### 9. Configurar Social Application

En el admin de Django (`/admin/socialaccount/socialapp/`):

1. Haz clic en **Add Social Application**
2. Llena el formulario:
   - **Provider:** Google
   - **Name:** Google OAuth
   - **Client id:** (tu Client ID de Google)
   - **Secret key:** (tu Client Secret de Google)
   - **Sites:** Selecciona `127.0.0.1:8000` (muévelo a "Chosen sites")
3. Guarda

**Nota:** Los valores de Client ID y Secret aquí deben coincidir con los del archivo `.env`.

### 10. Listo para usar

```bash
python manage.py runserver
```

Ve a `http://127.0.0.1:8000/` en tu navegador.

## Uso

### Endpoints API

#### Autenticación Tradicional (Email/Password)

| Método | Endpoint | Descripción | Auth Requerida |
|--------|----------|-------------|----------------|
| POST | `/api/auth/registration/` | Registrar nuevo usuario | No |
| POST | `/api/auth/login/` | Login (retorna JWT) | No |
| POST | `/api/auth/logout/` | Logout | Sí (JWT) |
| GET | `/api/auth/user/` | Obtener usuario actual | Sí (JWT) |
| POST | `/api/auth/token/refresh/` | Refresh JWT token | No (requiere refresh token) |

#### Login Social (Google)

| Método | Endpoint | Descripción | Auth Requerida |
|--------|----------|-------------|----------------|
| POST | `/api/get-tokens/` | Convertir sesión Django a JWT | Sí (Session cookies) |

#### Perfil de Usuario

| Método | Endpoint | Descripción | Auth Requerida |
|--------|----------|-------------|----------------|
| GET | `/api/complete-profile/` | Obtener perfil actual | Sí (JWT) |
| POST | `/api/complete-profile/` | Completar/actualizar perfil | Sí (JWT) |

### Páginas Web

| Ruta | Descripción |
|------|-------------|
| `/` | Página de inicio (muestra info del usuario si está logueado) |
| `/login/` | Página de login |
| `/register/` | Página de registro |
| `/complete-profile/` | Completar perfil (solo usuarios con onboarding pendiente) |
| `/auth/social/callback/` | Callback interno para procesar login social |

### Ejemplos de Uso

#### Registro con Email/Password

```javascript
const response = await fetch('/api/auth/registration/', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json'
    },
    body: JSON.stringify({
        email: 'usuario@example.com',
        password1: 'password123',
        password2: 'password123'
    })
});

const data = await response.json();
// Guarda los tokens
localStorage.setItem('access_token', data.access);
localStorage.setItem('refresh_token', data.refresh);
```

#### Login con Email/Password

```javascript
const response = await fetch('/api/auth/login/', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json'
    },
    body: JSON.stringify({
        email: 'usuario@example.com',
        password: 'password123'
    })
});

const data = await response.json();
localStorage.setItem('access_token', data.access);
localStorage.setItem('refresh_token', data.refresh);
localStorage.setItem('user', JSON.stringify(data.user));
```

#### Llamadas autenticadas con JWT

```javascript
const token = localStorage.getItem('access_token');

const response = await fetch('/api/auth/user/', {
    headers: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json'
    }
});

const user = await response.json();
console.log(user);
```

#### Completar Perfil

```javascript
const token = localStorage.getItem('access_token');

const response = await fetch('/api/complete-profile/', {
    method: 'POST',
    headers: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json'
    },
    body: JSON.stringify({
        primary_role: 'developer',
        phone: '+1234567890',
        birth_date: '1990-01-01',
        country: 'US',
        document_type: 'passport',
        document_number: 'ABC123456',
        bio: 'Full stack developer'
    })
});

const data = await response.json();
console.log(data.message); // "¡Perfil completado exitosamente!"
```

## Estructura del Proyecto

```
django_allauth/
├── auth_project/              # App principal de autenticación
│   ├── migrations/           # Migraciones de base de datos
│   ├── models.py            # User y UserProfile models
│   ├── serializers.py       # Serializers de DRF
│   ├── views.py             # Vistas y API endpoints
│   ├── adapters.py          # Adapters personalizados de allauth
│   ├── enums.py             # Enumeraciones (DocumentType, PrimaryRole)
│   └── urls.py              # URLs de la app
├── core/                     # Configuración del proyecto Django
│   ├── settings.py          # Configuración principal
│   ├── urls.py              # URLs principales del proyecto
│   ├── wsgi.py
│   ├── asgi.py
│   └── templates/           # Templates HTML
│       ├── index.html
│       └── auth/
│           ├── login.html
│           ├── register.html
│           ├── complete_profile.html
│           └── social_callback.html
├── venv/                     # Entorno virtual (no en git)
├── db.sqlite3               # Base de datos SQLite (no en git)
├── manage.py                # Comando de Django
├── .env                     # Variables de entorno (no en git)
├── .env.example             # Ejemplo de .env
├── .gitignore
└── README.md
```

## Modelos

### User Model (auth_project.User)

Modelo de usuario personalizado que extiende `AbstractUser`:

```python
class User(AbstractUser):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True)
    onboarding_completed = models.BooleanField(default=False)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']
```

### UserProfile Model (auth_project.UserProfile)

Perfil extendido del usuario:

```python
class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    primary_role = models.CharField(max_length=50, choices=PrimaryRole.choices)
    phone = models.CharField(max_length=20, blank=True)
    birth_date = models.DateField(null=True, blank=True)
    country = models.CharField(max_length=100, blank=True)
    document_type = models.CharField(max_length=20, choices=DocumentType.choices)
    document_number = models.CharField(max_length=50, blank=True)
    bio = models.TextField(max_length=500, blank=True)
```

#### Opciones de `primary_role`:

- `developer` - Desarrollador
- `designer` - Diseñador
- `manager` - Manager
- `other` - Otro

#### Opciones de `document_type`:

- `passport` - Pasaporte
- `id_card` - Cédula de Identidad
- `drivers_license` - Licencia de Conducir
- `other` - Otro

## Configuración Importante

### Settings Clave

```python
# Modelo de usuario personalizado
AUTH_USER_MODEL = "auth_project.User"

# Site ID para django-allauth
SITE_ID = 1

# Adapters personalizados
ACCOUNT_ADAPTER = 'auth_project.adapters.CustomAccountAdapter'
SOCIALACCOUNT_ADAPTER = 'auth_project.adapters.CustomSocialAccountAdapter'

# Configuración de JWT
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=60),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
    'ROTATE_REFRESH_TOKENS': True,
    'BLACKLIST_AFTER_ROTATION': True,
}

# dj-rest-auth
REST_AUTH = {
    'USE_JWT': True,
    'SESSION_LOGIN': True,  # IMPORTANTE: Permite login social con sesiones
}

# Allauth
ACCOUNT_EMAIL_VERIFICATION = 'optional'
ACCOUNT_UNIQUE_EMAIL = True
SOCIALACCOUNT_AUTO_SIGNUP = True
```

### Adapters Personalizados

#### CustomSocialAccountAdapter

- **`pre_social_login()`**: Conecta automáticamente cuentas sociales si el email ya existe
- **`save_user()`**: Extrae información de Google (nombre, foto) y la guarda en sesión
- **`get_login_redirect_url()`**: Redirige a `/auth/social/callback/` después del login social

#### CustomAccountAdapter

- **`get_login_redirect_url()`**:
  - Login social → `/auth/social/callback/`
  - Login normal sin onboarding → `/complete-profile/`
  - Login normal con onboarding → `/` (home)

## Solución de Problemas

### Error: redirect_uri_mismatch

**Causa:** La URI de redirección no coincide con la configurada en Google Cloud Console.

**Solución:**
1. Verifica que el **Site domain** en Django admin sea exactamente `127.0.0.1:8000`
2. Verifica que en Google Cloud Console tengas: `http://127.0.0.1:8000/accounts/google/login/callback/`
3. Accede siempre desde `http://127.0.0.1:8000/` (NO uses `localhost`)
4. Limpia caché del navegador

### Error: Usuario no autenticado después de login con Google

**Causa:** Los tokens JWT no se guardaron correctamente en `localStorage`.

**Solución:**
1. Abre DevTools (F12) → Console
2. Verifica que no haya errores en `/api/get-tokens/`
3. Verifica que `localStorage.getItem('access_token')` retorne un token
4. Si el token es `null`, limpia localStorage: `localStorage.clear()` y vuelve a intentar

### Error: 401 Unauthorized en /api/auth/user/

**Causa:** El token JWT expiró o es inválido.

**Solución:**
1. Verifica que estés enviando el header: `Authorization: Bearer <token>`
2. Intenta refrescar el token con `/api/auth/token/refresh/`
3. Si persiste, vuelve a hacer login

### Error: El usuario es AnonymousUser en /api/get-tokens/

**Causa:** Las cookies de sesión no se están enviando correctamente.

**Solución:**
1. Verifica que `credentials: 'include'` esté en el fetch de JavaScript
2. Verifica que `SessionMiddleware` esté habilitado en `MIDDLEWARE`
3. Verifica que el navegador permita cookies de terceros (si estás usando dominios diferentes)

### No aparece el botón de "Continuar con Google"

**Causa:** La configuración de Google OAuth no está completa.

**Solución:**
1. Verifica que el archivo `.env` tenga las credenciales correctas
2. Verifica que la Social Application esté creada en `/admin/socialaccount/socialapp/`
3. Verifica que el Site esté seleccionado en la Social Application

## Debugging

### Ver logs en consola

El proyecto incluye varios `print()` statements para debugging:

```bash
python manage.py runserver
```

Verás logs como:
```
DEBUG: pre_social_login llamado
Email del social login: usuario@gmail.com
✅ Usuario encontrado: usuario123 (ID: abc-123-def)
→ Redirigiendo a: /auth/social/callback/
```

### Verificar tokens JWT en el navegador

1. Abre DevTools (F12)
2. Ve a **Application → Local Storage → http://127.0.0.1:8000**
3. Deberías ver:
   - `access_token`
   - `refresh_token`
   - `user` (objeto JSON)

### Decodificar tokens JWT

Usa [jwt.io](https://jwt.io/) para decodificar tus tokens y ver el payload:

```json
{
  "token_type": "access",
  "exp": 1234567890,
  "iat": 1234567890,
  "jti": "abc123",
  "user_id": "uuid-del-usuario"
}
```

## Testing

### Crear usuarios de prueba

```bash
python manage.py shell
```

```python
from auth_project.models import User

# Crear usuario normal
user = User.objects.create_user(
    username='testuser',
    email='test@example.com',
    password='testpass123'
)

# Marcar onboarding como completado
user.onboarding_completed = True
user.save()
```

### Probar endpoints con curl

```bash
# Registro
curl -X POST http://127.0.0.1:8000/api/auth/registration/ \
  -H "Content-Type: application/json" \
  -d '{"email":"nuevo@example.com","password1":"pass123","password2":"pass123"}'

# Login
curl -X POST http://127.0.0.1:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"testpass123"}'

# Obtener usuario (reemplaza TOKEN con tu token JWT)
curl http://127.0.0.1:8000/api/auth/user/ \
  -H "Authorization: Bearer TOKEN"
```

## Seguridad

### Consideraciones para Producción

1. **SECRET_KEY**: Cambia el `SECRET_KEY` en `settings.py` y muévelo a variables de entorno
2. **DEBUG**: Cambia `DEBUG = False` en producción
3. **ALLOWED_HOSTS**: Restringe a tus dominios específicos
4. **HTTPS**: Usa HTTPS en producción:
   ```python
   SECURE_SSL_REDIRECT = True
   SESSION_COOKIE_SECURE = True
   CSRF_COOKIE_SECURE = True
   ```
5. **CORS**: Configura CORS correctamente con `django-cors-headers`
6. **Rate Limiting**: Implementa throttling en DRF
7. **Base de datos**: Usa PostgreSQL o MySQL en lugar de SQLite

### Mejores Prácticas

- Nunca commitees el archivo `.env` al repositorio
- Rota tus credenciales OAuth periódicamente
- Implementa blacklisting de tokens JWT al hacer logout
- Valida todos los inputs del usuario
- Implementa logging apropiado

## Próximos Pasos / Roadmap

- [ ] Migrar a Allauth Headless (100% stateless, sin cookies)
- [ ] Implementar refresh automático de tokens antes de expiración
- [ ] Agregar tests unitarios y de integración
- [ ] Agregar más providers OAuth (Microsoft, GitHub, Facebook)
- [ ] Implementar rate limiting / throttling
- [ ] Dockerizar la aplicación
- [ ] Configuración para producción con Gunicorn + Nginx
- [ ] CI/CD pipeline
- [ ] Documentación de API con Swagger/OpenAPI

## Recursos Adicionales

- [Django Allauth Documentation](https://django-allauth.readthedocs.io/)
- [DRF Simple JWT Documentation](https://django-rest-framework-simplejwt.readthedocs.io/)
- [dj-rest-auth Documentation](https://dj-rest-auth.readthedocs.io/)
- [Google OAuth 2.0 Documentation](https://developers.google.com/identity/protocols/oauth2)

## Contribuir

Las contribuciones son bienvenidas. Para cambios grandes, por favor abre un issue primero para discutir qué te gustaría cambiar.

### Pasos para contribuir:

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## Licencia

MIT License - ve el archivo [LICENSE](LICENSE) para más detalles.

## Autor

**Tu Nombre**
- GitHub: [@tu-usuario](https://github.com/tu-usuario)

---

**Proyecto generado con [Claude Code](https://claude.com/claude-code)**
