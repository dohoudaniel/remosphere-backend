from django.shortcuts import render
from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from .models import Category
from .serializers import CategorySerializer
from users.permissions import IsAdminOrReadOnly

# class IsAdminOrReadOnly(permissions.BasePermission):
#     """
#     Custom permission to allow only admin users to create, update, or delete objects.
#     Read-only requests are allowed for any authenticated user.
#     """

#     def has_permission(self, request, view):
#         # SAFE_METHODS = GET, HEAD, OPTIONS
#         if request.method in permissions.SAFE_METHODS:
#             return request.user and request.user.is_authenticated
#         # Write permissions are only allowed to admin users
# return request.user and request.user.is_authenticated and
# request.user.is_admin


class CategoryViewSet(viewsets.ModelViewSet):
    """
    API endpoint to manage job categories.

    - List & Retrieve: Any authenticated user
    - Create, Update, Delete: Admin only
    """
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAdminOrReadOnly]

    def destroy(self, request, *args, **kwargs):
        """
        Prevent deletion of categories that have associated jobs.
        """
        category = self.get_object()
        
        # Check if any jobs are using this category
        job_count = category.jobs.count()
        
        if job_count > 0:
            return Response(
                {
                    "detail": f"Cannot delete category. {job_count} job(s) are currently using this category. Please reassign or delete those jobs first."
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        return super().destroy(request, *args, **kwargs)
