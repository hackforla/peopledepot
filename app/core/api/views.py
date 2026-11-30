from django.contrib.auth import get_user_model
from django.db.models.deletion import ProtectedError
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiExample
from drf_spectacular.utils import OpenApiParameter
from drf_spectacular.utils import extend_schema
from drf_spectacular.utils import extend_schema_view
from rest_framework import mixins
from rest_framework import status
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.generics import GenericAPIView
from rest_framework.mixins import RetrieveModelMixin
from rest_framework.permissions import IsAuthenticated
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from rest_framework.response import Response

from ..models import Accomplishment
from ..models import Affiliate
from ..models import Affiliation
from ..models import CancelledEvent
from ..models import CheckType
from ..models import Event
from ..models import EventType
from ..models import Faq
from ..models import FaqViewed
from ..models import LeadershipType
from ..models import Location
from ..models import ModernJobTitle
from ..models import Organization
from ..models import Permission
from ..models import PermissionType
from ..models import PracticeArea
from ..models import ProgramArea
from ..models import Project
from ..models import ProjectProgramAreaStatusType
from ..models import ProjectSDGTargetIndicatorXref
from ..models import ProjectStackElementXref
from ..models import ProjectUrl
from ..models import Referrer
from ..models import ReferrerType
from ..models import Sdg
from ..models import SDGTargetIndicator
from ..models import Skill
from ..models import SOCBroad
from ..models import SOCDetailed
from ..models import SOCMajor
from ..models import SOCMinor
from ..models import StackElement
from ..models import StackElementType
from ..models import UrlStatusType
from ..models import UrlType
from ..models import UserCheck
from ..models import UserEmploymentHistory
from ..models import UserIntakeTargetSkillXref
from ..models import UserStatusType
from ..models import Win
from ..models import WinType
from .serializers import AccomplishmentSerializer
from .serializers import AffiliateSerializer
from .serializers import AffiliationSerializer
from .serializers import CancelledEventSerializer
from .serializers import CheckTypeSerializer
from .serializers import EventSerializer
from .serializers import EventTypeSerializer
from .serializers import FaqSerializer
from .serializers import FaqViewedSerializer
from .serializers import LeadershipTypeSerializer
from .serializers import LocationSerializer
from .serializers import ModernJobTitleSerializer
from .serializers import OrganizationSerializer
from .serializers import PermissionSerializer
from .serializers import PermissionTypeSerializer
from .serializers import PracticeAreaSerializer
from .serializers import ProgramAreaSerializer
from .serializers import ProjectProgramAreaStatusTypeSerializer
from .serializers import ProjectSDGTargetIndicatorXrefSerializer
from .serializers import ProjectSerializer
from .serializers import ProjectStackElementXrefSerializer
from .serializers import ProjectUrlSerializer
from .serializers import ReferrerSerializer
from .serializers import ReferrerTypeSerializer
from .serializers import SDGSerializer
from .serializers import SDGTargetIndicatorSerializer
from .serializers import SkillSerializer
from .serializers import SOCBroadSerializer
from .serializers import SOCDetailedSerializer
from .serializers import SOCMajorSerializer
from .serializers import SOCMinorSerializer
from .serializers import StackElementSerializer
from .serializers import StackElementTypeSerializer
from .serializers import UrlStatusTypeSerializer
from .serializers import UrlTypeSerializer
from .serializers import UserCheckSerializer
from .serializers import UserEmploymentHistorySerializer
from .serializers import UserIntakeTargetSkillXrefSerializer
from .serializers import UserSerializer
from .serializers import UserStatusTypeSerializer
from .serializers import WinSerializer
from .serializers import WinTypeSerializer


class UserProfileAPIView(RetrieveModelMixin, GenericAPIView):
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user

    def get(self, request, *args, **kwargs):
        """
        # User Profile

        Get profile of current logged in user.
        """
        return self.retrieve(request, *args, **kwargs)


