from django.db import transaction
from rest_framework import serializers
from timezone_field.rest_framework import TimeZoneSerializerField

from core.models import Accomplishment
from core.models import Affiliate
from core.models import Affiliation
from core.models import CancelledEvent
from core.models import CheckType
from core.models import Event
from core.models import EventType
from core.models import Faq
from core.models import FaqViewed
from core.models import LeadershipType
from core.models import Location
from core.models import ModernJobTitle
from core.models import Organization
from core.models import Permission
from core.models import PermissionType
from core.models import PracticeArea
from core.models import ProgramArea
from core.models import Project
from core.models import ProjectProgramAreaStatusType
from core.models import ProjectSDGTargetIndicatorXref
from core.models import ProjectStackElementXref
from core.models import ProjectUrl
from core.models import Referrer
from core.models import ReferrerType
from core.models import Sdg
from core.models import SDGTargetIndicator
from core.models import Skill
from core.models import SOCBroad
from core.models import SOCDetailed
from core.models import SOCMajor
from core.models import SOCMinor
from core.models import StackElement
from core.models import StackElementType
from core.models import UrlStatusType
from core.models import UrlType
from core.models import User
from core.models import UserCheck
from core.models import UserEmploymentHistory
from core.models import UserIntakeTargetSkillXref
from core.models import UserPracticeAreaSecondaryXref
from core.models import UserStatusType
from core.models import Win
from core.models import WinType


class CancelledEventSerializer(serializers.ModelSerializer):
    """Used to retrieve cancelled event info"""

    class Meta:
        model = CancelledEvent
        fields = (
            "uuid",
            "event",
            "start_time",
            "cancelled_on",
            "reason",
            "cancelled_by",
        )
        read_only_fields = (
            "uuid",
            "created_at",
            "updated_at",
        )


class PracticeAreaSerializer(serializers.ModelSerializer):
    """Used to retrieve practice area info"""

    class Meta:
        model = PracticeArea
        fields = (
            "uuid",
            "created_at",
            "updated_at",
            "name",
            "description",
            "project_program_area_status_type",
            "leadership_type",
            "icon",
        )
        read_only_fields = (
            "uuid",
            "created_at",
            "updated_at",
        )


class PermissionSerializer(serializers.ModelSerializer):
    """Used to retrieve user permissions"""

    class Meta:
        model = Permission
        fields = (
            "uuid",
            "created_at",
            "updated_at",
            "user",
            "permission_type",
            "project",
            "practice_area",
            "granted",
            "ended",
        )
        read_only_fields = (
            "uuid",
            "created_at",
            "updated_at",
        )


