from uuid import UUID

import pytest
from django.test import Client
from django.urls import reverse
from rest_framework import status

from core.api.serializers import ProgramAreaSerializer
from core.api.serializers import UserEmploymentHistorySerializer
from core.api.serializers import UserSerializer
from core.models import ModernJobTitle
from core.models import Organization
from core.models import Permission
from core.models import PracticeArea
from core.models import ProgramArea
from core.models import ProjectStackElementXref
from core.models import ProjectUrl
from core.models import SDGTargetIndicator
from core.models import SOCBroad
from core.models import SOCDetailed
from core.models import UrlStatusType
from core.models import UserCheck
from core.models import UserEmploymentHistory
from core.models import UserIntakeTargetSkillXref
from core.models import UserPracticeAreaSecondaryXref
from core.models import WinType

pytestmark = pytest.mark.django_db

PERMISSIONS_URL = reverse("permission-list")
PROJECTS_URL = reverse("project-list")
ME_URL = reverse("my_profile")
USER_STATUS_TYPES_URL = reverse("user-status-type-list")
CANCELLED_EVENTS_URL = reverse("cancelled-event-list")
USERS_URL = reverse("user-list")
EVENTS_URL = reverse("event-list")
EVENT_TYPES_URL = reverse("event-type-list")
PRACTICE_AREA_URL = reverse("practice-area-list")
FAQS_URL = reverse("faq-list")
FAQS_VIEWED_URL = reverse("faq-viewed-list")
AFFILIATE_URL = reverse("affiliate-list")
LEADERSHIP_TYPES_URL = reverse("leadership-type-list")
LOCATION_URL = reverse("location-list")
MODERN_JOB_TITLE_URL = reverse("modern-job-title-list")
PROGRAM_AREAS_URL = reverse("program-area-list")
REFERRERS_URL = reverse("referrer-list")
REFERRER_TYPES_URL = reverse("referrer-type-list")
SKILL_URL = reverse("skill-list")
STACK_ELEMENT_URL = reverse("stack-element-list")
PERMISSION_TYPE = reverse("permission-type-list")
PROJECTS_URL = reverse("project-list")
STACK_ELEMENT_TYPE_URL = reverse("stack-element-type-list")
SDG_TARGET_INDICATOR_URL = reverse("sdg-target-indicator-list")
SDGS_URL = reverse("sdg-list")
AFFILIATION_URL = reverse("affiliation-list")
CHECK_TYPE_URL = reverse("check-type-list")
PROJECT_STATUSES_URL = reverse("project-status-list")
PROJECT_URLS_URL = reverse("project-url-list")
SOC_BROAD_URL = reverse("soc-broad-list")
SOC_MAJOR_URL = reverse("soc-major-list")
SOC_MINORS_URL = reverse("soc-minor-list")
SOC_DETAILED_URL = reverse("soc-detailed-list")
URL_TYPE_URL = reverse("url-type-list")
PROJECT_STACK_ELEMENTS_URL = reverse("project-stack-element-list")
URL_STATUS_TYPES_URL = reverse("url-status-type-list")
ACCOMPLISHMENT_URL = reverse("accomplishment-list")
ORGANIZATIONS_URL = reverse("organization-list")
USER_CHECKS_URL = reverse("user-check-list")
USER_EMPLOYMENT_HISTORIES_URL = reverse("user-employment-history-list")
USER_INTAKE_TARGET_SKILLS_URL = reverse("user-intake-target-skill-list")
WIN_URL = reverse("win-list")
WIN_TYPES_URL = reverse("win-type-list")

CREATE_USER_PAYLOAD = {
    "username": "TestUserAPI",
    "password": "testpass",
    # time_zone is required because django_timezone_field doesn't yet support
    # the blank string
    "time_zone": "America/Los_Angeles",
}


@pytest.fixture
def users_url():
    return reverse("user-list")


@pytest.fixture
def user_url(user):
    return reverse("user-detail", args=[user.uuid])


def create_user(django_user_model, **params):
    return django_user_model.objects.create_user(**params)


def test_list_users_fail(client):
    res = client.get(USERS_URL)

    assert res.status_code == status.HTTP_401_UNAUTHORIZED


def test_get_profile(auth_client):
    res = auth_client.get(ME_URL)

    assert res.status_code == status.HTTP_200_OK
    assert res.data["username"] == "TestUser"


def test_get_users(auth_client, django_user_model):
    create_user(django_user_model, username="TestUser2", password="testpass")
    create_user(django_user_model, username="TestUser3", password="testpass")

    res = auth_client.get(USERS_URL)

    assert res.status_code == status.HTTP_200_OK
    assert len(res.data) == 3

    users = django_user_model.objects.all().order_by("created_at")
    serializer = UserSerializer(users, many=True)
    assert res.data == serializer.data


def test_get_single_user(auth_client, user):
    res = auth_client.get(f"{USERS_URL}?email={user.email}")
    assert res.status_code == status.HTTP_200_OK

    res = auth_client.get(f"{USERS_URL}?username={user.username}")
    assert res.status_code == status.HTTP_200_OK


user_actions_test_data = [
    (
        "admin_client",
        "post",
        "users_url",
        CREATE_USER_PAYLOAD,
        status.HTTP_201_CREATED,
    ),
    ("admin_client", "get", "users_url", {}, status.HTTP_200_OK),
    (
        "auth_client",
        "post",
        "users_url",
        CREATE_USER_PAYLOAD,
        status.HTTP_201_CREATED,
    ),
    ("auth_client", "get", "users_url", {}, status.HTTP_200_OK),
    (
        "auth_client",
        "patch",
        "user_url",
        {"first_name": "TestUser2"},
        status.HTTP_200_OK,
    ),
    (
        "auth_client",
        "put",
        "user_url",
        CREATE_USER_PAYLOAD,
        status.HTTP_200_OK,
    ),
    ("auth_client", "delete", "user_url", {}, status.HTTP_204_NO_CONTENT),
    (
        "admin_client",
        "patch",
        "user_url",
        {"first_name": "TestUser2"},
        status.HTTP_200_OK,
    ),
    (
        "admin_client",
        "put",
        "user_url",
        CREATE_USER_PAYLOAD,
        status.HTTP_200_OK,
    ),
    ("admin_client", "delete", "user_url", {}, status.HTTP_204_NO_CONTENT),
    (
        "auth_client2",
        "patch",
        "user_url",
        {"first_name": "TestUser2"},
        status.HTTP_200_OK,
    ),
    (
        "auth_client2",
        "put",
        "user_url",
        CREATE_USER_PAYLOAD,
        status.HTTP_200_OK,
    ),
    ("auth_client2", "delete", "user_url", {}, status.HTTP_204_NO_CONTENT),
]


@pytest.mark.parametrize(
    ("client_name", "action", "endpoint", "payload", "expected_status"),
    user_actions_test_data,
)
def test_user_actions(client_name, action, endpoint, payload, expected_status, request):
    client = request.getfixturevalue(client_name)
    action_fn = getattr(client, action)
    url = request.getfixturevalue(endpoint)
    res = action_fn(url, payload)
    assert res.status_code == expected_status


def test_update_user_intake_fields_success(auth_client, user, practice_area):
    practice_area_secondary = PracticeArea.objects.create(
        name="Secondary Practice Area"
    )

    payload = {
        "intake_present_job_title": "Backend Engineer",
        "intake_target_job_titles": "Staff Engineer",
        "intake_target_skills": "Python",
        "practice_area_primary": practice_area.pk,
        "practice_area_secondary": [practice_area_secondary.pk],
    }

    res = auth_client.patch(
        reverse("user-detail", args=[user.uuid]),
        payload,
    )

    assert res.status_code == status.HTTP_200_OK
    assert res.data["intake_present_job_title"] == "Backend Engineer"
    assert res.data["intake_target_job_titles"] == "Staff Engineer"
    assert res.data["intake_target_skills"] == "Python"
    assert res.data["practice_area_primary"] == practice_area.pk
    assert res.data["practice_area_secondary"] == [practice_area_secondary.pk]


