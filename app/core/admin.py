import functools

from django import forms
from django.contrib import admin
from django.contrib.admin.filters import AllValuesFieldListFilter
from django.contrib.auth.admin import UserAdmin as DefaultUserAdmin
from django.contrib.auth.forms import UserChangeForm as DefaultUserChangeForm
from django.contrib.auth.forms import UserCreationForm as DefaultUserCreationForm
from django.contrib.auth.forms import UsernameField
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils.translation import gettext_lazy as _

from .models import Accomplishment
from .models import Affiliate
from .models import Affiliation
from .models import CheckType
from .models import Event
from .models import EventType
from .models import Faq
from .models import FaqViewed
from .models import LeadershipType
from .models import Location
from .models import ModernJobTitle
from .models import Organization
from .models import PermissionType
from .models import PracticeArea
from .models import ProgramArea
from .models import Project
from .models import ProjectProgramAreaStatusType
from .models import ProjectSDGTargetIndicatorXref
from .models import ProjectStackElementXref
from .models import ProjectUrl
from .models import Referrer
from .models import ReferrerType
from .models import Sdg
from .models import SDGTargetIndicator
from .models import Skill
from .models import SOCBroad
from .models import SOCDetailed
from .models import SOCMajor
from .models import SOCMinor
from .models import StackElement
from .models import StackElementType
from .models import UrlStatusType
from .models import UrlType
from .models import User
from .models import UserCheck
from .models import UserEmploymentHistory
from .models import UserPracticeAreaSecondaryXref
from .models import UserStatusType
from .models import Win
from .models import WinType


class UserCreationForm(DefaultUserCreationForm):
    class Meta(DefaultUserCreationForm.Meta):
        model = User


class UserChangeForm(DefaultUserChangeForm):
    class Meta(DefaultUserCreationForm.Meta):
        model = User
        fields = "__all__"
        field_classes = {"username": UsernameField}


class UserAdminForm(UserChangeForm):
    """
    Overrides UserChangeForm to manage the practice_area_secondary Xref table.

    Renders the secondary practice area selection inline between practice_area_primary
    and practice_area_target_intake.
    """

    practice_area_secondary_virtual = forms.ModelMultipleChoiceField(
        queryset=PracticeArea.objects.all(),
        required=False,
        label="Practice area secondary",
    )

    def __init__(self, *args, **kwargs):
        """
        Overrides the default __init__ to populate the practice_area_secondary Xref table selections.
        """
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields[
                "practice_area_secondary_virtual"
            ].initial = self.instance.practice_area_secondary.all()

    def clean(self):
        """
        Overrides the default clean to validate the form and prevent primary/secondary practice area conflicts.
        """

        cleaned_data = super().clean()

        if "practice_area_primary" in cleaned_data:
            primary = cleaned_data["practice_area_primary"]
        else:
            primary = getattr(self.instance, "practice_area_primary", None)

        secondaries = cleaned_data.get("practice_area_secondary_virtual")

        if primary and secondaries and primary in secondaries:
            raise ValidationError(
                {
                    "practice_area_secondary_virtual": "A practice area cannot be assigned "
                    "as both primary and secondary."
                }
            )

        return cleaned_data

    def _save_secondary_areas(self, user):
        """
        Persists selected secondary practice areas to the Xref table.

        Removes existing bridge records for the target user and performs a bulk insert
        of the newly selected areas within an atomic transaction.
        """
        selected_areas = self.cleaned_data.get("practice_area_secondary_virtual", [])

        with transaction.atomic():
            UserPracticeAreaSecondaryXref.objects.filter(user=user).delete()

            if selected_areas:
                new_xrefs = [
                    UserPracticeAreaSecondaryXref(user=user, practice_area=area)
                    for area in selected_areas
                ]

                # Forces database engines to respect auto_now_add defaults during batch operations.
                UserPracticeAreaSecondaryXref.objects.bulk_create(
                    new_xrefs, ignore_conflicts=True
                )

    def save(self, commit=True):
        """
        Overrides the default save to persist the practice_area_secondary Xref table.

        When called with commit=False (e.g., during uncommitted Admin object creation),
        Xref table persistence is deferred by wrapping Django's native save_m2m hook.
        """

        user = super().save(commit=commit)

        if commit:
            self._save_secondary_areas(user)
        else:
            # References the native save_m2m hook handling standard form fields.
            default_save_m2m = self.save_m2m

            # Wraps the native hook to preserve method metadata across pipelines.
            @functools.wraps(default_save_m2m)
            def new_save_m2m():
                default_save_m2m()
                self._save_secondary_areas(user)

            self.save_m2m = new_save_m2m

        return user


