
import boto3
from functools import lru_cache
from app.core.config import get_settings


@lru_cache
def get_cognito_client():
    settings = get_settings()

    return boto3.client(
        "cognito-idp",
        region_name=settings.AWS_REGION,
        aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
        aws_secret_access_key=(
            settings.AWS_SECRET_ACCESS_KEY.get_secret_value()
        ),
    )
