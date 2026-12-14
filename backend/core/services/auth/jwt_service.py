"""
JWT Service - Gestione token JWT.
Separato da AuthService per rispettare il principio DRY (Single Responsibility).

Questo modulo gestisce:
- Creazione access/refresh token
- Validazione token
- Refresh token
- Claims nel token
"""
from datetime import timedelta
from typing import Any

from flask import Flask
from flask_jwt_extended import (
    JWTManager,
    create_access_token,
    create_refresh_token,
    decode_token,
    get_jwt,
    get_jwt_identity,
)


class JWTService:
    """
    Service per la gestione dei token JWT.
    Responsabile solo della creazione e validazione dei token.
    """

    _app: Flask | None = None

    @classmethod
    def init_app(cls, app: Flask):
        """Inizializza il servizio JWT con l'app Flask."""
        cls._app = app
        JWTManager(app)

    @classmethod
    def create_access_token(
        cls,
        identity: str,
        additional_claims: dict[str, Any] | None = None,
        expires_delta: timedelta | None = None
    ) -> str:
        """
        Crea un access token JWT.

        Args:
            identity: Identità dell'utente (userId)
            additional_claims: Claims aggiuntivi da includere nel token
            expires_delta: Durata personalizzata del token

        Returns:
            str: Access token JWT
        """
        if additional_claims is None:
            additional_claims = {}

        return create_access_token(
            identity=identity,
            additional_claims=additional_claims,
            expires_delta=expires_delta
        )

    @classmethod
    def create_refresh_token(cls, identity: str) -> str:
        """
        Crea un refresh token JWT.

        Args:
            identity: Identità dell'utente (userId)

        Returns:
            str: Refresh token JWT
        """
        return create_refresh_token(identity=identity)

    @classmethod
    def decode_token(cls, token: str) -> dict[str, Any]:
        """
        Decodifica e valida un token JWT.

        Args:
            token: Token JWT da decodificare

        Returns:
            Dict contenente i claims del token

        Raises:
            Exception: Se il token è invalido o scaduto
        """
        return decode_token(token)

    @classmethod
    def get_identity(cls) -> str | None:
        """Ottiene l'identità (userId) dal token corrente."""
        return get_jwt_identity()

    @classmethod
    def get_claims(cls) -> dict[str, Any]:
        """Ottiene i claims aggiuntivi dal token corrente."""
        return get_jwt()

    @classmethod
    def get_tenant_id_from_token(cls) -> int | None:
        """Ottiene il tenant_id dai claims del token."""
        claims = get_jwt()
        tenant_id = claims.get('tenant_id')
        if tenant_id:
            try:
                return int(tenant_id)
            except (ValueError, TypeError):
                return None
        return None

    @classmethod
    def get_user_role_from_token(cls) -> str | None:
        """Ottiene il ruolo dell'utente dai claims del token."""
        claims = get_jwt()
        return claims.get('role')

    @classmethod
    def build_user_claims(cls, user) -> dict[str, Any]:
        """
        Costruisce i claims per un utente.

        Args:
            user: Istanza del modello User

        Returns:
            Dict contenente i claims dell'utente
        """
        return {
            'role': user.role,
            'tenant_id': user.tenant_id,
            'email': user.email,
            'is_primary': user.is_primary
        }