@extend_schema_view(
    list=extend_schema(
        summary="Users List",
        description="Return a list of all the existing users",
        parameters=[
            OpenApiParameter(
                name="email",
                type=str,
                description="Filter by email address",
                examples=[
                    OpenApiExample(
                        "Example 1",
                        summary="Demo email",
                        description="get the demo user",
                        value="demo-email@email.com,",
                    ),
                ],
            ),
            OpenApiParameter(
                name="username",
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                description="Filter by username",
                examples=[
                    OpenApiExample(
                        "Example 1",
                        summary="Demo username",
                        description="get the demo user",
                        value="demo-user",
                    ),
                ],
            ),
        ],
    ),
    create=extend_schema(description="Create a new user"),
    retrieve=extend_schema(description="Return the given user"),
    destroy=extend_schema(description="Delete the given user"),
    update=extend_schema(description="Update the given user"),
    partial_update=extend_schema(description="Partially update the given user"),
)
class UserViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    serializer_class = UserSerializer
    lookup_field = "uuid"

    def get_queryset(self):
        """
        Optionally filter users by an 'email' and/or 'username' query paramerter in the URL
        """
        queryset = get_user_model().objects.all()
        email = self.request.query_params.get("email")
        if email is not None:
            queryset = queryset.filter(email=email)
        username = self.request.query_params.get("username")
        if username is not None:
            queryset = queryset.filter(username=username)
        return queryset


@extend_schema_view(
    list=extend_schema(description="Return a list of all the projects"),
    create=extend_schema(description="Create a new project"),
    retrieve=extend_schema(description="Return the details of a project"),
    destroy=extend_schema(description="Delete a project"),
    update=extend_schema(description="Update a project"),
    partial_update=extend_schema(description="Patch a project"),
)
class ProjectViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = Project.objects.all()
    serializer_class = ProjectSerializer

    @extend_schema(
        methods=["GET"],
        description="Return the SDG target indicators linked to a project",
        responses=ProjectSDGTargetIndicatorXrefSerializer(many=True),
    )
    @extend_schema(
        methods=["POST"],
        description="Link an SDG target indicator to a project",
        request=ProjectSDGTargetIndicatorXrefSerializer,
        responses={201: ProjectSDGTargetIndicatorXrefSerializer},
    )
    @action(
        detail=True,
        methods=["get", "post"],
        url_path="sdg-target-indicators",
        serializer_class=ProjectSDGTargetIndicatorXrefSerializer,
    )
    def sdg_target_indicators(self, request, pk=None):
        project = self.get_object()

        if request.method == "GET":
            xrefs = ProjectSDGTargetIndicatorXref.objects.filter(
                project=project
            ).select_related("sdg_target_indicator")
            serializer = self.get_serializer(xrefs, many=True)
            return Response(serializer.data)

        serializer = self.get_serializer(
            data=request.data,
            context={**self.get_serializer_context(), "project": project},
        )
        serializer.is_valid(raise_exception=True)
        serializer.save(project=project)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @extend_schema(
        description="Unlink an SDG target indicator from a project",
        parameters=[
            OpenApiParameter(
                "sdg_target_indicator_uuid", OpenApiTypes.UUID, OpenApiParameter.PATH
            )
        ],
        request=None,
        responses={204: None},
    )
    @action(
        detail=True,
        methods=["delete"],
        url_path=(
            r"sdg-target-indicators/"
            r"(?P<sdg_target_indicator_uuid>[0-9a-fA-F]{8}-[0-9a-fA-F]{4}"
            r"-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12})"
        ),
        url_name="sdg-target-indicator-detail",
    )
    def remove_sdg_target_indicator(
        self, request, pk=None, sdg_target_indicator_uuid=None
    ):
        project = self.get_object()
        deleted, _ = ProjectSDGTargetIndicatorXref.objects.filter(
            project=project, sdg_target_indicator=sdg_target_indicator_uuid
        ).delete()
        if not deleted:
            return Response(
                {"detail": "This SDG target indicator is not linked to the project."},
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response(status=status.HTTP_204_NO_CONTENT)


@extend_schema_view(
    list=extend_schema(description="Return a list of all the events"),
    create=extend_schema(description="Create a new event"),
    retrieve=extend_schema(description="Return the details of an event"),
    destroy=extend_schema(description="Delete an event"),
    update=extend_schema(description="Update an event"),
    partial_update=extend_schema(description="Patch an event"),
)
class EventViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = Event.objects.all()
    serializer_class = EventSerializer


@extend_schema_view(
    list=extend_schema(description="Return a list of all the cancelled events"),
    create=extend_schema(description="Create a new cancelled event"),
    retrieve=extend_schema(description="Return the details of a cancelled event"),
    destroy=extend_schema(description="Delete a cancelled event"),
    update=extend_schema(description="Update a cancelled event"),
    partial_update=extend_schema(description="Patch a cancelled event"),
)
class CancelledEventViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = CancelledEvent.objects.all()
    serializer_class = CancelledEventSerializer


@extend_schema_view(
    list=extend_schema(description="Return a list of all the event types"),
    create=extend_schema(description="Create a new event type"),
    retrieve=extend_schema(description="Return the details of an event type"),
    destroy=extend_schema(description="Delete an event type"),
    update=extend_schema(description="Update an event type"),
    partial_update=extend_schema(description="Patch an event type"),
)
class EventTypeViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = EventType.objects.all()
    serializer_class = EventTypeSerializer


@extend_schema_view(
    list=extend_schema(description="Return a list of all the practice areas"),
    create=extend_schema(description="Create a new practice area"),
    retrieve=extend_schema(description="Return the details of a practice area"),
    destroy=extend_schema(description="Delete a practice area"),
    update=extend_schema(description="Update a practice area"),
    partial_update=extend_schema(
        description="Patch (partially update) a practice area"
    ),
)
class PracticeAreaViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticatedOrReadOnly]
    queryset = PracticeArea.objects.all()
    serializer_class = PracticeAreaSerializer


