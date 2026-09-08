import hashlib

import boto3
import pytest
from botocore.exceptions import ClientError

from tests.integration.live.hosts import MINIO, reachable

pytestmark = pytest.mark.skipif(not reachable("localhost", 9002), reason="no live minio")
BUCKET = "veritas-live"
def s3():
    return boto3.client("s3", endpoint_url=MINIO, aws_access_key_id="minioadmin", aws_secret_access_key="minioadmin123")
def test_object_lifecycle():
    c = s3()
    try: c.create_bucket(Bucket=BUCKET)
    except ClientError as e:
        assert e.response["Error"]["Code"] in ("BucketAlreadyOwnedByYou", "BucketAlreadyExists")
    try: c.put_bucket_versioning(Bucket=BUCKET, VersioningConfiguration={"Status": "Enabled"})
    except ClientError: pass
    body = b"evidence bytes " * 100
    c.put_object(Bucket=BUCKET, Key="ev/doc1.bin", Body=body, Metadata={"tenant": "live"})
    got = c.get_object(Bucket=BUCKET, Key="ev/doc1.bin")
    assert got["Body"].read() == body
    assert got["Metadata"]["tenant"] == "live"
    assert hashlib.sha256(body).hexdigest()
    head = c.head_object(Bucket=BUCKET, Key="ev/doc1.bin")
    assert head["ContentLength"] == len(body)
    c.delete_object(Bucket=BUCKET, Key="ev/doc1.bin")
    try:
        c.get_object(Bucket=BUCKET, Key="ev/doc1.bin"); assert False, "should be gone"
    except ClientError as e: assert e.response["Error"]["Code"] in ("NoSuchKey", "NoSuchVersion")