def test_update_user_practice_area_secondary_success(auth_client, user, practice_area):
    """
    Tests that multiple secondary practice areas can be assigned to a user
    and are correctly persisted in the UserPracticeAreaSecondaryXref bridge table.
    """

    practice_area_2 = PracticeArea.objects.create(name="Practice Area 2")

    url = reverse("user-detail", args=[user.uuid])
    payload = {"practice_area_secondary": [practice_area.pk, practice_area_2.pk]}

    res = auth_client.patch(url, payload)

    assert res.status_code == status.HTTP_200_OK, (
        f"Expected 200, got {res.status_code}. Data: {res.data}"
    )
    assert len(res.data["practice_area_secondary"]) == 2
    assert practice_area_2.pk in res.data["practice_area_secondary"]
    assert practice_area.pk in res.data["practice_area_secondary"]

    count = UserPracticeAreaSecondaryXref.objects.filter(user=user).count()
    assert count == 2, f"Expected 2 Xref records, but found {count}."


def test_update_user_practice_area_secondary_deduplication(
    auth_client, user, practice_area
):
    """
    Tests that submitting duplicate practice_area_secondary IDs in the payload
    are gracefully deduplicated by the serializer without throwing a 500 error.
    """
    url = reverse("user-detail", args=[user.uuid])
    # Send the exact same ID twice
    payload = {"practice_area_secondary": [practice_area.pk, practice_area.pk]}

    res = auth_client.patch(url, payload)

    assert res.status_code == status.HTTP_200_OK, (
        f"Expected 200, got {res.status_code}. Data: {res.data}"
    )
    assert "practice_area_secondary" in res.data
    # It should only save and return it once
    assert len(res.data["practice_area_secondary"]) == 1
    assert res.data["practice_area_secondary"] == [practice_area.pk]

    count = UserPracticeAreaSecondaryXref.objects.filter(user=user).count()
    assert count == 1, f"Expected 1 Xref record, but found {count}."


# Failure Scenarios for Secondary Practice Areas
@pytest.mark.parametrize(
    "bad_payload, expected_status",
    [
        ({"practice_area_secondary": "string"}, status.HTTP_400_BAD_REQUEST),
        ({"practice_area_secondary": [99999]}, status.HTTP_400_BAD_REQUEST),
        ({"practice_area_secondary": None}, status.HTTP_400_BAD_REQUEST),
    ],
)
def test_update_user_practice_area_secondary_failures(
    auth_client, user, bad_payload, expected_status
):
    """
    Verifies that the API correctly enforces data integrity at the Serializer level
    before processing business logic.
    """

    url = reverse("user-detail", args=[user.uuid])
    res = auth_client.patch(url, bad_payload, format="json")

    assert res.status_code == expected_status


def test_update_user_secondary_practice_area_mixed_payload(
    auth_client, user, practice_area
):
    """
    Tests that if the payload contains a mix of valid secondary areas and
    one that conflicts with the primary area, the API returns a validation error.
    """

    practice_area_2 = PracticeArea.objects.create(name="Practice Area 2")
    practice_area_3 = PracticeArea.objects.create(name="Practice Area 3")

    url = reverse("user-detail", args=[user.uuid])

    payload = {
        "practice_area_primary": practice_area.pk,
        "practice_area_secondary": [
            practice_area.pk,
            practice_area_2.pk,
            practice_area_3.pk,
        ],
    }

    res = auth_client.patch(url, payload)

    assert res.status_code == status.HTTP_400_BAD_REQUEST
    assert "practice_area_secondary" in res.data


def test_update_user_practice_area_secondary_primary_conflict(
    auth_client, user, practice_area
):
    """
    Tests that if the payload attempts to set a practice area as both
    primary and secondary, the API rejects it with a validation error.
    """

    url = reverse("user-detail", args=[user.uuid])

    payload = {
        "practice_area_primary": practice_area.pk,
        "practice_area_secondary": [practice_area.pk],
    }

    res = auth_client.patch(url, payload)

    assert res.status_code == status.HTTP_400_BAD_REQUEST
    assert "practice_area_secondary" in res.data


def test_update_user_practice_area_secondary_saved_primary_conflict(
    auth_client, user, practice_area
):
    """
    Tests that if incoming secondary practice areas collide with the user's existing
    database primary area (not passed in the PATCH payload), it returns a validation error.
    """

    practice_area_2 = PracticeArea.objects.create(name="Practice Area 2")

    user.practice_area_primary = practice_area
    user.save()

    url = reverse("user-detail", args=[user.uuid])
    payload = {"practice_area_secondary": [practice_area.pk, practice_area_2.pk]}

    res = auth_client.patch(url, payload)

    assert res.status_code == status.HTTP_400_BAD_REQUEST
    assert "practice_area_secondary" in res.data


def test_update_user_practice_area_secondary_empty_list(
    auth_client, user, practice_area
):
    """
    Tests that sending an empty practice_area_secondary payload clears all existing
    secondary practice areas from the bridge table.
    """

    UserPracticeAreaSecondaryXref.objects.create(user=user, practice_area=practice_area)

    practice_area_2 = PracticeArea.objects.create(name="Practice Area 2")
    UserPracticeAreaSecondaryXref.objects.create(
        user=user, practice_area=practice_area_2
    )

    url = reverse("user-detail", args=[user.uuid])
    payload = {"practice_area_secondary": []}
    res = auth_client.patch(url, payload, format="json")

    assert res.status_code == status.HTTP_200_OK
    assert res.data["practice_area_secondary"] == []
    assert UserPracticeAreaSecondaryXref.objects.filter(user=user).count() == 0


def test_update_user_practice_area_secondary_replacement(
    auth_client, user, practice_area
):
    """
    Tests that updating an existing populated secondary list correctly overwrites
    the old bridge records rather than appending or duplicating them.
    """

    practice_area_2 = PracticeArea.objects.create(name="Practice Area 2")
    practice_area_3 = PracticeArea.objects.create(name="Practice Area 3")

    UserPracticeAreaSecondaryXref.objects.create(user=user, practice_area=practice_area)
    UserPracticeAreaSecondaryXref.objects.create(
        user=user, practice_area=practice_area_2
    )

    url = reverse("user-detail", args=[user.uuid])
    payload = {"practice_area_secondary": [practice_area_2.pk, practice_area_3.pk]}

    res = auth_client.patch(url, payload, format="json")

    assert res.status_code == status.HTTP_200_OK
    assert len(res.data["practice_area_secondary"]) == 2
    assert practice_area_2.pk in res.data["practice_area_secondary"]
    assert practice_area_3.pk in res.data["practice_area_secondary"]
    assert not UserPracticeAreaSecondaryXref.objects.filter(
        user=user, practice_area=practice_area
    ).exists()
    assert UserPracticeAreaSecondaryXref.objects.filter(user=user).count() == 2


def test_create_event(auth_client, project):
    """Test that we can create an event"""

    payload = {
        "name": "Test Weekly team meeting",
        "start_time": "18:00:00",
        "duration_in_min": 60,
        "video_conference_url": "https://zoom.com/link",
        "additional_info": "Test description",
        "project": project.uuid,
        "must_attend": [
            {
                "practice_area": "Professional Development",
                "permission_type": "adminProject",
            },
            {"practice_area": "Development", "permission_type": "practiceLeadProject"},
            {"practice_area": "Design", "permission_type": "practiceLeadJrProject"},
        ],
        "should_attend": [
            {"practice_area": "Development", "permission_type": "memberProject"}
        ],
        "could_attend": [
            {"practice_area": "Design", "permission_type": "memberGeneral"}
        ],
    }
    res = auth_client.post(EVENTS_URL, payload)
    assert res.status_code == status.HTTP_201_CREATED
    assert res.data["name"] == payload["name"]