class UserSerializer(serializers.ModelSerializer):
    """Used to retrieve user info"""

    time_zone = TimeZoneSerializerField(use_pytz=False)

    practice_area_secondary = serializers.PrimaryKeyRelatedField(
        many=True, queryset=PracticeArea.objects.all(), required=False
    )

    class Meta:
        model = User
        fields = (
            "uuid",
            "username",
            "created_at",
            "updated_at",
            "email",
            "first_name",
            "last_name",
            "email_gmail",
            "email_preferred",
            "intake_present_job_title",
            "intake_target_job_titles",
            "current_target_job_titles",
            "current_skills",
            "intake_present_skills",
            "current_target_skills",
            "intake_target_skills",
            "referrer",
            "linkedin_account",
            "github_handle",
            "slack_member_id",
            "phone",
            "texting_ok",
            "time_zone",
            "practice_area_primary",
            "practice_area_secondary",
            "practice_area_target_intake",
            "email_cognito",
            "is_active",
            "user_status_type",
        )
        read_only_fields = (
            "uuid",
            "created_at",
            "updated_at",
            "username",
            "email",
        )

    def validate(self, attrs):
        """
        Performs cross-field validation on the payload.

        Prevents primary/secondary practice area conflicts by explicitly raising
        a ValidationError if the primary area is found in the secondary areas list.
        """

        # Get the primary ID from the incoming data or the existing instance
        practice_area_primary = attrs.get(
            "practice_area_primary",
            getattr(self.instance, "practice_area_primary", None),
        )
        practice_area_primary_id = getattr(
            practice_area_primary, "pk", practice_area_primary
        )

        # Get the secondary areas only if they are being updated
        practice_area_secondary = attrs.get("practice_area_secondary")

        if practice_area_primary_id and practice_area_secondary:
            practice_area_secondary_ids = [
                getattr(practice_area, "pk", practice_area)
                for practice_area in practice_area_secondary
            ]

            if practice_area_primary_id in practice_area_secondary_ids:
                # Automatically returns a 400 Bad Request to the client
                raise serializers.ValidationError(
                    {
                        "practice_area_secondary": "A secondary practice area cannot be "
                        "the same as the primary practice area."
                    }
                )
        return attrs

    def update(self, instance, validated_data):
        """
        Overrides the default update to persist the practice_area_secondary Xref table.
        Intercepts secondary practice areas and performs a bulk insert on the Xref table.
        """

        practice_area_secondary = validated_data.pop("practice_area_secondary", None)

        with transaction.atomic():
            # Update the User first. If this fails, the entire transaction rolls back.
            instance = super().update(instance, validated_data)

            # None means the field was omitted from a PATCH.
            # An empty list means explicitly clear the relationship.
            if practice_area_secondary is not None:
                # dict.fromkeys() deduplicates while preserving order
                # (useful for future frontend rankings).
                practice_area_secondary_ids = list(
                    dict.fromkeys(
                        practice_area.pk for practice_area in practice_area_secondary
                    )
                )

                # Clear existing secondary practice_area records
                # (this resets their created_at timestamps and UUIDs).
                UserPracticeAreaSecondaryXref.objects.filter(user=instance).delete()

                # Recreate
                if practice_area_secondary_ids:
                    # ignore_conflicts acts as a final safety net against the model's
                    # unique_user_practice_area_secondary constraint
                    UserPracticeAreaSecondaryXref.objects.bulk_create(
                        [
                            UserPracticeAreaSecondaryXref(
                                user=instance, practice_area_id=practice_area_id
                            )
                            for practice_area_id in practice_area_secondary_ids
                        ],
                        ignore_conflicts=True,
                    )

        return instance


class ProjectSerializer(serializers.ModelSerializer):
    """Used to retrieve project info"""

    sdg_target_indicators = serializers.StringRelatedField(many=True)
    program_areas = serializers.StringRelatedField(many=True)

    class Meta:
        model = Project
        fields = (
            "uuid",
            "name",
            "description",
            "created_at",
            "updated_at",
            "completed_on",
            "github_org",
            "github_primary_repo",
            "hide",
            "project_leads",
            "leadership_type",
            "google_drive",
            "image_logo",
            "image_hero",
            "image_icon",
            "sdg_target_indicators",
            "program_areas",
        )
        read_only_fields = (
            "uuid",
            "created_at",
            "updated_at",
        )


class EventSerializer(serializers.ModelSerializer):
    """Used to retrieve event info"""

    class Meta:
        model = Event
        fields = (
            "uuid",
            "name",
            "start_time",
            "duration_in_min",
            "video_conference_url",
            "additional_info",
            "project",
        )
        read_only_fields = (
            "uuid",
            "created_at",
            "updated_at",
        )


class EventTypeSerializer(serializers.ModelSerializer):
    """Used to retrieve event_type info"""

    class Meta:
        model = EventType
        fields = (
            "uuid",
            "name",
            "description",
        )
        read_only_fields = (
            "uuid",
            "created_at",
            "updated_at",
        )


class AffiliateSerializer(serializers.ModelSerializer):
    """Used to retrieve Sponsor Partner info"""

    class Meta:
        model = Affiliate
        fields = (
            "uuid",
            "name",
            "logo",
            "is_active",
            "url",
            "is_org_sponsor",
            "is_org_partner",
        )
        read_only_fields = (
            "uuid",
            "created_at",
            "updated_at",
        )