@admin.register(User)
class UserAdmin(DefaultUserAdmin):
    fieldsets = (
        (
            None,
            {
                "fields": (
                    "username",
                    "email",
                    "password",
                )
            },
        ),
        (
            _("Profile"),
            {
                "fields": (
                    "first_name",
                    "last_name",
                    "email_gmail",
                    "email_preferred",
                    "intake_present_job_title",
                    "intake_target_job_titles",
                    "current_target_job_titles",
                    "current_skills",
                    "intake_target_skills",
                    "intake_present_skills",
                    "current_target_skills",
                    "referrer",
                    "linkedin_account",
                    "github_handle",
                    "slack_member_id",
                    "phone",
                    "texting_ok",
                    "time_zone",
                    "practice_area_primary",
                    "practice_area_secondary_virtual",  # Replaces practice_area_secondary due to xref
                    "practice_area_target_intake",
                    "email_cognito",
                    "user_status_type",
                )
            },
        ),
        (
            _("Permissions"),
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                )
            },
        ),
        (
            _("Important_dates"),
            {
                "fields": (
                    "created_at",
                    "updated_at",
                )
            },
        ),
    )
    readonly_fields = ("username", "email", "created_at", "updated_at")
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": (
                    "username",
                    "email",
                    "password",
                    "password2",
                ),
            },
        ),
    )
    list_display = ("username", "is_staff", "is_active")
    list_filter = ("username", "email")

    add_form = UserCreationForm
    form = UserAdminForm


class ProjectSDGTargetIndicatorXrefInline(admin.TabularInline):
    """
    Shows and edits a project's SDG target indicators on the project page
    """

    model = ProjectSDGTargetIndicatorXref
    extra = 1
    autocomplete_fields = ("sdg_target_indicator",)


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "hide",
        "created_at",
        "updated_at",
        "completed_on",
    )
    search_fields = ("name",)
    inlines = (ProjectSDGTargetIndicatorXrefInline,)


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "start_time",
        "duration_in_min",
    )


@admin.register(PracticeArea)
class PracticeAreaAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "description",
        "project_program_area_status_type",
        "leadership_type",
        "icon",
    )


@admin.register(Affiliate)
class AffiliateAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "logo",
        "is_active",
        "url",
        "is_org_sponsor",
        "is_org_partner",
    )


@admin.register(Faq)
class Faq(admin.ModelAdmin):
    list_display = (
        "question",
        "answer",
        "tool_tip_name",
    )


@admin.register(FaqViewed)
class FaqViewed(admin.ModelAdmin):
    list_display = (
        "faq",
        "read",
    )


@admin.register(LeadershipType)
class LeadershipTypeAdmin(admin.ModelAdmin):
    list_display = ("name", "description")


@admin.register(Location)
class Location(admin.ModelAdmin):
    list_display = (
        "name",
        "address_line_1",
        "address_line_2",
        "city",
        "state",
        "zipcode",
        "phone",
    )


@admin.register(ModernJobTitle)
class ModernJobTitleAdmin(admin.ModelAdmin):
    list_display = ("title", "soc_detailed", "created_at")
    search_fields = ("title",)
    list_filter = ("soc_detailed",)


@admin.register(ProgramArea)
class ProgramAreaAdmin(admin.ModelAdmin):
    list_display = ("name", "description", "image")


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "description",
    )

    list_filter = ("name",)


@admin.register(StackElement)
class StackElementAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "description",
        "url",
        "logo",
        "active",
    )


@admin.register(PermissionType)
class PermissionTypeAdmin(admin.ModelAdmin):
    list_display = ("name", "description")


@admin.register(StackElementType)
class StackElementType(admin.ModelAdmin):
    list_display = (
        "name",
        "description",
    )


@admin.register(Sdg)
class SdgAdmin(admin.ModelAdmin):
    list_display = ("name", "description", "image")


