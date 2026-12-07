import unittest

from minio import Minio
from minio.error import InvalidArgumentError
from mock import Mock, patch
from tools import config

from minio_backend.fields import S3File
from minio_backend.minio_backend import ensure_bucket, get_minio_client


class TestMinioRegion(unittest.TestCase):
    def setUp(self):
        settings = patch.dict(config.options, {
            'minio_endpoint': 's3.example.com',
            'minio_access_key': 'access-key',
            'minio_secret_key': 'secret-key',
            'minio_secure': True,
        }, clear=True)
        settings.start()
        self.addCleanup(settings.stop)
        constructor = patch('minio.Minio', autospec=True)
        self.minio = constructor.start()
        self.addCleanup(constructor.stop)

    def test_client_with_region(self):
        config['minio_region'] = 'eu-central-1'

        self.assertIs(get_minio_client(), self.minio.return_value)

        self.minio.assert_called_once_with(
            's3.example.com', access_key='access-key', secret_key='secret-key',
            secure=True, region='eu-central-1'
        )
        self.minio.return_value.bucket_exists.assert_not_called()

    def test_client_without_region(self):
        self.assertIs(get_minio_client(), self.minio.return_value)

        self.minio.assert_called_once_with(
            's3.example.com', access_key='access-key', secret_key='secret-key',
            secure=True
        )

    def test_client_with_empty_region(self):
        config['minio_region'] = ''

        get_minio_client()

        self.minio.assert_called_once_with(
            's3.example.com', access_key='access-key', secret_key='secret-key',
            secure=True
        )

    def test_missing_bucket_with_region(self):
        config['minio_region'] = 'eu-central-1'
        client = self.minio.return_value
        client.bucket_exists.return_value = False

        self.assertIs(get_minio_client('attachments'), client)

        client.bucket_exists.assert_called_once_with('attachments')
        client.make_bucket.assert_called_once_with(
            'attachments', location='eu-central-1'
        )

    def test_missing_bucket_without_region(self):
        client = self.minio.return_value
        client.bucket_exists.return_value = False

        get_minio_client('attachments')

        client.bucket_exists.assert_called_once_with('attachments')
        client.make_bucket.assert_called_once_with('attachments')

    def test_existing_bucket_is_reused(self):
        client = Mock(spec=Minio)
        client.bucket_exists.return_value = True

        ensure_bucket(client, 'attachments', region='eu-central-1')

        client.bucket_exists.assert_called_once_with('attachments')
        client.make_bucket.assert_not_called()

    def test_bucket_check_error_propagates(self):
        client = Mock(spec=Minio)
        client.bucket_exists.side_effect = RuntimeError('Bucket check failed')

        with self.assertRaises(RuntimeError) as raised:
            ensure_bucket(client, 'attachments')

        self.assertIs(raised.exception, client.bucket_exists.side_effect)
        client.make_bucket.assert_not_called()

    def test_bucket_creation_error_propagates(self):
        client = Mock(spec=Minio)
        client.bucket_exists.return_value = False
        client.make_bucket.side_effect = InvalidArgumentError('Invalid location')

        with self.assertRaises(InvalidArgumentError) as raised:
            ensure_bucket(client, 'attachments', region='eu-central-1')

        self.assertIs(raised.exception, client.make_bucket.side_effect)

    @patch.object(S3File, 'get_oids', return_value={})
    @patch('minio_backend.minio_backend.ensure_bucket')
    def test_s3file_get_uses_shared_bucket_check(self, ensure, get_oids):
        config['minio_region'] = 'eu-central-1'
        field = S3File('File', 'attachments')

        self.assertEqual(field.get(None, None, [1], 'file'), {})

        ensure.assert_called_once_with(
            self.minio.return_value, 'attachments', 'eu-central-1'
        )

    @patch.object(S3File, 'get_oids', return_value={})
    @patch('minio_backend.minio_backend.ensure_bucket')
    def test_s3file_set_uses_shared_bucket_check(self, ensure, get_oids):
        config['minio_region'] = 'eu-central-1'
        field = S3File('File', 'attachments')

        field.set(None, None, 1, 'file', False)

        ensure.assert_called_once_with(
            self.minio.return_value, 'attachments', 'eu-central-1'
        )
