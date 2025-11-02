# Quick Start Guide

## 1. Install Dependencies

```bash
# Make sure you have Poetry installed
poetry --version

# If not, install it:
curl -sSL https://install.python-poetry.org | python3 -

# Install project dependencies
poetry install
```

## 2. Start PostgreSQL Database

```bash
# Start PostgreSQL using Docker Compose
docker-compose up -d postgres

# Wait a few seconds for PostgreSQL to initialize
sleep 5
```

## 3. Configure Environment

```bash
# Copy the environment template
cp env.example .env

# Edit .env if needed (defaults should work for development)
```

## 4. Run Database Migrations

```bash
# Apply database migrations
make db-upgrade

# (Optional) Initialize with sample data
make db-init
```

## 5. Run the API

```bash
# Start the development server
make dev
```

Or manually:

```bash
poetry run uvicorn myproject.api.main:app --reload
```

## 6. Test the API

Open your browser and visit:

- **Swagger UI (Interactive Docs)**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **API Root**: http://localhost:8000

### Test with curl

```bash
# Health check
curl http://localhost:8000/api/v1/health

# Register a new user
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "demo@example.com",
    "full_name": "Demo User",
    "password": "password123"
  }'

# Login
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "demo@example.com",
    "password": "password123"
  }'

# Get your profile (use the access_token from login response)
curl http://localhost:8000/api/v1/users/me \
  -H "Authorization: Bearer <access_token>"

# Example: Create an item (items API)
curl -X POST http://localhost:8000/api/v1/items \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test Item",
    "description": "A test item",
    "price": 29.99,
    "is_available": true
  }'
```

## 7. Run Tests

```bash
make test
```

Or manually:

```bash
poetry run pytest
```

## 8. Code Quality

```bash
# Format code
make format

# Run linter
make lint

# Type checking
make type-check

# Run all checks
make all
```

## 9. Development Workflow

1. **Create a new feature branch**
   ```bash
   git checkout -b feature/my-feature
   ```

2. **Install pre-commit hooks** (optional but recommended)
   ```bash
   make pre-commit
   ```

3. **Make your changes**

4. **Run tests and linting**
   ```bash
   make all
   ```

5. **Commit and push**
   ```bash
   git add .
   git commit -m "Add my feature"
   git push origin feature/my-feature
   ```

## Common Commands

### API Commands
```bash
make help           # Show all available commands
make dev            # Run development server
make test           # Run tests
make format         # Format code with black
make lint           # Run linter
make type-check     # Run type checking
make clean          # Clean generated files
make all            # Run all checks
```

### Database Commands
```bash
make db-migrate msg="description"  # Create new migration
make db-upgrade                    # Apply migrations
make db-downgrade                  # Rollback last migration
make db-reset                      # Reset database
make db-history                    # Show migration history
make db-init                       # Initialize with sample data
```

## Next Steps

1. **Add Database Integration**
   - Uncomment SQLAlchemy models
   - Configure database connection in `.env`
   - Run migrations with Alembic

2. **Add Authentication**
   - Implement JWT token authentication
   - Use python-jose and passlib (already included)

3. **Add More Endpoints**
   - Create new routers in `src/myproject.api/routes/`
   - Define schemas in `src/myproject.api/schemas/`

4. **Deploy**
   - Use Docker for containerization
   - Deploy to AWS, GCP, or Heroku
   - Configure production environment variables

## Troubleshooting

### Poetry not found
```bash
export PATH="$HOME/.local/bin:$PATH"
```

### Port 8000 already in use
```bash
# Change port in .env or use different port
poetry run uvicorn myproject.api.main:app --reload --port 8001
```

### PostgreSQL connection error
```bash
# Check if PostgreSQL is running
docker-compose ps

# Restart PostgreSQL
docker-compose restart postgres

# View PostgreSQL logs
docker-compose logs postgres
```

### Module not found
```bash
# Reinstall dependencies
poetry install --no-cache
```

### Database schema out of sync
```bash
# Reset database and apply all migrations
make db-reset
```

## Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Pydantic Documentation](https://docs.pydantic.dev/)
- [Poetry Documentation](https://python-poetry.org/docs/)
- [Project API Docs](./docs/API.md)