@extend_schema_view(
    list=extend_schema(description="Return a list of all the affiliates"),
    create=extend_schema(description="Create a new affiliate"),
    retrieve=extend_schema(description="Return the details of a affiliate"),
    destroy=extend_schema(description="Delete a affiliate"),
    update=extend_schema(description="Update a affiliate"),
    partial_update=extend_schema(description="Patch a affiliate"),
)
class AffiliateViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = Affiliate.objects.all()
    serializer_class = AffiliateSerializer

    # The following code can be uncommented and used later, but it's being left out
    # for simplicity's sake during initial model creation
    #
    # def get_queryset(self):
    #     """
    #     Optionally filter sponsor partners by name, is_active, and/or is_sponsor query parameters in the URL
    #     """
    #     queryset = Affiliate.objects.all()
    #     name = self.request.query_params.get("name")
    #     if name is not None:
    #         queryset = queryset.filter(name=name)
    #     is_active = self.request.query_params.get("is_active")
    #     if is_active is not None:
    #         queryset = queryset.filter(is_active=is_active)
    #     is_sponsor = self.request.query_params.get("is_sponsor")
    #     if is_sponsor is not None:
    #         queryset = queryset.filter(is_sponsor=is_sponsor)
    #     return queryset


@extend_schema_view(
    list=extend_schema(description="Return a list of all FAQs"),
    create=extend_schema(description="Create a new FAQ"),
    retrieve=extend_schema(description="Return the given FAQ"),
    destroy=extend_schema(description="Delete the given FAQ"),
    update=extend_schema(description="Update the given FAQ"),
    partial_update=extend_schema(description="Partially update the given FAQ"),
)
class FaqViewSet(viewsets.ModelViewSet):
    queryset = Faq.objects.all()
    serializer_class = FaqSerializer
    # use permission_classes until get_permissions fn provides sufficient limits to access >>
    permission_classes = [IsAuthenticated]