@admin.register(SDGTargetIndicator)
class SDGTargetIndicatorAdmin(admin.ModelAdmin):
    list_display = (
        "sdg",
        "code",
        "description_number",
        "created_at",
    )
    search_fields = ("code", "description_number", "sdg__name")
    list_filter = ("sdg",)


@admin.register(Affiliation)
class AffiliationAdmin(admin.ModelAdmin):
    list_display = (
        "affiliate",
        "project",
        "created_at",
        "ended",
        "is_sponsor",
        "is_partner",
    )
    list_filter = ("is_sponsor", "is_partner", "affiliate", "project")


@admin.register(CheckType)
class CheckTypeAdmin(admin.ModelAdmin):
    list_display = ("name", "description")


@admin.register(EventType)
class EventTypeAdmin(admin.ModelAdmin):
    list_display = ("name", "description")


@admin.register(ProjectProgramAreaStatusType)
class ProjectProgramAreaStatusTypeAdmin(admin.ModelAdmin):
    list_display = ("name", "description")


@admin.register(SOCBroad)
class SOCBroadAdmin(admin.ModelAdmin):
    list_display = ("title", "occ_code", "soc_minor")
    list_filter = ("soc_minor",)
    search_fields = ("title", "occ_code")


@admin.register(SOCDetailed)
class SOCDetailedAdmin(admin.ModelAdmin):
    list_display = ("occ_code", "title", "soc_broad", "created_at")
    search_fields = ("occ_code", "title", "soc_broad__title")
    list_filter = ("soc_broad",)


@admin.register(SOCMajor)
class SOCMajorAdmin(admin.ModelAdmin):
    list_display = ("occ_code", "title")


@admin.register(SOCMinor)
class SOCMinorAdmin(admin.ModelAdmin):
    list_display = ("soc_major", "occ_code", "title")


@admin.register(UrlType)
class UrlTypeAdmin(admin.ModelAdmin):
    list_display = ("name", "description")


@admin.register(UserStatusType)
class UserStatusTypeAdmin(admin.ModelAdmin):
    list_display = ("name", "description")


@admin.register(ReferrerType)
class ReferrerTypeAdmin(admin.ModelAdmin):
    list_display = ("name", "description")


@admin.register(Referrer)
class ReferrerAdmin(admin.ModelAdmin):
    list_display = ("name", "url")


@admin.register(ProjectUrl)
class ProjectUrlAdmin(admin.ModelAdmin):
    list_display = (
        "project",
        "url_type",
        "name",
        "external_id",
        "url",
    )


@admin.register(ProjectStackElementXref)
class ProjectStackElementXrefAdmin(admin.ModelAdmin):
    list_display = (
        "project",
        "stack_element",
    )


@admin.register(ProjectSDGTargetIndicatorXref)
class ProjectSDGTargetIndicatorXrefAdmin(admin.ModelAdmin):
    list_display = (
        "project",
        "sdg_target_indicator",
        "ended_on",
    )
    list_filter = ("project",)
    autocomplete_fields = ("project", "sdg_target_indicator")


@admin.register(UrlStatusType)
class UrlStatusTypeAdmin(admin.ModelAdmin):
    list_display = ("name", "description")


@admin.register(Accomplishment)
class AccomplishmentAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "project",
        "accomplished_on",
        "created_at",
    )
    list_filter = ("project", "accomplished_on")


@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ("name", "time_zone")
    search_fields = ("name",)
    list_filter = (("time_zone", AllValuesFieldListFilter),)


@admin.register(UserCheck)
class UserCheckAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "check_type",
        "org",
        "project",
        "result",
        "reminder_start",
        "completed_at",
        "created_at",
    )
    search_fields = ("user__username", "check_type__name", "org__name", "project__name")
    list_filter = ("result", "check_type", "org", "project")


@admin.register(UserEmploymentHistory)
class UserEmploymentHistoryAdmin(admin.ModelAdmin):
    list_display = ("user", "modern_job_title", "created_at")
    search_fields = (
        "modern_job_title__title",
        "user__username",
        "user__email",
    )
    list_filter = ("modern_job_title",)


@admin.register(Win)
class WinAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "description",
        "win_type",
        "can_use_photo",
        "created_at",
        "updated_at",
    )
    list_filter = ("win_type", "can_use_photo", "user")


@admin.register(WinType)
class WinTypeAdmin(admin.ModelAdmin):
    list_display = ("name", "display_text")