def test_create_cancelled_event(auth_client, event_all, user):
    payload = {
        "event": event_all.uuid,
        "start_time": "2026-08-14T18:00:00Z",
        "cancelled_on": "2026-08-14T17:00:00Z",
        "reason": "Test cancellation",
        "cancelled_by": user.uuid,
    }

    res = auth_client.post(CANCELLED_EVENTS_URL, payload)

    assert res.status_code == status.HTTP_201_CREATED
    assert res.data["event"] == event_all.uuid
    assert res.data["cancelled_on"] == payload["cancelled_on"]
    assert res.data["reason"] == payload["reason"]
    assert res.data["cancelled_by"] == user.uuid
    assert res.data["start_time"] == payload["start_time"]


def test_create_event_type(auth_client):
    payload = {"name": "Test Event Type", "description": "Test Event Type Description"}
    res = auth_client.post(EVENT_TYPES_URL, payload)
    assert res.status_code == status.HTTP_201_CREATED
    assert res.data["name"] == payload["name"]


def test_create_affiliate(auth_client):
    payload = {
        "name": "Test Partner",
        "logo": "http://www.logourl.com",
        "is_active": True,
        "url": "http://www.testurl.org",
        "is_org_sponsor": True,
        "is_org_partner": True,
    }
    res = auth_client.post(AFFILIATE_URL, payload)
    assert res.status_code == status.HTTP_201_CREATED


def test_create_practice_area(auth_client, leadership_type, project_status):
    payload = {
        "name": "Test API for creating practice area",
        "description": "See name.  Description is optional.",
        "icon": "https://example.com/icon.png",
        "leadership_type": leadership_type.pk,
        "project_program_area_status_type": project_status.pk,
    }

    res = auth_client.post(PRACTICE_AREA_URL, payload)

    assert res.status_code == status.HTTP_201_CREATED
    assert res.data["name"] == payload["name"]
    assert res.data["description"] == payload["description"]
    assert res.data["icon"] == payload["icon"]
    assert res.data["leadership_type"] == leadership_type.pk
    assert res.data["project_program_area_status_type"] == project_status.pk


def test_create_faq(auth_client):
    payload = {
        "question": "How do I work on an issue",
        "answer": "See CONTRIBUTING.md",
        "tool_tip_name": "How to work on an issue",
    }
    res = auth_client.post(FAQS_URL, payload)
    assert res.status_code == status.HTTP_201_CREATED
    assert res.data["question"] == payload["question"]


def test_get_faq_viewed(auth_client, faq_viewed):
    """test retrieving faq_viewed"""

    res = auth_client.get(FAQS_VIEWED_URL)

    assert res.data[0]["faq"] == faq_viewed.faq.pk
    assert res.data[0]["read"] == faq_viewed.read


def test_create_leadership_type(auth_client):
    """Test that we can create a leadership_type"""

    payload = {
        "name": "Create leadership_type test",
        "description": "Create leadership_type test description",
    }
    res = auth_client.post(LEADERSHIP_TYPES_URL, payload)
    assert res.status_code == status.HTTP_201_CREATED
    assert res.data["name"] == payload["name"]
    assert res.data["description"] == payload["description"]


def test_project_leadership_type_relationship(auth_client, project_1, leadership_type):
    res = auth_client.patch(
        reverse("project-detail", args=[project_1.pk]),
        {"leadership_type": leadership_type.pk},
    )
    assert res.status_code == status.HTTP_200_OK

    res = auth_client.get(PROJECTS_URL)
    assert res.data[0]["leadership_type"] == leadership_type.pk


def test_create_location(auth_client):
    """Test that we can create a location"""

    payload = {
        "name": "Test Hack for L.A. HQ",
        "address_line_1": "123 Hacker Way",
        "address_line_2": "Suite 456",
        "city": "Los Angeles",
        "state": "CA",
        "zip": "90210",
    }
    res = auth_client.post(LOCATION_URL, payload)
    assert res.status_code == status.HTTP_201_CREATED


def test_list_modern_job_titles(auth_client, modern_job_title):
    res = auth_client.get(MODERN_JOB_TITLE_URL)

    assert res.status_code == status.HTTP_200_OK
    assert len(res.data) == 1
    assert res.data[0]["title"] == modern_job_title.title
    assert res.data[0]["soc_detailed"] == modern_job_title.soc_detailed.pk


def test_retrieve_modern_job_title(auth_client, modern_job_title):
    url = f"{MODERN_JOB_TITLE_URL}{modern_job_title.pk}/"
    res = auth_client.get(url)

    assert res.status_code == status.HTTP_200_OK
    assert res.data["uuid"] == str(modern_job_title.pk)
    assert res.data["title"] == modern_job_title.title
    assert res.data["soc_detailed"] == modern_job_title.soc_detailed.pk


def test_create_modern_job_title(auth_client, soc_detailed):
    payload = {
        "soc_detailed": soc_detailed.pk,
        "title": "Backend Engineer",
    }

    res = auth_client.post(MODERN_JOB_TITLE_URL, payload)
    assert res.status_code == status.HTTP_201_CREATED

    created = ModernJobTitle.objects.get(uuid=res.data["uuid"])
    assert created.title == payload["title"]
    assert created.soc_detailed == soc_detailed


def test_update_modern_job_title(auth_client, modern_job_title):
    url = f"{MODERN_JOB_TITLE_URL}{modern_job_title.pk}/"

    payload = {
        "soc_detailed": modern_job_title.soc_detailed.pk,
        "title": "UPDATED TITLE",
    }

    res = auth_client.put(url, payload)
    assert res.status_code == status.HTTP_200_OK

    modern_job_title.refresh_from_db()
    assert modern_job_title.title == "UPDATED TITLE"


def test_partial_update_modern_job_title(auth_client, modern_job_title):
    url = f"{MODERN_JOB_TITLE_URL}{modern_job_title.pk}/"

    res = auth_client.patch(url, {"title": "PATCHED TITLE"})
    assert res.status_code == status.HTTP_200_OK

    modern_job_title.refresh_from_db()
    assert modern_job_title.title == "PATCHED TITLE"


def test_delete_modern_job_title(auth_client, modern_job_title):
    url = f"{MODERN_JOB_TITLE_URL}{modern_job_title.pk}/"

    res = auth_client.delete(url)
    assert res.status_code == status.HTTP_204_NO_CONTENT
    assert ModernJobTitle.objects.count() == 0


def test_create_program_area(auth_client):
    """Test that we can create a program area"""

    payload = {
        "name": "Test program area",
        "description": "About program area",
        "image": "http://www.imageurl.com",
    }
    res = auth_client.post(PROGRAM_AREAS_URL, payload)
    assert res.status_code == status.HTTP_201_CREATED
    assert res.data["name"] == payload["name"]


def test_list_program_area(auth_client):
    """Test that we can list program areas"""

    payload = {
        "name": "Test program area",
        "description": "About program area",
        "image": "http://www.imageurl.com",
    }
    res = auth_client.post(PROGRAM_AREAS_URL, payload)

    res = auth_client.get(PROGRAM_AREAS_URL)

    program_areas = ProgramArea.objects.all()
    expected_data = ProgramAreaSerializer(program_areas, many=True).data

    assert res.status_code == status.HTTP_200_OK
    assert res.data == expected_data


def test_create_skill(auth_client):
    """Test that we can create a skill"""

    payload = {
        "name": "Test Skill",
        "description": "Skill Description",
    }
    res = auth_client.post(SKILL_URL, payload)
    assert res.status_code == status.HTTP_201_CREATED
    assert res.data["name"] == payload["name"]


def test_create_stack_element(auth_client, stack_element_type):
    payload = {
        "name": "Test StackElement",
        "description": "StackElement description",
        "url": "http://www.testurl.org",
        "logo": "http://www.logourl.com",
        "active": True,
        "stack_element_type": stack_element_type.pk,
    }
    res = auth_client.post(STACK_ELEMENT_URL, payload)
    assert res.status_code == status.HTTP_201_CREATED
    assert res.data["name"] == payload["name"]


