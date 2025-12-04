from rest_framework import viewsets, status
from rest_framework.response import Response
# from rest_framework.permissions import IsAuthenticated

from .models import Company
from .serializers import CompanySerializer
from users.permissions import IsAdminOrReadOnly


class CompanyViewSet(viewsets.ModelViewSet):
    """
    Company Management and Tracking for posted jobs

    Admin → Full CRUD
    Authenticated Users → Read-only
    """
    queryset = Company.objects.all()
    serializer_class = CompanySerializer
    permission_classes = [IsAdminOrReadOnly]

    def destroy(self, request, *args, **kwargs):
        """
        Prevent deletion of companies that have associated jobs.
        """
        company = self.get_object()
        
        # Check if any jobs are using this company
        job_count = company.jobs.count()
        
        if job_count > 0:
            return Response(
                {
                    "detail": f"Cannot delete company. {job_count} job(s) are currently posted by this company. Please reassign or delete those jobs first."
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        return super().destroy(request, *args, **kwargs)
