import logging

logger = logging.getLogger('openerp.' + __name__)


def get_minio_client(bucket=None):
    """Return a configured S3 client and ensure the bucket exists if supplied."""
    from minio import Minio
    from tools.config import config
    endpoint = config.get('minio_endpoint')
    access_key = config.get('minio_access_key')
    secret_key = config.get('minio_secret_key')
    secure = config.get('minio_secure', False)
    region = config.get('minio_region')
    if not (endpoint and access_key and secret_key):
        raise ValueError('Missing Minio Server configuration')
    if not secure:
        logger.warning('Using an insecure connection to Minio server.')
    options = {'region': region} if region else {}
    client = Minio(
        endpoint, access_key=access_key, secret_key=secret_key, secure=secure,
        **options
    )
    if bucket is not None:
        ensure_bucket(client, bucket, region)
    return client


def ensure_bucket(client, bucket, region=None):
    """Create a missing bucket with the configured S3 region, if any."""
    if client.bucket_exists(bucket):
        return
    if region:
        client.make_bucket(bucket, location=region)
    else:
        client.make_bucket(bucket)