def test_create_permission_type(auth_client):
    payload = {"name": "newRecord", "description": "Can CRUD anything"}
    res = auth_client.post(PERMISSION_TYPE, payload)
    assert res.status_code == status.HTTP_201_CREATED
    assert res.data["name"] == payload["name"]
    assert res.data["description"] == payload["description"]


def test_create_stack_element_type(auth_client):
    payload = {
        "name": "Test Stack Element Type",
        "description": "Stack Element Type description",
    }
    res = auth_client.post(STACK_ELEMENT_TYPE_URL, payload)
    assert res.status_code == status.HTTP_201_CREATED
    assert res.data["name"] == payload["name"]


def test_get_user_permissions(user_superuser_admin, user_permissions, auth_client):
    auth_client.force_authenticate(user=user_superuser_admin)
    permission_count = Permission.objects.count()
    res = auth_client.get(PERMISSIONS_URL)
    assert len(res.data) == permission_count
    assert res.status_code == status.HTTP_200_OK


def test_create_sdg(auth_client):
    payload = {
        "name": "Test SDG name",
        "description": "Test SDG description",
        "image": "https://unsplash.com",
    }
    res = auth_client.post(SDGS_URL, payload)
    assert res.status_code == status.HTTP_201_CREATED
    assert res.data["name"] == payload["name"]


def test_list_sdg_target_indicators(auth_client, sdg_target_indicator):
    res = auth_client.get(SDG_TARGET_INDICATOR_URL)
    assert res.status_code == 200
    assert len(res.data) == 1
    assert res.data[0]["code"] == sdg_target_indicator.code


def test_retrieve_sdg_target_indicator(auth_client, sdg_target_indicator):
    url = f"{SDG_TARGET_INDICATOR_URL}{sdg_target_indicator.pk}/"
    res = auth_client.get(url)

    assert res.status_code == 200
    assert res.data["code"] == sdg_target_indicator.code
    assert res.data["sdg"] == sdg_target_indicator.sdg_id


def test_create_sdg_target_indicator(auth_client, sdg):
    payload = {
        "sdg": sdg.pk,
        "code": "2.3",
        "description_number": "Target 2.3",
        "description_text": "Increase agricultural productivity",
    }

    res = auth_client.post(SDG_TARGET_INDICATOR_URL, payload)
    assert res.status_code == 201

    created = SDGTargetIndicator.objects.get(uuid=res.data["uuid"])
    assert created.code == payload["code"]
    assert created.description_number == payload["description_number"]
    assert created.sdg == sdg


def test_update_sdg_target_indicator(auth_client, sdg_target_indicator):
    url = f"{SDG_TARGET_INDICATOR_URL}{sdg_target_indicator.pk}/"

    payload = {
        "code": "UPDATED",
        "description_number": sdg_target_indicator.description_number,
        "sdg": sdg_target_indicator.sdg.pk,
        "description_text": sdg_target_indicator.description_text,
    }

    res = auth_client.put(url, payload)
    assert res.status_code == 200

    sdg_target_indicator.refresh_from_db()
    assert sdg_target_indicator.code == "UPDATED"


def test_partial_update_sdg_target_indicator(auth_client, sdg_target_indicator):
    url = f"{SDG_TARGET_INDICATOR_URL}{sdg_target_indicator.pk}/"

    res = auth_client.patch(url, {"code": "PATCHED"})
    assert res.status_code == 200

    sdg_target_indicator.refresh_from_db()
    assert sdg_target_indicator.code == "PATCHED"


def test_delete_sdg_target_indicator(auth_client, sdg_target_indicator):
    url = f"{SDG_TARGET_INDICATOR_URL}{sdg_target_indicator.pk}/"

    res = auth_client.delete(url)
    assert res.status_code == 204
    assert SDGTargetIndicator.objects.count() == 0


def test_create_affiliation(auth_client, project, affiliate):
    payload = {
        "affiliate": affiliate.pk,
        "project": project.pk,
        "ended": "2024-01-01",
        "is_sponsor": False,
        "is_partner": True,
    }
    res = auth_client.post(AFFILIATION_URL, payload)
    assert res.status_code == status.HTTP_201_CREATED
    assert res.data["is_sponsor"] == payload["is_sponsor"]
    assert res.data["is_partner"] == payload["is_partner"]
    assert res.data["affiliate"] == payload["affiliate"]
    assert res.data["project"] == payload["project"]
    assert res.data["ended"] == payload["ended"]


def test_create_check_type(auth_client):
    payload = {
        "name": "This is a test check_type",
        "description": "This is a test description",
    }
    res = auth_client.post(CHECK_TYPE_URL, payload)
    assert res.status_code == status.HTTP_201_CREATED
    assert res.data["name"] == payload["name"]


def test_create_project_status(auth_client):
    payload = {
        "name": "This is a api-test project status name",
        "description": "This is a api-test project status description",
    }
    res = auth_client.post(PROJECT_STATUSES_URL, payload)
    assert res.status_code == status.HTTP_201_CREATED
    assert res.data["name"] == payload["name"]


def test_list_soc_broads(auth_client):
    res = auth_client.get(SOC_BROAD_URL)

    assert res.status_code == status.HTTP_200_OK
    assert len(res.data) > 0

    for item in res.data:
        soc_broad = SOCBroad.objects.get(uuid=item["uuid"])
        assert soc_broad.title == item["title"]
        assert soc_broad.soc_minor.pk == item["soc_minor"]


def test_create_soc_broad(auth_client, soc_minor):
    payload = {
        "soc_minor": soc_minor.pk,
        "occ_code": "15-1211",
        "title": "Data Analysts",
    }

    res = auth_client.post(SOC_BROAD_URL, payload)

    assert res.status_code == status.HTTP_201_CREATED

    created = SOCBroad.objects.get(uuid=res.data["uuid"])
    assert created.soc_minor == soc_minor
    assert created.occ_code == payload["occ_code"]
    assert created.title == payload["title"]


def test_list_soc_detailed(auth_client):
    res = auth_client.get(SOC_DETAILED_URL)

    assert res.status_code == status.HTTP_200_OK
    assert len(res.data) > 0
    for item in res.data:
        soc_detailed = SOCDetailed.objects.get(uuid=item["uuid"])
        assert soc_detailed.occ_code == item["occ_code"]
        assert soc_detailed.soc_broad.pk == item["soc_broad"]


def test_retrieve_soc_detailed(auth_client, soc_detailed):
    url = reverse("soc-detailed-detail", args=[soc_detailed.pk])
    res = auth_client.get(url)

    assert res.status_code == status.HTTP_200_OK
    assert res.data["uuid"] == str(soc_detailed.pk)
    assert res.data["occ_code"] == soc_detailed.occ_code
    assert res.data["title"] == soc_detailed.title
    assert res.data["soc_broad"] == soc_detailed.soc_broad.pk


def test_create_soc_detailed(auth_client, soc_broad):
    payload = {
        "soc_broad": soc_broad.pk,
        "occ_code": "33-3333",
        "title": "Test SOC Detailed API",
        "description": "Created via API",
    }

    res = auth_client.post(SOC_DETAILED_URL, payload)
    assert res.status_code == status.HTTP_201_CREATED

    created = SOCDetailed.objects.get(uuid=res.data["uuid"])
    assert created.occ_code == payload["occ_code"]
    assert created.title == payload["title"]
    assert created.soc_broad == soc_broad


def test_update_soc_detailed(auth_client, soc_detailed):
    url = f"{SOC_DETAILED_URL}{soc_detailed.pk}/"

    payload = {
        "soc_broad": soc_detailed.soc_broad.pk,
        "occ_code": soc_detailed.occ_code,
        "title": "UPDATED TITLE",
        "description": soc_detailed.description,
    }

    res = auth_client.put(url, payload)
    assert res.status_code == status.HTTP_200_OK

    soc_detailed.refresh_from_db()
    assert soc_detailed.title == "UPDATED TITLE"


