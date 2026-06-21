"""
app/services/admin_common.py
============================
MVC ROLE: **CONTROLLER** helper (backend). Small shared resolvers used by the
admin control-center services to present a user uniformly (display name,
headline, avatar URL, gender) regardless of role. The frontend handles fallback
avatars from (role, gender, avatar_url) — see frontend utils/avatars.js.
"""

from app.models.user import User


def display_name(user: User) -> str | None:
    cp = user.candidate_profile
    if cp:
        return f"{cp.first_name} {cp.last_name}".strip()
    rp = user.recruiter_profile
    if rp:
        return f"{rp.first_name} {rp.last_name}".strip()
    ap = user.admin_profile
    if ap and ap.full_name:
        return ap.full_name
    return None


def candidate_name(user: User) -> str | None:
    """Name from the candidate profile ONLY.

    Used for applicants / matched candidates, who are always candidates. Unlike
    display_name() it never touches recruiter_profile / admin_profile, so when the
    caller has eager-loaded candidate_profile it triggers zero extra queries
    (display_name would lazy-load the other two profiles on a fall-through).
    """
    cp = user.candidate_profile
    if cp:
        return f"{cp.first_name} {cp.last_name}".strip()
    return None


def headline_of(user: User) -> str | None:
    if user.candidate_profile:
        return user.candidate_profile.headline
    if user.recruiter_profile:
        return user.recruiter_profile.position
    return None


def avatar_url_of(user: User) -> str | None:
    """The stored avatar (uploaded path or URL), or None for a fallback."""
    cp = user.candidate_profile
    if cp and cp.profile_picture_url:
        return cp.profile_picture_url
    rp = user.recruiter_profile
    if rp and rp.profile_picture_url:
        return rp.profile_picture_url
    ap = user.admin_profile
    if ap and ap.avatar_path:
        return f"/files/avatars/{ap.avatar_path}"
    return None


def gender_of(user: User) -> str | None:
    if user.candidate_profile:
        return user.candidate_profile.gender
    if user.recruiter_profile:
        return user.recruiter_profile.gender
    if user.admin_profile:
        return user.admin_profile.gender
    return None


def user_summary(user: User) -> dict:
    """Uniform user dict for admin list/detail responses."""
    return {
        "id": user.id,
        "email": user.email,
        "role": user.role,
        "is_active": user.is_active,
        "full_name": display_name(user),
        "headline": headline_of(user),
        "avatar_url": avatar_url_of(user),
        "gender": gender_of(user),
        "created_at": user.created_at,
    }