@extend_schema_view(
    list=extend_schema(description="Return a list of all FAQs viewed"),
    create=extend_schema(description="Create a new FAQ viewed"),
    retrieve=extend_schema(description="Return the given FAQ viewed"),
)
class FaqViewedViewSet(mixins.CreateModelMixin, viewsets.ReadOnlyModelViewSet):
    queryset = FaqViewed.objects.all()
    serializer_class = FaqViewedSerializer
    permission_classes = [IsAuthenticated]


@extend_schema_view(
    list=extend_schema(description="Return a list of all leadership types"),
    create=extend_schema(description="Create a new leadership type"),
    retrieve=extend_schema(description="Return the details of a leadership type"),
    destroy=extend_schema(description="Delete a leadership type"),
    update=extend_schema(description="Update a leadership type"),
    partial_update=extend_schema(description="Patch a leadership type"),
)
class LeadershipTypeViewSet(viewsets.ModelViewSet):
    queryset = LeadershipType.objects.all()
    serializer_class = LeadershipTypeSerializer
    permission_classes = [IsAuthenticated]


@extend_schema_view(
    list=extend_schema(description="Return a list of all locations"),
    create=extend_schema(description="Create a new location"),
    retrieve=extend_schema(description="Return the details of a location"),
    destroy=extend_schema(description="Delete a location"),
    update=extend_schema(description="Update a location"),
    partial_update=extend_schema(description="Patch a location"),
)
class LocationViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = Location.objects.all()
    serializer_class = LocationSerializer


@extend_schema_view(
    list=extend_schema(description="Return a list of all modern job titles"),
    create=extend_schema(description="Create a new modern job title"),
    retrieve=extend_schema(description="Return the details of a modern job title"),
    destroy=extend_schema(description="Delete a modern job title"),
    update=extend_schema(description="Update a modern job title"),
    partial_update=extend_schema(description="Patch a modern job title"),
)
class ModernJobTitleViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = ModernJobTitle.objects.all()
    serializer_class = ModernJobTitleSerializer


@extend_schema_view(
    list=extend_schema(description="Return a list of all the program areas"),
    create=extend_schema(description="Create a new program area"),
    retrieve=extend_schema(description="Return the details of a program area"),
    destroy=extend_schema(description="Delete a program area"),
    update=extend_schema(description="Update a program area"),
    partial_update=extend_schema(description="Patch a program area"),
)
class ProgramAreaViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = ProgramArea.objects.all()
    serializer_class = ProgramAreaSerializer


@extend_schema_view(
    list=extend_schema(description="Return a list of all skills"),
    create=extend_schema(description="Create a new skill"),
    retrieve=extend_schema(description="Return the details of a skill"),
    destroy=extend_schema(description="Delete a skill"),
    update=extend_schema(description="Update a skill"),
    partial_update=extend_schema(description="Patch a skill"),
)
class SkillViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = Skill.objects.all()
    serializer_class = SkillSerializer


@extend_schema_view(
    list=extend_schema(description="Return a list of all the stack elements"),
    create=extend_schema(description="Create a new stack element"),
    retrieve=extend_schema(description="Return the details of a stack element"),
    destroy=extend_schema(description="Delete a stack element"),
    update=extend_schema(description="Update a stack element"),
    partial_update=extend_schema(description="Patch a stack element"),
)
class StackElementViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = StackElement.objects.all()
    serializer_class = StackElementSerializer


@extend_schema_view(
    list=extend_schema(description="Return a list of all permission types"),
    create=extend_schema(description="Create a new permission type"),
    retrieve=extend_schema(description="Return the details of a permission type"),
    destroy=extend_schema(description="Delete a permission type"),
    update=extend_schema(description="Update a permission type"),
    partial_update=extend_schema(description="Patch a permission type"),
)
class PermissionTypeViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = PermissionType.objects.all()
    serializer_class = PermissionTypeSerializer