def test_partial_update_soc_detailed(auth_client, soc_detailed):
    url = f"{SOC_DETAILED_URL}{soc_detailed.pk}/"

    res = auth_client.patch(url, {"title": "PATCHED TITLE"})
    assert res.status_code == status.HTTP_200_OK

    soc_detailed.refresh_from_db()
    assert soc_detailed.title == "PATCHED TITLE"


def test_delete_soc_detailed(auth_client, soc_detailed):
    url = f"{SOC_DETAILED_URL}{soc_detailed.pk}/"

    detailed_count = SOCDetailed.objects.count()
    res = auth_client.delete(url)
    assert res.status_code == status.HTTP_204_NO_CONTENT
    assert SOCDetailed.objects.count() == detailed_count - 1


def test_create_soc_major(auth_client):
    """Test that we can create a soc major"""

    payload = {
        "occ_code": "33-3333",
        "title": "Test marketing and sales",
    }
    res = auth_client.post(SOC_MAJOR_URL, payload)
    assert res.status_code == status.HTTP_201_CREATED
    assert res.data["title"] == payload["title"]


def test_create_soc_minor(auth_client):
    """Test that we can create a soc minor"""

    payload = {
        "occ_code": "33-3333",
        "title": "Test soc minor",
    }
    res = auth_client.post(SOC_MINORS_URL, payload)
    assert res.status_code == status.HTTP_201_CREATED
    assert res.data["title"] == payload["title"]
    assert res.data["occ_code"] == payload["occ_code"]


def test_soc_minor_soc_major_relationship(auth_client, soc_minor, soc_major):
    res = auth_client.patch(
        reverse("soc-minor-detail", kwargs={"pk": soc_minor.pk}),
        {"soc_major": soc_major.pk},
    )
    assert res.status_code == status.HTTP_200_OK

    res = auth_client.get(SOC_MINORS_URL)

    soc_major_exists = False

    for item in res.data:
        if item["soc_major"] == soc_major.pk:
            soc_major_exists = True
            break

    assert soc_major_exists is True


def test_project_sdg_target_indicator_xref(
    auth_client, project, sdg_target_indicator, sdg1
):
    def get_object(objects, target_uuid):
        for obj in objects:
            if str(obj["uuid"]) == str(target_uuid):
                return obj
        return None

    sdg_target_indicator1 = SDGTargetIndicator.objects.create(
        sdg=sdg1,
        code="2.1",
        description_number="Target 2.1",
        description_text="End hunger",
    )
    project.sdg_target_indicators.add(sdg_target_indicator)
    project.sdg_target_indicators.add(sdg_target_indicator1)
    proj_res = auth_client.get(PROJECTS_URL)
    test_proj = get_object(proj_res.data, project.uuid)
    assert test_proj is not None
    assert len(test_proj["sdg_target_indicators"]) == 2
    assert str(sdg_target_indicator) in test_proj["sdg_target_indicators"]
    assert str(sdg_target_indicator1) in test_proj["sdg_target_indicators"]

    indicator_res = auth_client.get(SDG_TARGET_INDICATOR_URL)
    test_indicator = get_object(indicator_res.data, sdg_target_indicator.uuid)
    assert test_indicator is not None
    assert len(test_indicator["projects"]) == 1
    assert project.name in test_indicator["projects"]


def test_link_sdg_target_indicators_to_project(
    auth_client, project, sdg_target_indicator, sdg1
):
    sdg_target_indicator1 = SDGTargetIndicator.objects.create(
        sdg=sdg1,
        code="2.1",
        description_number="Target 2.1",
        description_text="End hunger",
    )
    url = reverse("project-sdg-target-indicators", args=[project.uuid])

    for indicator in (sdg_target_indicator, sdg_target_indicator1):
        res = auth_client.post(url, {"sdg_target_indicator": str(indicator.uuid)})
        assert res.status_code == status.HTTP_201_CREATED
        assert UUID(str(res.data["project"])) == project.uuid
        assert res.data["sdg_target_indicator_code"] == indicator.code

    res = auth_client.get(url)
    assert res.status_code == status.HTTP_200_OK
    assert {xref["sdg_target_indicator_code"] for xref in res.data} == {"1.1", "2.1"}

    res = auth_client.get(reverse("project-detail", args=[project.uuid]))
    assert len(res.data["sdg_target_indicators"]) == 2
    assert str(sdg_target_indicator) in res.data["sdg_target_indicators"]
    assert str(sdg_target_indicator1) in res.data["sdg_target_indicators"]


def test_link_sdg_target_indicator_twice(auth_client, project, sdg_target_indicator):
    url = reverse("project-sdg-target-indicators", args=[project.uuid])
    payload = {"sdg_target_indicator": str(sdg_target_indicator.uuid)}

    res = auth_client.post(url, payload)
    assert res.status_code == status.HTTP_201_CREATED

    res = auth_client.post(url, payload)
    assert res.status_code == status.HTTP_400_BAD_REQUEST
    assert "sdg_target_indicator" in res.data
    assert project.sdg_target_indicators.count() == 1


def test_unlink_sdg_target_indicator(auth_client, project, sdg_target_indicator):
    project.sdg_target_indicators.add(sdg_target_indicator)
    url = reverse(
        "project-sdg-target-indicator-detail",
        args=[project.uuid, sdg_target_indicator.uuid],
    )

    res = auth_client.delete(url)
    assert res.status_code == status.HTTP_204_NO_CONTENT
    assert project.sdg_target_indicators.count() == 0
    assert SDGTargetIndicator.objects.filter(uuid=sdg_target_indicator.uuid).exists()

    res = auth_client.delete(url)
    assert res.status_code == status.HTTP_404_NOT_FOUND


def test_link_sdg_target_indicator_with_ended_on(
    auth_client, project, sdg_target_indicator
):
    url = reverse("project-sdg-target-indicators", args=[project.uuid])
    payload = {
        "sdg_target_indicator": str(sdg_target_indicator.uuid),
        "ended_on": "2026-01-31",
    }

    res = auth_client.post(url, payload)
    assert res.status_code == status.HTTP_201_CREATED
    assert res.data["ended_on"] == "2026-01-31"


def test_sdg_target_indicator_routes_require_auth(
    client, project, sdg_target_indicator
):
    list_url = reverse("project-sdg-target-indicators", args=[project.uuid])
    detail_url = reverse(
        "project-sdg-target-indicator-detail",
        args=[project.uuid, sdg_target_indicator.uuid],
    )

    assert client.get(list_url).status_code == status.HTTP_401_UNAUTHORIZED
    res = client.post(
        list_url, {"sdg_target_indicator": str(sdg_target_indicator.uuid)}
    )
    assert res.status_code == status.HTTP_401_UNAUTHORIZED
    assert client.delete(detail_url).status_code == status.HTTP_401_UNAUTHORIZED


def test_project_admin_shows_sdg_target_indicator_inline(
    admin, project, sdg_target_indicator
):
    admin.is_superuser = True
    admin.save()
    browser = Client()
    browser.force_login(admin, backend="django.contrib.auth.backends.ModelBackend")
    project.sdg_target_indicators.add(sdg_target_indicator)

    res = browser.get(reverse("admin:core_project_change", args=[project.uuid]))
    assert res.status_code == status.HTTP_200_OK
    assert b"projectsdgtargetindicatorxref" in res.content.lower()


def test_create_url_type(auth_client):
    """Test that we can create a url type"""

    payload = {
        "name": "This is a test url type name",
        "description": "this is a test url type description",
    }
    res = auth_client.post(URL_TYPE_URL, payload)
    assert res.status_code == status.HTTP_201_CREATED
    assert res.data["name"] == payload["name"]
    assert res.data["description"] == payload["description"]


