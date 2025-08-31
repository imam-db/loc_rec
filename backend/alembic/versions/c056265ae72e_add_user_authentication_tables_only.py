"""Add user authentication tables only

Revision ID: c056265ae72e
Revises: 6ab1ca1a16e3
Create Date: 2025-08-31 14:31:41.792258

"""
from alembic import op
import sqlalchemy as sa
import geoalchemy2


# revision identifiers, used by Alembic.
revision = 'c056265ae72e'
down_revision = '240f5623b316'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create subscription tier enum if it doesn't exist
    from sqlalchemy.dialects import postgresql
    subscription_tier_enum = postgresql.ENUM(
        'free', 'pro', 'business', 'enterprise',
        name='subscriptiontier'
    )
    
    # Check if enum exists before creating
    connection = op.get_bind()
    result = connection.execute(
        sa.text("SELECT 1 FROM pg_type WHERE typname = 'subscriptiontier'")
    ).fetchone()
    
    if not result:
        subscription_tier_enum.create(connection)
    
    # Create users table using raw SQL to avoid enum issues
    op.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            email VARCHAR(255) UNIQUE NOT NULL,
            password_hash VARCHAR(255) NOT NULL,
            full_name VARCHAR(255),
            subscription_tier subscriptiontier DEFAULT 'free' NOT NULL,
            api_quota_used INTEGER DEFAULT 0 NOT NULL,
            api_quota_reset DATE DEFAULT CURRENT_DATE NOT NULL,
            is_active BOOLEAN DEFAULT true NOT NULL,
            is_verified BOOLEAN DEFAULT false NOT NULL,
            created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL,
            updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL,
            last_login TIMESTAMP WITH TIME ZONE,
            phone VARCHAR(20),
            company VARCHAR(255),
            business_type VARCHAR(100)
        );
    """)
    
    # Create api_usage table using raw SQL
    op.execute("""
        CREATE TABLE IF NOT EXISTS api_usage (
            id SERIAL PRIMARY KEY,
            user_id UUID,
            endpoint VARCHAR(255) NOT NULL,
            lat VARCHAR(20),
            lon VARCHAR(20),
            category VARCHAR(100),
            response_time_ms INTEGER,
            success BOOLEAN DEFAULT true NOT NULL,
            error_code VARCHAR(50),
            ip_address VARCHAR(45),
            user_agent TEXT,
            created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL
        );
    """)
    
    # Create indexes using raw SQL to avoid conflicts
    op.execute("CREATE INDEX IF NOT EXISTS ix_users_id ON users(id);")
    op.execute("CREATE UNIQUE INDEX IF NOT EXISTS ix_users_email ON users(email);")
    op.execute("CREATE INDEX IF NOT EXISTS ix_api_usage_id ON api_usage(id);")
    op.execute("CREATE INDEX IF NOT EXISTS ix_api_usage_user_id ON api_usage(user_id);")
    op.execute("CREATE INDEX IF NOT EXISTS ix_api_usage_endpoint ON api_usage(endpoint);")
    op.execute("CREATE INDEX IF NOT EXISTS ix_api_usage_user_date ON api_usage(user_id, created_at);")
    op.execute("CREATE INDEX IF NOT EXISTS ix_api_usage_endpoint_date ON api_usage(endpoint, created_at);")


def downgrade() -> None:
    # Drop indexes
    op.drop_index('ix_api_usage_endpoint_date', table_name='api_usage')
    op.drop_index('ix_api_usage_user_date', table_name='api_usage')
    op.drop_index(op.f('ix_api_usage_endpoint'), table_name='api_usage')
    op.drop_index(op.f('ix_api_usage_user_id'), table_name='api_usage')
    op.drop_index(op.f('ix_api_usage_id'), table_name='api_usage')
    
    # Drop tables
    op.drop_table('api_usage')
    
    op.drop_index(op.f('ix_users_email'), table_name='users')
    op.drop_index(op.f('ix_users_id'), table_name='users')
    op.drop_table('users')
    
    # Drop enum
    from sqlalchemy.dialects import postgresql
    subscription_tier_enum = postgresql.ENUM(name='subscriptiontier')
    subscription_tier_enum.drop(op.get_bind())