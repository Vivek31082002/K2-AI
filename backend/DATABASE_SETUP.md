# Database Setup Guide

## Neon Postgres Configuration

### Step 1: Get Your Neon Connection String

1. Go to [Neon Console](https://console.neon.tech/)
2. Select your project
3. Go to the "Connection Details" section
4. Copy your connection string (it will look like):
   ```
   postgresql://username:password@ep-xxxx-xxxx.region.aws.neon.tech/dbname?sslmode=require
   ```

### Step 2: Create Your .env File

1. Copy the `.env.example` file to `.env`:
   ```bash
   cp .env.example .env
   ```
   Or on Windows PowerShell:
   ```powershell
   Copy-Item .env.example .env
   ```

2. Open `.env` and update the following values:

   **Required:**
   - `DATABASE_URL` - Your full Neon connection string
   - `DB_HOST` - Your Neon endpoint (e.g., `ep-xxxx-xxxx.us-east-2.aws.neon.tech`)
   - `DB_NAME` - Your database name
   - `DB_USER` - Your database username
   - `DB_PASSWORD` - Your database password
   - `JWT_SECRET` - A strong random string for JWT token signing

   **Optional (for development):**
   - `NODE_ENV` - Set to `development` or `production`
   - `PORT` - Application port (default: 3000)
   - `WEATHER_API_KEY` - If using weather data integration
   - `POS_API_KEY` - If using POS integration

### Step 3: Run Database Migrations

Execute the schema files in order:

```bash
# Using psql
psql $DATABASE_URL -f database/schemas/00_extensions.sql
psql $DATABASE_URL -f database/schemas/01_organizations_outlets.sql
psql $DATABASE_URL -f database/schemas/02_menu_inventory.sql
psql $DATABASE_URL -f database/schemas/03_sales_orders.sql
psql $DATABASE_URL -f database/schemas/04_staff_scheduling.sql
psql $DATABASE_URL -f database/schemas/05_forecasting_analytics.sql
psql $DATABASE_URL -f database/schemas/06_external_factors.sql
psql $DATABASE_URL -f database/schemas/07_system_integration.sql
```

Or using a single command:
```bash
for file in database/schemas/*.sql; do psql $DATABASE_URL -f "$file"; done
```

### Step 4: Verify Connection

Test your database connection:
```bash
psql $DATABASE_URL -c "SELECT version();"
```

## Environment Variables Reference

### Database Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `DATABASE_URL` | Full connection string | `postgresql://user:pass@host/db?sslmode=require` |
| `DB_HOST` | Database hostname | `ep-xxxx-xxxx.us-east-2.aws.neon.tech` |
| `DB_PORT` | Database port | `5432` |
| `DB_NAME` | Database name | `k2_qsr_db` |
| `DB_USER` | Database username | `neondb_owner` |
| `DB_PASSWORD` | Database password | `your_password` |
| `DB_SSL_MODE` | SSL mode (required for Neon) | `require` |

### Connection Pool Settings

| Variable | Description | Default |
|----------|-------------|---------|
| `DB_POOL_MIN` | Minimum pool connections | `2` |
| `DB_POOL_MAX` | Maximum pool connections | `10` |
| `DB_POOL_IDLE_TIMEOUT_MS` | Idle timeout in ms | `30000` |
| `DB_POOL_CONNECTION_TIMEOUT_MS` | Connection timeout in ms | `2000` |

## Security Notes

⚠️ **IMPORTANT:**
- Never commit `.env` to version control
- The `.env` file is already in `.gitignore`
- Use strong, unique passwords
- Rotate secrets regularly in production
- Use different credentials for development and production

## Troubleshooting

### Connection Issues

1. **SSL Required Error**: Make sure `DB_SSL_MODE=require` is set
2. **Connection Timeout**: Check your Neon project is active and not paused
3. **Authentication Failed**: Verify your username and password in Neon console

### Migration Issues

1. **Extension Error**: Ensure you have permissions to create extensions
2. **Table Already Exists**: Drop existing tables if re-running migrations
3. **Foreign Key Errors**: Run migrations in order (00-07)

## Support

For Neon-specific issues, check:
- [Neon Documentation](https://neon.tech/docs)
- [Neon Support](https://neon.tech/docs/support)