def test_project_program_area_xref(auth_client, project, program_area):
    def get_object(objects, target_uuid):
        for obj in objects:
            if str(obj["uuid"]) == str(target_uuid):
                return obj
        return None

    project.program_areas.add(program_area)
    proj_res = auth_client.get(PROJECTS_URL)
    test_proj = get_object(proj_res.data, project.uuid)
    assert test_proj is not None
    assert len(test_proj["program_areas"]) == 1
    assert program_area.name in test_proj["program_areas"]

    program_area_res = auth_client.get(PROGRAM_AREAS_URL)
    test_program_ar = get_object(program_area_res.data, program_area.uuid)
    assert test_program_ar is not None
    assert len(test_program_ar["projects"]) == 1
    assert project.name in test_program_ar["projects"]


def test_create_referrer_type(auth_client):
    payload = {
        "name": "Test Referrer Type",
        "description": "Test Referrer Type description",
    }
    res = auth_client.post(REFERRER_TYPES_URL, payload)
    assert res.status_code == status.HTTP_201_CREATED
    assert res.data["name"] == payload["name"]


def test_create_referrer(auth_client, referrer_type):
    payload = {
        "name": "This is a test referrer",
        "referrer_type": str(referrer_type.uuid),
        "contact_name": "John Doe",
        "contact_email": "john@example.com",
    }

    res = auth_client.post(REFERRERS_URL, payload)

    assert res.status_code == status.HTTP_201_CREATED
    assert res.data["name"] == payload["name"]
    assert str(res.data["referrer_type"]) == str(referrer_type.uuid)
    assert res.data["contact_name"] == payload["contact_name"]


def test_assign_referrer_to_user(auth_client, user, referrer):
    payload = {"referrer": str(referrer.uuid)}

    res = auth_client.patch(f"{USERS_URL}{user.uuid}/", payload)

    assert res.status_code == status.HTTP_200_OK
    assert str(res.data["referrer"]) == str(referrer.uuid)


def test_create_project_url(auth_client, project, url_type):
    payload = {
        "project": project.pk,
        "url_type": url_type.pk,
        "name": "This is a test project url",
        "external_id": "This is a test external id",
        "url": "https://test.com",
    }
    res = auth_client.post(PROJECT_URLS_URL, payload)
    assert res.status_code == status.HTTP_201_CREATED
    assert res.data["project"] == payload["project"]
    assert res.data["url_type"] == payload["url_type"]
    assert res.data["name"] == payload["name"]
    assert res.data["external_id"] == payload["external_id"]
    assert res.data["url"] == payload["url"]


def test_project_url_project_relationship(auth_client, project_url, project):
    # Update project_url to link it to a specific project
    res = auth_client.patch(
        reverse("project-url-detail", kwargs={"pk": project_url.pk}),
        {"project": project.pk},
    )
    assert res.status_code == status.HTTP_200_OK

    # Verify the relationship was set by checking the response directly
    assert res.data["project"] == project.pk


def test_project_url_url_type_relationship(auth_client, url_type, project_url):
    # Update project_url to link it to a specific url_type
    res = auth_client.patch(
        reverse("project-url-detail", kwargs={"pk": project_url.pk}),
        {"url_type": url_type.pk},
    )
    assert res.status_code == status.HTTP_200_OK

    # Verify the url_type relationship was set correctly
    assert res.data["url_type"] == url_type.pk


def test_create_project_stack_element(auth_client, project, stack_element):
    payload = {
        "project": str(project.uuid),
        "stack_element": str(stack_element.uuid),
    }
    res = auth_client.post(PROJECT_STACK_ELEMENTS_URL, payload)
    assert res.status_code == status.HTTP_201_CREATED

    assert UUID(str(res.data["project"])) == project.uuid
    assert UUID(str(res.data["stack_element"])) == stack_element.uuid


def test_list_project_stack_elements(auth_client, project_stack_element_xref):
    res = auth_client.get(PROJECT_STACK_ELEMENTS_URL)
    assert res.status_code == status.HTTP_200_OK

    # One record created via fixture
    assert len(res.data) == 1
    assert UUID(str(res.data[0]["project"])) == project_stack_element_xref.project.uuid
    assert (
        UUID(str(res.data[0]["stack_element"]))
        == project_stack_element_xref.stack_element.uuid
    )


def test_retrieve_project_stack_element(auth_client, project_stack_element_xref):
    url = reverse(
        "project-stack-element-detail", args=[project_stack_element_xref.uuid]
    )
    res = auth_client.get(url)

    assert res.status_code == status.HTTP_200_OK
    assert UUID(str(res.data["uuid"])) == project_stack_element_xref.uuid
    assert UUID(str(res.data["project"])) == project_stack_element_xref.project.uuid
    assert (
        UUID(str(res.data["stack_element"]))
        == project_stack_element_xref.stack_element.uuid
    )


def test_delete_project_stack_element(auth_client, project_stack_element_xref):
    url = reverse(
        "project-stack-element-detail", args=[project_stack_element_xref.uuid]
    )
    res = auth_client.delete(url)

    assert res.status_code == status.HTTP_204_NO_CONTENT
    assert not ProjectStackElementXref.objects.filter(
        uuid=project_stack_element_xref.uuid
    ).exists()


def test_prevent_duplicate_project_stack_element(auth_client, project, stack_element):
    payload = {"project": str(project.uuid), "stack_element": str(stack_element.uuid)}

    # First creation works
    res1 = auth_client.post(PROJECT_STACK_ELEMENTS_URL, payload)
    assert res1.status_code == status.HTTP_201_CREATED

    # Second creation should fail due to unique constraint
    res2 = auth_client.post(PROJECT_STACK_ELEMENTS_URL, payload)
    assert res2.status_code == status.HTTP_400_BAD_REQUEST

    # Assert error mentions uniqueness
    assert any("unique" in str(err).lower() for err in res2.data.values())


def test_project_stack_element_workflow(auth_client):
    # Create a StackElementType
    stack_type_payload = {"name": "Language", "description": "Programming language"}
    res_type = auth_client.post(reverse("stack-element-type-list"), stack_type_payload)
    assert res_type.status_code == status.HTTP_201_CREATED
    stack_type_uuid = UUID(res_type.data["uuid"])

    # Create a StackElement "Python"
    stack_element_payload = {
        "name": "Python",
        "description": "A high-level programming language",
        "url": "https://www.python.org/",
        "logo": "https://upload.wikimedia.org/wikipedia/commons/c/c3/Python-logo-notext.svg",
        "active": True,
        "stack_element_type": stack_type_uuid,
    }
    res_element = auth_client.post(reverse("stack-element-list"), stack_element_payload)
    assert res_element.status_code == status.HTTP_201_CREATED
    stack_element_uuid = UUID(res_element.data["uuid"])

    # Create a Project "PeopleDepot"
    project_payload = {
        "name": "PeopleDepot",
        "description": "People management system",
        "hide": False,
    }
    res_project = auth_client.post(reverse("project-list"), project_payload)
    assert res_project.status_code == status.HTTP_201_CREATED
    project_uuid = UUID(res_project.data["uuid"])

    # Link Project + StackElement
    link_payload = {"project": project_uuid, "stack_element": stack_element_uuid}
    res_link = auth_client.post(reverse("project-stack-element-list"), link_payload)
    assert res_link.status_code == status.HTTP_201_CREATED

    # Verify link shows up
    res_list = auth_client.get(reverse("project-stack-element-list"))
    assert res_list.status_code == status.HTTP_200_OK
    assert len(res_list.data) == 1
    assert res_list.data[0]["project"] == project_uuid
    assert res_list.data[0]["stack_element"] == stack_element_uuid


def test_create_user_intake_target_skill(auth_client, user, skill):
    payload = {
        "user": str(user.uuid),
        "skill": str(skill.uuid),
    }

    res = auth_client.post(USER_INTAKE_TARGET_SKILLS_URL, payload)

    assert res.status_code == status.HTTP_201_CREATED
    assert UUID(str(res.data["user"])) == user.uuid
    assert UUID(str(res.data["skill"])) == skill.uuid
    assert res.data["skill_name"] == skill.name


