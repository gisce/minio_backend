# Minio Storage server

[![Minio Backend Tests](https://github.com/gisce/minio_backend/actions/workflows/minio_tests.yml/badge.svg)](https://github.com/gisce/minio_backend/actions/workflows/minio_tests.yml)

Store files in a [MinIO server](https://min.io/) or another S3-compatible service.
The `ir_attachment_minio` module uses this backend for ERP attachments.

## Configuration

Set these options in the ERP configuration file under `[options]` or through the
corresponding environment variables.

| ERP option | Environment variable | Purpose | Default |
| --- | --- | --- | --- |
| `minio_endpoint` | `OPENERP_MINIO_ENDPOINT` | S3 API hostname with an optional port. Omit the URL scheme and bucket name. | Required |
| `minio_access_key` | `OPENERP_MINIO_ACCESS_KEY` | S3 access key. | Required |
| `minio_secret_key` | `OPENERP_MINIO_SECRET_KEY` | S3 secret key. | Required |
| `minio_secure` | `OPENERP_MINIO_SECURE` | Set to `True` to connect over HTTPS. | `False` |
| `minio_region` | `OPENERP_MINIO_REGION` | S3 region for signing requests and creating buckets. Use the region that matches your endpoint. | Unset, SDK defaults apply |
| `minio_bucket_attachment` | `OPENERP_MINIO_BUCKET_ATTACHMENT` | Bucket used by `ir_attachment_minio`. `S3File` fields declare their own bucket. | `attachments` |

`minio_region` is optional. Existing installations can keep their current
configuration. The backend checks whether a bucket exists before creating it.
When a region is set, the backend sends it as the location for bucket creation.

### Self-hosted MinIO

Example for a local MinIO API served over HTTP with its default region.

```ini
[options]
minio_endpoint = localhost:9000
minio_access_key = YOUR_MINIO_ACCESS_KEY
minio_secret_key = YOUR_MINIO_SECRET_KEY
minio_secure = False
```

### Hetzner Object Storage

Example for Falkenstein (`fsn1`). Use the matching regional endpoint and region
for your deployment. [Hetzner Object Storage endpoints](https://docs.hetzner.com/storage/object-storage/overview/#available-endpoints)

```sh
export OPENERP_MINIO_ENDPOINT=fsn1.your-objectstorage.com
export OPENERP_MINIO_ACCESS_KEY=YOUR_HETZNER_ACCESS_KEY
export OPENERP_MINIO_SECRET_KEY=YOUR_HETZNER_SECRET_KEY
export OPENERP_MINIO_SECURE=True
export OPENERP_MINIO_REGION=fsn1
export OPENERP_MINIO_BUCKET_ATTACHMENT=my-erp-attachments
```

## Define binary columns

```python
from osv import osv, fields
from minio_backend.fields import S3File

class ExampleObject(osv.osv):
    _name = 'example.object'
    _columns = {
        'name': fields.char('Name', size=64),
        'file': S3File('File', 'test')
    }

    
ExampleObject()
```

## API

`class S3File(string, bucket)`:

# Azure Blob Storage

[![Azure Backend Tests](https://github.com/gisce/minio_backend/actions/workflows/azure_tests.yml/badge.svg)](https://github.com/gisce/minio_backend/actions/workflows/azure_tests.yml)

Store files into an [Azure Blob Storage](https://azure.microsoft.com/en-us/services/storage/blobs/) which is a highly scalable object storage solution from Microsoft.

## Define binary columns

```python
from osv import osv, fields
from azure_backend.fields import AzureBlobFile

class ExampleObject(osv.osv):
    _name = 'example.object'
    _columns = {
        'name': fields.char('Name', size=64),
        'file': AzureBlobFile('File', 'test')
    }

ExampleObject()
```

## API

`class AzureBlobFile(string, container_name)`

## Infra and configuration

See [Azure module configuration](docs/azure.md) for the Azure Blob Storage infrastructure requirements, supported authentication modes and ERP configuration values needed by these modules.
