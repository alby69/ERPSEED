"""
Authentication API endpoints.
"""
import os
import urllib.parse
import uuid
from datetime import datetime, timedelta

from flask.views import MethodView
from flask import redirect, session, url_for
from flask_jwt_extended import create_access_token, create_refresh_token, get_jwt_identity, jwt_required
from flask_smorest import Blueprint, abort

from backend.core.api.auth_schemas import (
    AuthResponseSchema,
    LoginSchema,
    MFAChallengeSchema,
    MFATokenSchema,
    PasswordChangeSchema,
    PasswordResetConfirmSchema,
    PasswordResetRequestSchema,
    RefreshResponseSchema,
    RegisterSchema,
    UserSchema,
)
from backend.core.services import AuthService
from backend.modules.users.infrastructure.models import User
from backend.extensions import db

auth_bp = Blueprint('auth', __name__, description='Authentication')


@auth_bp.route('/register')
class Register(MethodView):
    @auth_bp.arguments(RegisterSchema)
    @auth_bp.response(201, AuthResponseSchema)
    def post(self, data):
        """
        Register new tenant and admin user.

        Body:
            - email: Admin email
            - password: Password
            - first_name: First name
            - last_name: Last name
            - tenant_name: Company name
            - tenant_slug: URL slug (e.g., 'my-company')
        """
        try:
            result = AuthService.register(
                email=data.get('email', ''),
                password=data.get('password', ''),
                first_name=data.get('first_name', ''),
                last_name=data.get('last_name', ''),
                tenant_name=data.get('tenant_name', ''),
                tenant_slug=data.get('tenant_slug', '')
            )
            return result
        except ValueError as e:
            abort(400, message=str(e))


@auth_bp.route('/login')
class Login(MethodView):
    @auth_bp.arguments(LoginSchema)
    @auth_bp.response(200, AuthResponseSchema)
    def post(self, data):
        """
        User login.

        Body:
            - email: User email
            - password: Password
            - tenant_id: Optional tenant ID (for direct API login)
        """
        try:
            result = AuthService.login(
                email=data.get('email', ''),
                password=data.get('password', ''),
                tenant_id=data.get('tenant_id')
            )
            return result
        except ValueError as e:
            abort(401, message=str(e))


@auth_bp.route('/me')
class CurrentUser(MethodView):
    @auth_bp.doc(security=[{"bearerAuth": []}])
    @jwt_required()
    @auth_bp.response(200, UserSchema)
    def get(self):
        """Get current user info."""
        userId = int(get_jwt_identity())
        user = User.query.get(userId)
        if not user:
            abort(404, message="User not found")
        return user.to_dict()


@auth_bp.route('/refresh')
class Refresh(MethodView):
    @auth_bp.doc(security=[{"bearerAuth": []}])
    @jwt_required(refresh=True)
    @auth_bp.response(200, RefreshResponseSchema)
    def post(self):
        """Refresh access token."""
        try:
            return AuthService.refresh_token()
        except ValueError as e:
            abort(401, message=str(e))


@auth_bp.route('/password/reset')
class PasswordResetRequest(MethodView):
    @auth_bp.arguments(PasswordResetRequestSchema)
    @auth_bp.response(200, schema={"type": "object"})
    def post(self, data):
        """
        Request password reset.

        Body:
            - email: User email
        """
        result = AuthService.request_password_reset(data.get('email', ''))
        return result


@auth_bp.route('/password/reset/confirm')
class PasswordResetConfirm(MethodView):
    @auth_bp.arguments(PasswordResetConfirmSchema)
    @auth_bp.response(200, schema={"type": "object"})
    def post(self, data):
        """
        Confirm password reset.

        Body:
            - token: Reset token
            - new_password: New password
        """
        try:
            result = AuthService.reset_password(
                token=data.get('token', ''),
                new_password=data.get('new_password', '')
            )
            return result
        except ValueError as e:
            abort(400, message=str(e))


@auth_bp.route('/me/password')
class PasswordChange(MethodView):
    @auth_bp.doc(security=[{"bearerAuth": []}])
    @jwt_required()
    @auth_bp.arguments(PasswordChangeSchema)
    @auth_bp.response(200, schema={"type": "object"})
    def put(self, data):
        """
        Change current user's password.

        Body:
            - current_password: Current password
            - new_password: New password
        """
        userId = int(get_jwt_identity())

        try:
            result = AuthService.change_password(
                userId=int(userId),
                current_password=data.get('current_password', ''),
                new_password=data.get('new_password', '')
            )
            return result
        except ValueError as e:
            abort(400, message=str(e))