def test_list_user_intake_target_skills(auth_client, user_intake_target_skill_xref):
    res = auth_client.get(USER_INTAKE_TARGET_SKILLS_URL)

    assert res.status_code == status.HTTP_200_OK
    assert len(res.data) == 1
    assert UUID(str(res.data[0]["user"])) == user_intake_target_skill_xref.user.uuid
    assert UUID(str(res.data[0]["skill"])) == user_intake_target_skill_xref.skill.uuid


def test_retrieve_user_intake_target_skill(auth_client, user_intake_target_skill_xref):
    url = reverse(
        "user-intake-target-skill-detail",
        args=[user_intake_target_skill_xref.uuid],
    )

    res = auth_client.get(url)

    assert res.status_code == status.HTTP_200_OK
    assert UUID(str(res.data["uuid"])) == user_intake_target_skill_xref.uuid
    assert UUID(str(res.data["user"])) == user_intake_target_skill_xref.user.uuid
    assert UUID(str(res.data["skill"])) == user_intake_target_skill_xref.skill.uuid


def test_delete_user_intake_target_skill(auth_client, user_intake_target_skill_xref):
    url = reverse(
        "user-intake-target-skill-detail",
        args=[user_intake_target_skill_xref.uuid],
    )

    res = auth_client.delete(url)

    assert res.status_code == status.HTTP_204_NO_CONTENT
    assert not UserIntakeTargetSkillXref.objects.filter(
        uuid=user_intake_target_skill_xref.uuid
    ).exists()


def test_create_url_status_type(auth_client):
    payload = {"name": "active", "description": "URL is live"}
    res = auth_client.post(URL_STATUS_TYPES_URL, payload)
    assert res.status_code == status.HTTP_201_CREATED
    assert res.data["name"] == "active"
    assert UrlStatusType.objects.filter(uuid=res.data["uuid"]).exists()


def test_list_url_status_types(auth_client):
    # ensure at least one exists
    auth_client.post(URL_STATUS_TYPES_URL, {"name": "archived"})
    res = auth_client.get(URL_STATUS_TYPES_URL)
    assert res.status_code == status.HTTP_200_OK
    assert any(item["name"] in ("active", "archived") for item in res.data)


def test_project_url_accepts_status_type(
    auth_client, project, url_type, url_status_type
):
    payload = {
        "project": project.pk,
        "url_type": url_type.pk,
        "name": "Readme",
        "external_id": "",
        "url": "https://example.com/readme",
        "url_status_type": url_status_type.pk,
    }
    res = auth_client.post(reverse("project-url-list"), payload)
    assert res.status_code == status.HTTP_201_CREATED

    assert res.data["url_status_type"] == url_status_type.pk

    pu = ProjectUrl.objects.get(uuid=res.data["uuid"])
    assert pu.url_status_type == url_status_type


def test_project_url_rejects_invalid_status_type(auth_client, project, url_type):
    payload = {
        "project": project.pk,
        "url_type": url_type.pk,
        "name": "Bad Status FK",
        "external_id": "",
        "url": "https://example.com/bad",
        "url_status_type": "00000000-0000-0000-0000-000000000000",
    }
    res = auth_client.post(reverse("project-url-list"), payload)
    assert res.status_code == status.HTTP_400_BAD_REQUEST
    # should mention that the related object does not exist
    assert any("does not exist" in str(v).lower() for v in res.data.values())


def test_cannot_delete_url_status_type_in_use(
    auth_client, project, url_type, url_status_type
):
    # create a ProjectUrl pointing at this status type
    res = auth_client.post(
        reverse("project-url-list"),
        {
            "project": project.pk,
            "url_type": url_type.pk,
            "name": "Wiki",
            "external_id": "",
            "url": "https://example.com/wiki",
            "url_status_type": url_status_type.pk,
        },
    )
    assert res.status_code == status.HTTP_201_CREATED

    # attempt to delete the UrlStatusType (on_delete=PROTECT)
    delete_res = auth_client.delete(
        reverse("url-status-type-detail", args=[url_status_type.uuid])
    )
    assert delete_res.status_code == status.HTTP_409_CONFLICT
    assert "protect" in str(delete_res.data).lower()


def test_delete_unused_url_status_type(auth_client):
    # create & delete
    res = auth_client.post(reverse("url-status-type-list"), {"name": "unused"})
    assert res.status_code == 201
    uuid_ = res.data["uuid"]

    del_res = auth_client.delete(reverse("url-status-type-detail", args=[uuid_]))
    assert del_res.status_code == 204


def test_accomplishment(auth_client, project):
    """Test that we can create a accomplishment"""

    payload = {
        "project": project.uuid,
        "title": "Test title",
        "description": "Test description",
        "url": "https://redwind01.com",
        "accomplished_on": "2024-01-01T18:00:00Z",
    }
    res = auth_client.post(ACCOMPLISHMENT_URL, payload)
    assert res.status_code == status.HTTP_201_CREATED
    assert res.data["title"] == payload["title"]


def test_create_organization(auth_client):
    payload = {"name": "Civic Tech Org", "time_zone": "America/Los_Angeles"}
    res = auth_client.post(ORGANIZATIONS_URL, payload)
    assert res.status_code == status.HTTP_201_CREATED
    assert res.data["name"] == payload["name"]
    assert res.data["time_zone"] == payload["time_zone"]
    assert Organization.objects.filter(uuid=res.data["uuid"]).exists()


def test_list_organizations(auth_client, organization):
    res = auth_client.get(ORGANIZATIONS_URL)
    assert res.status_code == status.HTTP_200_OK
    assert any(item["name"] == "Hack for LA" for item in res.data)


def test_retrieve_update_delete_organization(auth_client, organization):
    detail = reverse("organization-detail", args=[organization.pk])

    # retrieve
    res = auth_client.get(detail)
    assert res.status_code == status.HTTP_200_OK
    assert res.data["name"] == "Hack for LA"

    # partial update
    res = auth_client.patch(detail, {"time_zone": "America/New_York"})
    assert res.status_code == status.HTTP_200_OK
    assert res.data["time_zone"] == "America/New_York"

    # uniqueness guard
    Organization.objects.create(name="Unique Org", time_zone="UTC")
    res = auth_client.post(
        ORGANIZATIONS_URL, {"name": "Unique Org", "time_zone": "UTC"}
    )
    assert res.status_code == status.HTTP_400_BAD_REQUEST
    assert any("unique" in str(v).lower() for v in res.data.values())

    # delete
    res = auth_client.delete(detail)
    assert res.status_code == status.HTTP_204_NO_CONTENT
    assert not Organization.objects.filter(uuid=organization.uuid).exists()


def test_create_user_check(auth_client, user, organization, check_type, project):
    payload = {
        "user": user.pk,
        "org": organization.pk,
        "check_type": check_type.pk,
        "result": True,
        "reminder_start": "2024-01-01 10:00:00",
        "completed_at": "2024-01-02 11:00:00",
        "project": project.pk,
    }

    res = auth_client.post(USER_CHECKS_URL, payload)

    assert res.status_code == status.HTTP_201_CREATED
    assert UserCheck.objects.filter(uuid=res.data["uuid"]).exists()
    assert res.data["result"] is True


def test_list_user_checks(auth_client, user_check):
    res = auth_client.get(USER_CHECKS_URL)

    assert res.status_code == status.HTTP_200_OK
    assert len(res.data) == 1
    assert res.data[0]["user"] == user_check.user.pk


def test_retrieve_update_delete_user_check(auth_client, user_check):
    detail = reverse("user-check-detail", args=[user_check.pk])

    # retrieve
    res = auth_client.get(detail)
    assert res.status_code == status.HTTP_200_OK
    assert res.data["user"] == user_check.user.pk

    # partial update
    res = auth_client.patch(detail, {"result": False})
    assert res.status_code == status.HTTP_200_OK
    assert res.data["result"] is False

    # delete
    res = auth_client.delete(detail)
    assert res.status_code == status.HTTP_204_NO_CONTENT
    assert not UserCheck.objects.filter(uuid=user_check.uuid).exists()