@extend_schema_view(
    list=extend_schema(description="Return a list of all the stack element types"),
    create=extend_schema(description="Create a new stack element type"),
    retrieve=extend_schema(description="Return the details stack element type"),
    destroy=extend_schema(description="Delete a stack element type"),
    update=extend_schema(description="Update a stack element type"),
    partial_update=extend_schema(description="Patch a stack element type"),
)
class StackElementTypeViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = StackElementType.objects.all()
    serializer_class = StackElementTypeSerializer


@extend_schema_view(
    list=extend_schema(description="Return a list of all the recurring events"),
    create=extend_schema(description="Create a new recurring event"),
    retrieve=extend_schema(description="Return the details of a recurring event"),
    destroy=extend_schema(description="Delete a recurring event"),
    update=extend_schema(description="Update a recurring event"),
    partial_update=extend_schema(description="Patch a recurring event"),
)
class SDGViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = Sdg.objects.all()
    serializer_class = SDGSerializer


@extend_schema_view(
    list=extend_schema(description="List all SDG Target Indicators"),
    create=extend_schema(description="Create a new SDG Target Indicator"),
    retrieve=extend_schema(description="Retrieve an SDG Target Indicator"),
    update=extend_schema(description="Update an SDG Target Indicator"),
    partial_update=extend_schema(
        description="Partially update an SDG Target Indicator"
    ),
    destroy=extend_schema(description="Delete an SDG Target Indicator"),
)
class SDGTargetIndicatorViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = SDGTargetIndicator.objects.all()
    serializer_class = SDGTargetIndicatorSerializer


@extend_schema_view(
    list=extend_schema(description="Return a list of all the affiliations"),
    create=extend_schema(description="Create a new affiliation"),
    retrieve=extend_schema(description="Return the details of an affiliation"),
    destroy=extend_schema(description="Delete an affiliation"),
    update=extend_schema(description="Update an affiliation"),
    partial_update=extend_schema(description="Patch an affiliation"),
)
class AffiliationViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = Affiliation.objects.all()
    serializer_class = AffiliationSerializer


@extend_schema_view(
    list=extend_schema(description="Return a list of all accomplishments"),
    create=extend_schema(description="Create a new accomplishment"),
    retrieve=extend_schema(description="Return the details of an accomplishment"),
    destroy=extend_schema(description="Delete an accomplishment"),
    update=extend_schema(description="Update an accomplishment"),
    partial_update=extend_schema(description="Patch an accomplishment"),
)
class AccomplishmentViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = Accomplishment.objects.all()
    serializer_class = AccomplishmentSerializer


@extend_schema_view(
    list=extend_schema(description="Return a list of all the check_type"),
    create=extend_schema(description="Create a new check_type"),
    retrieve=extend_schema(description="Return the details of an check_type"),
    destroy=extend_schema(description="Delete an check_type"),
    update=extend_schema(description="Update an check_type"),
    partial_update=extend_schema(description="Patch an check_type"),
)
class CheckTypeViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = CheckType.objects.all()
    serializer_class = CheckTypeSerializer


@extend_schema_view(
    list=extend_schema(
        description="Return a list of all the project or program area statuses"
    ),
    create=extend_schema(description="Create a new project or program area status"),
    retrieve=extend_schema(
        description="Return the details of an project or program area status"
    ),
    destroy=extend_schema(description="Delete a project or program area status"),
    update=extend_schema(description="Update a project or program area status"),
    partial_update=extend_schema(description="Patch a project or program area status"),
)
class ProjectProgramAreaStatusTypeViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = ProjectProgramAreaStatusType.objects.all()
    serializer_class = ProjectProgramAreaStatusTypeSerializer


@extend_schema_view(
    list=extend_schema(description="Return a list of all permissions"),
    retrieve=extend_schema(description="Return the details of a permission"),
)
class PermissionViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = []
    queryset = Permission.objects.all()
    serializer_class = PermissionSerializer


