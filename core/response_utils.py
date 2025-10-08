from rest_framework.response import Response
from rest_framework import status
from typing import Any, Dict, Optional


class APIResponse:
    @staticmethod
    def success(data: Any = None, message: str = "Success", status_code: int = status.HTTP_200_OK) -> Response:
        return Response({
            "success": True,
            "message": message,
            "data": data
        }, status=status_code)
    
    @staticmethod
    def error(message: str = "Error occurred", errors: Optional[Dict] = None, status_code: int = status.HTTP_400_BAD_REQUEST) -> Response:
        response_data = {
            "success": False,
            "message": message
        }
        if errors:
            response_data["errors"] = errors
        return Response(response_data, status=status_code)
    
    @staticmethod
    def not_found(message: str = "Resource not found") -> Response:
        return APIResponse.error(message=message, status_code=status.HTTP_404_NOT_FOUND)
    
    @staticmethod
    def unauthorized(message: str = "Unauthorized access") -> Response:
        return APIResponse.error(message=message, status_code=status.HTTP_401_UNAUTHORIZED)
    
    @staticmethod
    def forbidden(message: str = "Access forbidden") -> Response:
        return APIResponse.error(message=message, status_code=status.HTTP_403_FORBIDDEN)
    
    @staticmethod
    def server_error(message: str = "Internal server error") -> Response:
        return APIResponse.error(message=message, status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @staticmethod
    def validation_error(errors: Dict, message: str = "Validation failed") -> Response:
        return APIResponse.error(message=message, errors=errors, status_code=status.HTTP_422_UNPROCESSABLE_ENTITY)
    
    @staticmethod
    def created(data: Any = None, message: str = "Resource created successfully") -> Response:
        return APIResponse.success(data=data, message=message, status_code=status.HTTP_201_CREATED)
    
    @staticmethod
    def no_content(message: str = "No content") -> Response:
        return APIResponse.success(data=None, message=message, status_code=status.HTTP_204_NO_CONTENT)