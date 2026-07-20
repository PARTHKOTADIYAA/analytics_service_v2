import os
import boto3
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy import event
from sqlalchemy.pool import NullPool
import ssl

print("database.py started")

# Load Environment Variables
AWS_REGION = os.getenv("AWS_REGION", "ap-south-1")
RDS_ENDPOINT_RAW = os.getenv("DB_HOST", "")
RDS_ENDPOINT = RDS_ENDPOINT_RAW.split(":")[0] if RDS_ENDPOINT_RAW else ""
PORT = int(os.getenv("DB_PORT", 3306))
DB_USER = os.getenv("DB_USER", "analytics_user")
DATABASE_NAME = os.getenv("DB_NAME", "sapana")


def get_db_token():
    """Generate a short-lived IAM auth token for RDS. Called fresh on every connection."""
    client = boto3.client("rds", region_name=AWS_REGION)
    host = RDS_ENDPOINT.split(":")[0] if RDS_ENDPOINT else ""
    return client.generate_db_auth_token(
        DBHostname=host,
        Port=PORT,
        DBUsername=DB_USER,
        Region=AWS_REGION,
    )


DATABASE_URL = f"mysql+aiomysql://{DB_USER}:dummy_password@{RDS_ENDPOINT}:{PORT}/{DATABASE_NAME}"

# IAM auth requires SSL
ssl_context = ssl.create_default_context()

async_engine = create_async_engine(
    DATABASE_URL,
    echo=False,
    poolclass=NullPool,
    connect_args={"ssl": ssl_context},
)


@event.listens_for(async_engine.sync_engine, "do_connect")
def receive_do_connect(dialect, conn_rec, cargs, cparams):
    """Replace dummy_password with a fresh IAM token on every connection."""
    cparams["password"] = get_db_token()


AsyncSessionLocal = sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

Base = declarative_base()


async def get_db():
    async with AsyncSessionLocal() as session:
        yield session
