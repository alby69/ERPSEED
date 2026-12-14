from flask.views import MethodView
from flask_jwt_extended import get_jwt_identity, jwt_required
from flask_smorest import Blueprint, abort

from backend.core.decorators.decorators import admin_required
from backend.core.middleware.permission import get_user_permissions_summary
from backend.core.schemas.schemas import (
    AdminPasswordResetSchema,
    UserDisplaySchema,
    UserRegisterSchema,
    UserUpdateSchema,
)
from backend.modules.users.infrastructure.models import User
from backend.modules.users.service import get_user_service

blp = Blueprint("users", __name__, description="Operations on users")

user_service = get_user_service()


@blp.route("/permissions")
class UserPermissionsResource(MethodView):
    @blp.doc(security=[{"jwt": []}])
    @jwt_required()
    def get(self):
        """Get role, permissions and field-level masking rules for the authenticated user"""
        user_id = int(get_jwt_identity())
        user = User.query.get(user_id)
        if not user:
            abort(404, message="User not found")
        return get_user_permissions_summary(user)


@blp.route("/registrations")
class UserRegister(MethodView):
    @blp.arguments(UserRegisterSchema)
    @blp.response(201, UserDisplaySchema)
    def post(self, user_data):
        """Register a new user"""
        return user_service.register(
            email=user_data['email'],
            password=user_data['password'],
            first_name=user_data.get('first_name'),
            last_name=user_data.get('last_name'),
            role=user_data.get('role', 'user')
        )


@blp.route("/")
class UserList(MethodView):
    @blp.doc(security=[{"jwt": []}])
    @admin_required()
    @blp.response(200, UserDisplaySchema(many=True))
    def get(self):
        """List all users (Admins only)"""
        items, headers = user_service.get_all(search_fields=['email', 'first_name', 'last_name'])
        return items, 200, headers


@blp.route("/<int:userId>")
class UserResource(MethodView):
    @blp.doc(security=[{"jwt": []}])
    @admin_required()
    @blp.response(200, UserDisplaySchema)
    def get(self, userId):
        """Get user details (Admins only)"""
        return user_service.get_by_id(userId)

    @blp.doc(security=[{"jwt": []}])
    @admin_required()
    @blp.arguments(UserUpdateSchema)
    @blp.response(200, UserDisplaySchema)
    def put(self, update_data, userId):
        """Update user details (Admins only)"""
        return user_service.update(userId, update_data)

    @blp.doc(security=[{"jwt": []}])
    @admin_required()
    @blp.response(204)
    def delete(self, userId):
        """Delete a user (Admins only)"""
        current_userId = get_jwt_identity()
        user_service.delete(userId, current_userId)
        return ""


@blp.route("/<int:userId>/password")
class AdminUserPasswordReset(MethodView):
    @blp.doc(security=[{"jwt": []}])
    @admin_required()
    @blp.arguments(AdminPasswordResetSchema)
    @blp.response(200)
    def put(self, data, userId):
        """Reset a user's password (Admins only)"""
        return {"message": user_service.reset_password(userId, data['new_password'])}