def test_api_create_global_usercheck_allowed(auth_client, user, check_type):
    payload = {"user": user.pk, "check_type": check_type.pk}  # no org/project
    response = auth_client.post(USER_CHECKS_URL, payload)
    assert response.status_code == status.HTTP_201_CREATED
    assert UserCheck.objects.filter(uuid=response.data["uuid"]).exists()
    assert response.data["org"] is None
    assert response.data["project"] is None


def test_api_prevent_duplicate_global_usercheck(auth_client, user, check_type):
    """
    API should reject a second global UserCheck for the same user+check_type.
    """
    payload = {"user": user.pk, "check_type": check_type.pk}

    # First create should succeed (no org, no project => global scope)
    first_response = auth_client.post(USER_CHECKS_URL, payload)
    assert first_response.status_code == status.HTTP_201_CREATED

    # Second create with the same scope should hit the DB unique constraint
    second_response = auth_client.post(USER_CHECKS_URL, payload)
    assert second_response.status_code == status.HTTP_400_BAD_REQUEST
    # optional: check that the error message mentions uniqueness
    assert any(
        "unique" in str(message).lower() for message in second_response.data.values()
    )


def test_api_disallow_new_global_even_after_complete(auth_client, user, check_type):
    """
    API should reject creating a second UserCheck for the same user+check_type
    in the global scope, even if the first one is completed.
    """
    # First global user check
    r1 = auth_client.post(
        USER_CHECKS_URL, {"user": user.pk, "check_type": check_type.pk}
    )
    assert r1.status_code == status.HTTP_201_CREATED

    # Mark it completed
    detail = reverse("user-check-detail", args=[r1.data["uuid"]])
    r_patch = auth_client.patch(detail, {"completed_at": "2024-01-02T11:00:00Z"})
    assert r_patch.status_code == status.HTTP_200_OK

    # Second global user check should now be rejected
    r2 = auth_client.post(
        USER_CHECKS_URL, {"user": user.pk, "check_type": check_type.pk}
    )
    assert r2.status_code == status.HTTP_400_BAD_REQUEST
    assert any("unique" in str(msg).lower() for msg in r2.data.values())


def test_api_prevent_duplicate_active_org_usercheck(
    auth_client, user, check_type, organization
):
    payload = {"user": user.pk, "check_type": check_type.pk, "org": organization.pk}
    r1 = auth_client.post(USER_CHECKS_URL, payload)
    assert r1.status_code == status.HTTP_201_CREATED

    # duplicate active org-scoped → blocked by uniq_active_org_user_check
    r2 = auth_client.post(USER_CHECKS_URL, payload)
    assert r2.status_code == status.HTTP_400_BAD_REQUEST


def test_api_prevent_duplicate_active_project_usercheck(
    auth_client, user, check_type, project
):
    payload = {"user": user.pk, "check_type": check_type.pk, "project": project.pk}
    r1 = auth_client.post(USER_CHECKS_URL, payload)
    assert r1.status_code == status.HTTP_201_CREATED

    # duplicate active project-scoped → blocked by uniq_active_project_user_check
    r2 = auth_client.post(USER_CHECKS_URL, payload)
    assert r2.status_code == status.HTTP_400_BAD_REQUEST


def test_api_allow_org_and_project_same_type_different_scopes(
    auth_client, user, check_type, organization, project
):
    # org-scoped active
    r1 = auth_client.post(
        USER_CHECKS_URL,
        {"user": user.pk, "check_type": check_type.pk, "org": organization.pk},
    )
    assert r1.status_code == status.HTTP_201_CREATED
    # project-scoped active for same user+type is allowed (different constraint)
    r2 = auth_client.post(
        USER_CHECKS_URL,
        {"user": user.pk, "check_type": check_type.pk, "project": project.pk},
    )
    assert r2.status_code == status.HTTP_201_CREATED


def test_list_user_employment_histories(auth_client, user, modern_job_title):
    payload = {
        "user": user.pk,
        "modern_job_title": modern_job_title.pk,
    }
    auth_client.post(USER_EMPLOYMENT_HISTORIES_URL, payload)

    res = auth_client.get(USER_EMPLOYMENT_HISTORIES_URL)

    histories = UserEmploymentHistory.objects.all()
    expected_data = UserEmploymentHistorySerializer(histories, many=True).data

    assert res.status_code == status.HTTP_200_OK
    assert res.data == expected_data


def test_create_user_employment_history(auth_client, user, modern_job_title):
    payload = {
        "user": user.pk,
        "modern_job_title": modern_job_title.pk,
    }

    res = auth_client.post(USER_EMPLOYMENT_HISTORIES_URL, payload)

    assert res.status_code == status.HTTP_201_CREATED

    created = UserEmploymentHistory.objects.get(uuid=res.data["uuid"])
    assert created.user == user
    assert created.modern_job_title == modern_job_title


def test_retrieve_user_employment_history(auth_client, user_employment_history):
    url = f"{USER_EMPLOYMENT_HISTORIES_URL}{user_employment_history.pk}/"
    res = auth_client.get(url)

    assert res.status_code == status.HTTP_200_OK
    assert res.data["uuid"] == str(user_employment_history.pk)
    assert res.data["modern_job_title"] == user_employment_history.modern_job_title.pk
    assert res.data["user"] == user_employment_history.user.pk


def test_delete_user_employment_history(auth_client, user_employment_history):
    url = f"{USER_EMPLOYMENT_HISTORIES_URL}{user_employment_history.pk}/"
    res = auth_client.delete(url)

    assert res.status_code == status.HTTP_204_NO_CONTENT
    assert UserEmploymentHistory.objects.count() == 0


def test_create_user_status_type(auth_client):
    payload = {
        "name": "Test User Status Type",
        "description": "Test User Status Type description",
    }
    res = auth_client.post(USER_STATUS_TYPES_URL, payload)
    assert res.status_code == status.HTTP_201_CREATED
    assert res.data["name"] == payload["name"]


def test_create_win(auth_client, user, practice_area, project, win_type):
    payload = {
        "user": user.pk,
        "practice_areas": [practice_area.pk],
        "teams": [project.pk],
        "description": "Funding secured for prototype",
        "win_type": win_type.pk,
        "can_use_photo": True,
    }
    res = auth_client.post(WIN_URL, payload)

    assert res.status_code == status.HTTP_201_CREATED
    assert res.data["description"] == payload["description"]
    assert res.data["can_use_photo"] is True

    assert res.data["user"] == user.pk
    assert res.data["win_type"] == win_type.pk
    assert res.data["practice_areas"] == [practice_area.pk]
    assert res.data["teams"] == [project.pk]


def test_list_wins(auth_client, win):
    res = auth_client.get(WIN_URL)

    assert res.status_code == status.HTTP_200_OK
    assert len(res.data) == 1
    assert res.data[0]["description"] == win.description


def test_create_win_type(auth_client):
    payload = {"name": "funding", "display_text": "Funding / Grant awarded"}
    res = auth_client.post(WIN_TYPES_URL, payload)
    assert res.status_code == status.HTTP_201_CREATED
    assert res.data["name"] == payload["name"]
    assert res.data["display_text"] == payload["display_text"]
    assert WinType.objects.filter(uuid=res.data["uuid"]).exists()


def test_list_win_types(auth_client):
    WinType.objects.create(name="funding", display_text="Funding / Grant awarded")
    WinType.objects.create(name="milestone", display_text="Major delivery milestone")

    res = auth_client.get(WIN_TYPES_URL)
    assert res.status_code == status.HTTP_200_OK
    names = {item["name"] for item in res.data}
    assert "funding" in names
    assert "milestone" in names


def test_prevent_duplicate_win_type_name(auth_client):
    WinType.objects.create(name="funding", display_text="Funding / Grant awarded")

    payload = {"name": "funding", "display_text": "Another label"}
    res = auth_client.post(WIN_TYPES_URL, payload)

    assert res.status_code == status.HTTP_400_BAD_REQUEST
    assert any("unique" in str(err).lower() for err in res.data.values())
