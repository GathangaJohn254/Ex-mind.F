"""
Role constants for RBAC
"""
class Roles:
    """Role constants"""
    
    USER = "user"
    VOLUNTEER = "volunteer"
    ADMIN = "admin"
    SUPER_ADMIN = "super_admin"
    
    ROLE_HIERARCHY = {
        'user': ['user'],
        'volunteer': ['user', 'volunteer'],
        'admin': ['user', 'volunteer', 'admin'],
        'super_admin': ['user', 'volunteer', 'admin', 'super_admin']
    }
    
    # Permission strings - defined directly to avoid circular import
    ROLE_PERMISSIONS = {
        'user': [
            "user:view_profile",
            "user:edit_profile",
            "mood:view",
            "mood:create",
            "mood:edit",
            "mood:delete",
            "mood:view_history",
            "journal:view",
            "journal:create",
            "journal:edit",
            "journal:delete",
            "journal:share",
            "booking:view",
            "booking:create",
            "booking:edit",
            "booking:cancel",
            "booking:reschedule",
            "donation:view",
            "donation:create",
            "donation:view_receipt",
            "circle:view",
            "circle:invite",
            "circle:edit_permissions",
            "resource:view",
            "resource:like",
            "resource:save",
            "resource:complete",
        ],
        'volunteer': [
            # All user permissions plus:
            "volunteer:access",
            "volunteer:view_alerts",
            "volunteer:handle_crisis",
            "volunteer:view_history",
            "volunteer:add_notes",
            "crisis:view",
            "crisis:escalate",
            "crisis:resolve",
        ],
        'admin': [
            # All volunteer permissions plus:
            "admin:access",
            "admin:view_users",
            "admin:manage_users",
            "admin:view_reports",
            "admin:generate_reports",
            "admin:view_donations",
            "admin:manage_volunteers",
            "admin:view_audit",
            "resource:create",
            "resource:edit",
            "resource:delete",
        ],
        'super_admin': [
            # All permissions
            "admin:system_config",
        ]
    }
    
    @classmethod
    def get_permissions(cls, role):
        """Get permissions for a role"""
        return cls.ROLE_PERMISSIONS.get(role, [])
    
    @classmethod
    def has_permission(cls, role, permission):
        """Check if role has a specific permission"""
        return permission in cls.get_permissions(role)