@extend_schema_view(
    list=extend_schema(description="Return a list of all SOC broad occupations"),
    create=extend_schema(description="Create a new SOC broad occupation"),
    retrieve=extend_schema(description="Return the details of a SOC broad occupation"),
    destroy=extend_schema(description="Delete a SOC broad occupation"),
    update=extend_schema(description="Update a SOC broad occupation"),
    partial_update=extend_schema(description="Patch a SOC broad occupation"),
)
class SOCBroadViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = SOCBroad.objects.select_related("soc_minor").all().order_by("title")
    serializer_class = SOCBroadSerializer


@extend_schema_view(
    list=extend_schema(description="Return a list of all SOC detailed records"),
    create=extend_schema(description="Create a new SOC detailed record"),
    retrieve=extend_schema(description="Return the details of a SOC detailed record"),
    destroy=extend_schema(description="Delete a SOC detailed record"),
    update=extend_schema(description="Update a SOC detailed record"),
    partial_update=extend_schema(description="Patch a SOC detailed record"),
)
class SOCDetailedViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = SOCDetailed.objects.all()
    serializer_class = SOCDetailedSerializer


@extend_schema_view(
    list=extend_schema(description="Return a list of all the soc majors"),
    create=extend_schema(description="Create a new soc major"),
    retrieve=extend_schema(description="Return the details of a soc major"),
    destroy=extend_schema(description="Delete a soc major"),
    update=extend_schema(description="Update a soc major"),
    partial_update=extend_schema(description="Patch a soc major"),
)
class SOCMajorViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = SOCMajor.objects.all()
    serializer_class = SOCMajorSerializer


@extend_schema_view(
    list=extend_schema(description="Return a list of all the soc minors"),
    create=extend_schema(description="Create a new soc minor"),
    retrieve=extend_schema(description="Return the details of a soc minor"),
    destroy=extend_schema(description="Delete a soc minor"),
    update=extend_schema(description="Update a soc minor"),
    partial_update=extend_schema(description="Patch a soc major"),
)
class SOCMinorViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = SOCMinor.objects.all()
    serializer_class = SOCMinorSerializer


@extend_schema_view(
    list=extend_schema(description="Return a list of all the url types"),
    create=extend_schema(description="Create a new url type"),
    retrieve=extend_schema(description="Return the details of a url type"),
    destroy=extend_schema(description="Delete a url type"),
    update=extend_schema(description="Update a url type"),
    partial_update=extend_schema(description="Patch a url type"),
)
class UrlTypeViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = UrlType.objects.all()
    serializer_class = UrlTypeSerializer


@extend_schema_view(
    list=extend_schema(description="Return a list of all the user status types"),
    create=extend_schema(description="Create a new user status type"),
    retrieve=extend_schema(description="Return the details of a user status type"),
    destroy=extend_schema(description="Delete a user status type"),
    update=extend_schema(description="Update a user status type"),
    partial_update=extend_schema(description="Patch a user status type"),
)
class UserStatusTypeViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = UserStatusType.objects.all()
    serializer_class = UserStatusTypeSerializer


@extend_schema_view(
    list=extend_schema(description="Return a list of all the referrer types"),
    create=extend_schema(description="Create a new referrer type"),
    retrieve=extend_schema(description="Return the details of a referrer type"),
    destroy=extend_schema(description="Delete a referrer type"),
    update=extend_schema(description="Update a referrer type"),
    partial_update=extend_schema(description="Patch a referrer type"),
)
class ReferrerTypeViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = ReferrerType.objects.all()
    serializer_class = ReferrerTypeSerializer


@extend_schema_view(
    list=extend_schema(description="Return a list of all the referrers"),
    create=extend_schema(description="Create a new referrer"),
    retrieve=extend_schema(description="Return the details of a referrer"),
    destroy=extend_schema(description="Delete a referrer"),
    update=extend_schema(description="Update a referrer"),
    partial_update=extend_schema(description="Patch a referrer"),
)
class ReferrerViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = Referrer.objects.all()
    serializer_class = ReferrerSerializer


