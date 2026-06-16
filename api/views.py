from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.db import transaction
from django.db.models import Q, Count
from .models import Company, KBEntry, QueryLog
from .permissions import IsAdminUser

class RegisterView(APIView):
    authentication_classes = []
    permission_classes = []

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        company_name = request.data.get('company_name')
        email = request.data.get('email')

        if not username or not password or not company_name or not email:
            return Response(
                {"error": "username, password, company_name, and email are required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if User.objects.filter(username=username).exists():
            return Response(
                {"error": "Username already exists"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            with transaction.atomic():
                user = User.objects.create_user(
                    username=username,
                    password=password,
                    email=email
                )
                # The post_save signal automatically created the company profile.
                # Now we retrieve and update the company_name.
                company = user.company
                company.company_name = company_name
                company.save()

            refresh = RefreshToken.for_user(user)
            return Response({
                "username": user.username,
                "company_name": company.company_name,
                "api_key": company.api_key,
                "access": str(refresh.access_token)
            }, status=status.HTTP_201_CREATED)

        except Exception as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )


class LoginView(APIView):
    authentication_classes = []
    permission_classes = []

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')

        if not username or not password:
            return Response(
                {"error": "username and password are required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        user = authenticate(username=username, password=password)
        if user is None:
            return Response(
                {"error": "Invalid username or password"},
                status=status.HTTP_401_UNAUTHORIZED
            )

        try:
            company = user.company
            refresh = RefreshToken.for_user(user)
            return Response({
                "access": str(refresh.access_token),
                "company_name": company.company_name,
                "api_key": company.api_key
            }, status=status.HTTP_200_OK)
        except Company.DoesNotExist:
            return Response(
                {"error": "Company profile does not exist for this user"},
                status=status.HTTP_400_BAD_REQUEST
            )


class KBQueryView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        search_term = request.data.get('search')
        if search_term is None or str(search_term).strip() == '':
            return Response(
                {"error": "search field is required and cannot be blank"},
                status=status.HTTP_400_BAD_REQUEST
            )

        search_term = str(search_term)

        try:
            company = request.user.company
        except Company.DoesNotExist:
            return Response(
                {"error": "User does not have an associated Company profile"},
                status=status.HTTP_400_BAD_REQUEST
            )

        with transaction.atomic():
            results = KBEntry.objects.filter(
                Q(question__icontains=search_term) |
                Q(answer__icontains=search_term)
            )
            count = results.count()
            
            # Write QueryLog entry
            QueryLog.objects.create(
                company=company,
                search_term=search_term,
                results_count=count
            )

            # Format the output matching success response format
            formatted_results = [
                {
                    "id": str(entry.id),
                    "question": entry.question,
                    "answer": entry.answer,
                    "category": entry.category
                }
                for entry in results
            ]

        return Response({
            "search": search_term,
            "count": count,
            "results": formatted_results
        }, status=status.HTTP_200_OK)


class AdminUsageSummaryView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        # 1. Total queries
        total_queries = QueryLog.objects.aggregate(total=Count('id'))['total'] or 0

        # 2. Active companies
        active_companies = QueryLog.objects.values('company').distinct().count()

        # 3. Top search terms
        top_terms_qs = QueryLog.objects.values('search_term').annotate(
            count=Count('id')
        ).order_by('-count')[:5]

        top_search_terms = [
            {
                "search_term": item['search_term'],
                "count": item['count']
            }
            for item in top_terms_qs
        ]

        return Response({
            "total_queries": total_queries,
            "active_companies": active_companies,
            "top_search_terms": top_search_terms
        }, status=status.HTTP_200_OK)