class FaqSerializer(serializers.ModelSerializer):
    """Used to retrieve faq info"""

    class Meta:
        model = Faq
        fields = (
            "uuid",
            "question",
            "answer",
            "tool_tip_name",
        )
        read_only_fields = ("uuid", "created_on", "last_updated")


class FaqViewedSerializer(serializers.ModelSerializer):
    """
    Retrieve each date/time the specified FAQ is viewed
    """

    class Meta:
        model = FaqViewed
        fields = (
            "uuid",
            "faq",
            "read",
        )
        read_only_fields = (
            "uuid",
            "faq",
            "read",
        )


class LeadershipTypeSerializer(serializers.ModelSerializer):
    """Used to retrieve leadership_type info"""

    class Meta:
        model = LeadershipType
        fields = (
            "uuid",
            "name",
            "description",
        )
        read_only_fields = ("uuid", "created_at", "updated_at")


class LocationSerializer(serializers.ModelSerializer):
    """Used to retrieve Location info"""

    class Meta:
        model = Location
        fields = (
            "uuid",
            "name",
            "address_line_1",
            "address_line_2",
            "city",
            "state",
            "zip",
            "phone",
            "private",
        )
        read_only_fields = (
            "uuid",
            "created_at",
            "updated_at",
        )


LocationSerializer._declared_fields["zip"] = serializers.CharField(source="zipcode")