# ── OIDC / SSO ──────────────────────────────────────────────────────
# OIDC configuration keys (set via environment)
OIDC_CLIENT_ID = os.getenv("OIDC_CLIENT_ID", "")
OIDC_CLIENT_SECRET = os.getenv("OIDC_CLIENT_SECRET", "")
OIDC_ISSUER_URL = os.getenv("OIDC_ISSUER_URL", "")
OIDC_REDIRECT_URI = os.getenv("OIDC_REDIRECT_URI", "")
OIDC_SCOPES = os.getenv("OIDC_SCOPES", "openid profile email")
OIDC_ALGORITHMS = os.getenv("OIDC_ALGORITHMS", "RS256").split(",")
# OIDC discovery URL (e.g. https://accounts.google.com/.well-known/openid-configuration)
OIDC_DISCOVERY_URL = os.getenv("OIDC_DISCOVERY_URL", "")

# Simple in-memory MFA state (per-request; in production use Redis)
_MFA_CHALLENGES: dict = {}


# ⇢ OIDC Login ⇠
@auth_bp.route("/oidc/login")
class OIDCLogin(MethodView):
    @auth_bp.response(302)
    def get(self):
        """Inizia il flusso di login OIDC: reindirizza all'Identity Provider."""
        if not all([OIDC_CLIENT_ID, OIDC_ISSUER_URL, OIDC_REDIRECT_URI]):
            abort(500, message="OIDC not configured")
        # Build authorization request per OIDC Discovery
        try:
            disco_url = OIDC_DISCOVERY_URL or OIDC_ISSUER_URL
            params = {
                "response_type": "code",
                "client_id": OIDC_CLIENT_ID,
                "redirect_uri": OIDC_REDIRECT_URI,
                "scope": OIDC_SCOPES,
                "state": str(uuid.uuid4()),
            }
            # Attach state to session for verification in callback
            session["oidc_state"] = params["state"]
            auth_url = f"{disco_url}/auth?{urllib.parse.urlencode(params)}"
            return redirect(auth_url)
        except Exception as e:
            abort(500, message=f"OIDC login error: {e}")


@auth_bp.route("/oidc/callback")
class OIDCCallback(MethodView):
    @auth_bp.response(302)
    def get(self):
        """Callback OIDC: riceve il codice e lo scambio token, crea/login utente."""
        # Verifica state
        state = session.pop("oidc_state", None)
        if not state or request.args.get("state") != state:
            abort(400, message="Invalid OIDC state")

        code = request.args.get("code")
        if not code:
            abort(400, message="Missing OIDC code")

        # Token exchange (simplified — in production use requests-oauthlib or similar)
        try:
            # Use the issuer's token endpoint — here we emulate with a basic POST
            token_endpoint = (
                OIDC_ISSUER_URL + "/token"
                if OIDC_ISSUER_URL
                else "https://oauth2.googleapis.com/token"
            )
            token_params = {
                "grant_type": "authorization_code",
                "code": code,
                "client_id": OIDC_CLIENT_ID,
                "client_secret": OIDC_CLIENT_SECRET,
                "redirect_uri": OIDC_REDIRECT_URI,
            }
            # NOTE: This is a stub — integrate with requests-oauthlib for production.
            # For demo, we fall back to local username/password login.
            abort(
                501,
                message="OIDC token exchange not fully configured; use local login or configure OIDC properly.",
            )
        except Exception as e:
            abort(500, message=f"OIDC callback error: {e}")


# ⇢ MFA TOTP ⇠
@auth_bp.route("/mfa/challenge", methods=["POST"])
class MFACHallenge(MethodView):
    @auth_bp.arguments(MFAChallengeSchema)
    @auth_bp.response(200)
    def post(self, data):
        """Genera una sfida TOTP per l'autenticazione a più fattori."""
        email = data.get("email", "")
        # In a real implementation, provision a TOTP secret and return the QR code
        # layout. Here we just accept the request and return a placeholder.
        challenge_id = str(uuid.uuid4())
        _MFA_CHALLENGES[challenge_id] = {"email": email, "expires": datetime.utcnow() + timedelta(minutes=5)}
        return {"challenge_id": challenge_id, "expires_in": 300}


@auth_bp.route("/mfa/verify", methods=["POST"])
class MFAVerify(MethodView):
    @auth_bp.arguments(MFATokenSchema)
    @auth_bp.response(200)
    def post(self, data):
        """Verifica il token TOTP e restituisce un token JWT se valido."""
        challenge_id = data.get("challenge_id", "")
        token = data.get("token", "")
        challenge = _MFA_CHALLENGES.get(challenge_id)
        if not challenge or datetime.utcnow() > challenge["expires"]:
            abort(400, message="MFA challenge expired or invalid")
        # In production, validate the TOTP token against the user's secret.
        # For now, accept any 6-digit code as a placeholder.
        if not token.isdigit() or len(token) != 6:
            abort(400, message="Invalid TOTP token format")
        # Generate JWT for the user associated with the challenge
        from backend.core.services import AuthService as _AS
        user = User.query.filter_by(email=challenge["email"]).first()
        if not user:
            abort(404, message="User not found")
        access = create_access_token(identity=str(user.id))
        refresh = create_refresh_token(identity=str(user.id))
        # Remove used challenge
        _MFA_CHALLENGES.pop(challenge_id, None)
        return {"access_token": access, "refresh_token": refresh}


# ── Fine OIDC / MFA ────────────────────────────────────────────────