@extend_schema_view(
    list=extend_schema(description="Return a list of all the project urls"),
    create=extend_schema(description="Create a new project url"),
    retrieve=extend_schema(description="Return the details of a project url"),
    destroy=extend_schema(description="Delete a project url"),
    update=extend_schema(description="Update a project url"),
    partial_update=extend_schema(description="Patch a project url"),
)
class ProjectUrlViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = ProjectUrl.objects.all()
    serializer_class = ProjectUrlSerializer


class ProjectStackElementXrefViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = ProjectStackElementXref.objects.all()
    serializer_class = ProjectStackElementXrefSerializer


@extend_schema_view(
    list=extend_schema(
        description="Return a list of all user intake target skill relationships"
    ),
    create=extend_schema(
        description="Create a new user intake target skill relationship"
    ),
    retrieve=extend_schema(
        description="Return the details of a user intake target skill relationship"
    ),
    destroy=extend_schema(description="Delete a user intake target skill relationship"),
    update=extend_schema(description="Update a user intake target skill relationship"),
    partial_update=extend_schema(
        description="Patch a user intake target skill relationship"
    ),
)
class UserIntakeTargetSkillXrefViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = UserIntakeTargetSkillXref.objects.all()
    serializer_class = UserIntakeTargetSkillXrefSerializer


@extend_schema_view(
    list=extend_schema(description="Return a list of all the url status types"),
    create=extend_schema(description="Create a new url status type"),
    retrieve=extend_schema(description="Return the details of a url status type"),
    destroy=extend_schema(description="Delete a url status type"),
    update=extend_schema(description="Update a url status type"),
    partial_update=extend_schema(description="Patch a url status type"),
)
class UrlStatusTypeViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = UrlStatusType.objects.all()
    serializer_class = UrlStatusTypeSerializer

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        try:
            self.perform_destroy(instance)
        except ProtectedError as e:
            return Response(
                {
                    "detail": (
                        "Cannot delete UrlStatusType because it is referenced by one or "
                        "more ProjectUrl records."
                    ),
                    "protected": [str(obj.pk) for obj in e.protected_objects],
                },
                status=status.HTTP_409_CONFLICT,
            )
        return Response(status=status.HTTP_204_NO_CONTENT)


@extend_schema_view(
    list=extend_schema(description="Return a list of all organizations"),
    create=extend_schema(description="Create a new organization"),
    retrieve=extend_schema(description="Return the details of an organization"),
    destroy=extend_schema(description="Delete an organization"),
    update=extend_schema(description="Update an organization"),
    partial_update=extend_schema(description="Patch an organization"),
)
class OrganizationViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = Organization.objects.all()
    serializer_class = OrganizationSerializer


@extend_schema_view(
    list=extend_schema(description="Return a list of all the user checks"),
    create=extend_schema(description="Create a new user check"),
    retrieve=extend_schema(description="Return the details of a user check"),
    destroy=extend_schema(description="Delete a user check"),
    update=extend_schema(description="Update a user check"),
    partial_update=extend_schema(description="Patch a user check"),
)
class UserCheckViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = UserCheck.objects.all()
    serializer_class = UserCheckSerializer


@extend_schema_view(
    list=extend_schema(description="Return a list of user employment history records"),
    create=extend_schema(description="Create a new user employment history record"),
    retrieve=extend_schema(description="Return a user employment history record"),
    update=extend_schema(description="Update a user employment history record"),
    partial_update=extend_schema(
        description="Partially update a user employment history record"
    ),
    destroy=extend_schema(description="Delete a user employment history record"),
)
class UserEmploymentHistoryViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = UserEmploymentHistory.objects.all()
    serializer_class = UserEmploymentHistorySerializer


class WinViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = Win.objects.all().order_by("-created_at")
    serializer_class = WinSerializer


class WinTypeViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = WinType.objects.all().order_by("name")
    serializer_class = WinTypeSerializer