class ModernJobTitleSerializer(serializers.ModelSerializer):
    class Meta:
        model = ModernJobTitle
        fields = (
            "uuid",
            "soc_detailed",
            "title",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("uuid", "created_at", "updated_at")


class ProgramAreaSerializer(serializers.ModelSerializer):
    """Used to retrieve program_area info"""

    projects = serializers.StringRelatedField(many=True)

    class Meta:
        model = ProgramArea
        fields = ("uuid", "name", "description", "image", "projects")
        read_only_fields = ("uuid", "created_at", "updated_at")


class SkillSerializer(serializers.ModelSerializer):
    """
    Used to retrieve Skill info
    """

    class Meta:
        model = Skill
        fields = (
            "uuid",
            "name",
        )
        read_only_fields = (
            "uuid",
            "created_at",
            "updated_at",
        )


class StackElementSerializer(serializers.ModelSerializer):
    """Used to retrieve stack element info"""

    class Meta:
        model = StackElement
        fields = (
            "uuid",
            "name",
            "description",
            "url",
            "logo",
            "active",
            "stack_element_type",
        )
        read_only_fields = (
            "uuid",
            "created_at",
            "updated_at",
        )


class PermissionTypeSerializer(serializers.ModelSerializer):
    """
    Used to retrieve each permission_type info
    """

    class Meta:
        model = PermissionType
        fields = ("uuid", "name", "description")
        read_only_fields = (
            "uuid",
            "created_at",
            "updated_at",
        )


class StackElementTypeSerializer(serializers.ModelSerializer):
    """Used to retrieve stack element types"""

    class Meta:
        model = StackElementType
        fields = (
            "uuid",
            "name",
            "description",
        )
        read_only_fields = (
            "uuid",
            "created_at",
            "updated_at",
        )


class SDGSerializer(serializers.ModelSerializer):
    """
    Used to retrieve SDG
    """

    class Meta:
        model = Sdg
        fields = (
            "uuid",
            "name",
            "description",
            "image",
        )
        read_only_fields = (
            "uuid",
            "created_at",
            "updated_at",
        )


class SDGTargetIndicatorSerializer(serializers.ModelSerializer):
    projects = serializers.StringRelatedField(many=True)

    class Meta:
        model = SDGTargetIndicator
        fields = (
            "uuid",
            "sdg",
            "code",
            "description_number",
            "description_text",
            "projects",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("uuid", "created_at", "updated_at")


class AffiliationSerializer(serializers.ModelSerializer):
    """
    Used to retrieve Affiliation
    """

    class Meta:
        model = Affiliation
        fields = (
            "uuid",
            "affiliate",
            "project",
            "created_at",
            "ended",
            "is_sponsor",
            "is_partner",
        )
        read_only_fields = ("uuid", "created_at", "updated_at")


class CheckTypeSerializer(serializers.ModelSerializer):
    """
    Used to retrieve check_type info
    """

    class Meta:
        model = CheckType
        fields = ("uuid", "name", "description")
        read_only_fields = ("uuid", "created_at", "updated_at")


class ProjectProgramAreaStatusTypeSerializer(serializers.ModelSerializer):
    """
    Used to retrieve project/program/area status info
    """

    class Meta:
        model = ProjectProgramAreaStatusType
        fields = ("uuid", "name", "description")
        read_only_fields = ("uuid", "created_at", "updated_at")


class SOCBroadSerializer(serializers.ModelSerializer):
    class Meta:
        model = SOCBroad
        fields = (
            "uuid",
            "created_at",
            "updated_at",
            "soc_minor",
            "occ_code",
            "title",
        )
        read_only_fields = ("uuid", "created_at", "updated_at")


class SOCDetailedSerializer(serializers.ModelSerializer):
    class Meta:
        model = SOCDetailed
        fields = (
            "uuid",
            "soc_broad",
            "occ_code",
            "title",
            "description",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("uuid", "created_at", "updated_at")


class SOCMajorSerializer(serializers.ModelSerializer):
    """Used to retrieve soc_major info"""

    class Meta:
        model = SOCMajor
        fields = ("uuid", "occ_code", "title")
        read_only_fields = ("uuid", "created_at", "updated_at")


class SOCMinorSerializer(serializers.ModelSerializer):
    """Used to retrieve soc_minor info"""

    class Meta:
        model = SOCMinor
        fields = ("uuid", "soc_major", "occ_code", "title")
        read_only_fields = ("uuid", "created_at", "updated_at")


class UrlTypeSerializer(serializers.ModelSerializer):
    """Used to retrieve url_type info"""

    class Meta:
        model = UrlType
        fields = ("uuid", "name", "description")
        read_only_fields = ("uuid", "created_at", "updated_at")


class UserStatusTypeSerializer(serializers.ModelSerializer):
    """Used to retrieve user_status_type info"""

    class Meta:
        model = UserStatusType
        fields = ("uuid", "name", "description")
        read_only_fields = ("uuid", "created_at", "updated_at")


class ReferrerTypeSerializer(serializers.ModelSerializer):
    """Used to retrieve referrer_type info"""

    class Meta:
        model = ReferrerType
        fields = ("uuid", "name", "description")
        read_only_fields = ("uuid", "created_at", "updated_at")


class ReferrerSerializer(serializers.ModelSerializer):
    """Used to retrieve referrer info"""

    class Meta:
        model = Referrer
        fields = (
            "uuid",
            "name",
            "url",
            "referrer_type",
            "contact_name",
            "contact_email",
        )
        read_only_fields = ("uuid", "created_at", "updated_at")


class ProjectUrlSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProjectUrl
        fields = (
            "uuid",
            "project",
            "url_type",
            "name",
            "external_id",
            "url",
            "url_status_type",
        )
        read_only_fields = ("uuid", "created_at", "updated_at")


class ProjectStackElementXrefSerializer(serializers.ModelSerializer):
    project_name = serializers.CharField(source="project.name", read_only=True)
    stack_element_name = serializers.CharField(
        source="stack_element.name", read_only=True
    )

    class Meta:
        model = ProjectStackElementXref
        fields = (
            "uuid",
            "project",
            "project_name",
            "stack_element",
            "stack_element_name",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("uuid", "created_at", "updated_at")


class ProjectSDGTargetIndicatorXrefSerializer(serializers.ModelSerializer):
    """
    Used by the nested /projects/{uuid}/sdg-target-indicators/ routes.
    The project comes from the URL, so clients only send the indicator.
    """

    sdg_target_indicator_code = serializers.CharField(
        source="sdg_target_indicator.code", read_only=True
    )

    class Meta:
        model = ProjectSDGTargetIndicatorXref
        fields = (
            "uuid",
            "project",
            "sdg_target_indicator",
            "sdg_target_indicator_code",
            "ended_on",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("uuid", "project", "created_at", "updated_at")

    def validate_sdg_target_indicator(self, value):
        project = self.context["project"]
        if ProjectSDGTargetIndicatorXref.objects.filter(
            project=project, sdg_target_indicator=value
        ).exists():
            raise serializers.ValidationError(
                "This SDG target indicator is already linked to the project."
            )
        return value


class UserIntakeTargetSkillXrefSerializer(serializers.ModelSerializer):
    skill_name = serializers.CharField(source="skill.name", read_only=True)

    class Meta:
        model = UserIntakeTargetSkillXref
        fields = (
            "uuid",
            "user",
            "skill",
            "skill_name",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("uuid", "created_at", "updated_at")


class UrlStatusTypeSerializer(serializers.ModelSerializer):
    """Used to retrieve url_status_type info"""

    class Meta:
        model = UrlStatusType
        fields = ("uuid", "name", "description", "created_at", "updated_at")
        read_only_fields = ("uuid", "created_at", "updated_at")


class AccomplishmentSerializer(serializers.ModelSerializer):
    """Used to retrieve accomplishment info"""

    class Meta:
        model = Accomplishment
        fields = (
            "uuid",
            "created_at",
            "updated_at",
            "project",
            "title",
            "description",
            "url",
            "accomplished_on",
        )
        read_only_fields = (
            "uuid",
            "created_at",
            "updated_at",
        )


class OrganizationSerializer(serializers.ModelSerializer):
    time_zone = TimeZoneSerializerField(use_pytz=False)

    class Meta:
        model = Organization
        fields = ("uuid", "name", "time_zone", "created_at", "updated_at")
        read_only_fields = ("uuid", "created_at", "updated_at")


class UserCheckSerializer(serializers.ModelSerializer):
    org = serializers.PrimaryKeyRelatedField(
        queryset=Organization.objects.all(),
        required=False,
        allow_null=True,
        default=None,
    )
    project = serializers.PrimaryKeyRelatedField(
        queryset=Project.objects.all(),
        required=False,
        allow_null=True,
        default=None,
    )
    check_type = serializers.PrimaryKeyRelatedField(queryset=CheckType.objects.all())
    result = serializers.BooleanField(required=False, allow_null=True)
    reminder_start = serializers.DateTimeField(required=False, allow_null=True)
    completed_at = serializers.DateTimeField(required=False, allow_null=True)

    class Meta:
        model = UserCheck
        fields = (
            "uuid",
            "created_at",
            "updated_at",
            "user",
            "org",
            "check_type",
            "result",
            "reminder_start",
            "completed_at",
            "project",
        )
        read_only_fields = ("uuid", "created_at", "updated_at")


class UserEmploymentHistorySerializer(serializers.ModelSerializer):
    """Used to retrieve user employment history info"""

    class Meta:
        model = UserEmploymentHistory
        fields = ("uuid", "user", "modern_job_title")
        read_only_fields = ("uuid", "created_at", "updated_at")


class WinSerializer(serializers.ModelSerializer):
    class Meta:
        model = Win
        fields = (
            "uuid",
            "created_at",
            "updated_at",
            "user",
            "practice_areas",
            "teams",
            "description",
            "win_type",
            "can_use_photo",
        )
        read_only_fields = ("uuid", "created_at", "updated_at")


class WinTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = WinType
        fields = ("uuid", "name", "display_text", "created_at", "updated_at")
        read_only_fields = ("uuid", "created_at", "updated_at")
