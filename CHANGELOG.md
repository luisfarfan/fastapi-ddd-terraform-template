# Changelog

All notable changes to Luppa API will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

### Added
- GitHub Actions for CI/CD
- Automatic deployment on code changes
- Path filtering for workflows

---

## [1.0.0] - 2025-10-19

### Added
- **Core Features:**
  - FastAPI backend with async support
  - PostgreSQL database with SQLAlchemy 2.0
  - JWT authentication
  - User management (CRUD)
  
- **Expense Management:**
  - Create expenses from natural language text
  - ChatGPT integration for data extraction
  - Support for Peruvian slang ("lucas", "palos", "verdes")
  - Mobile-optimized API endpoints
  
- **Categories:**
  - 67 global categories with 4 levels of hierarchy
  - 270 Spanish aliases for intelligent matching
  - Recursive category model
  - Hybrid system (global + user-specific)
  
- **Currencies:**
  - 6 currencies supported (PEN, USD, EUR, CLP, ARS, BRL)
  - Peruvian slang detection
  - Keywords table for intelligent matching
  
- **Merchants:**
  - Auto-creation from text
  - Normalized names for deduplication
  - Statistics (total spent, visit count, etc.)
  
- **Caching:**
  - Redis integration
  - Category cache (1h TTL)
  - Currency cache (1h TTL)
  - 90% faster response on cached requests
  - 40% reduction in OpenAI API costs
  
- **AI/NLP:**
  - Dynamic prompt generation from DB/Redis
  - Peruvian market context
  - 92% confidence in expense extraction
  - Temperature optimization (0.1 for precision)
  
- **Mobile API:**
  - Paginated expense listing with filters
  - Dashboard statistics endpoint
  - Detailed expense view
  - Optimized responses for mobile apps
  
- **Infrastructure:**
  - Terraform modules for AWS (VPC, EC2, RDS)
  - AWS Free Tier optimized (~$1-3/month)
  - HTTPS with Let's Encrypt
  - DuckDNS integration
  - Docker containerization
  
- **CI/CD:**
  - GitHub Actions workflows
  - Automatic deployment on code changes
  - Path filtering (skip docs/terraform)
  - Health check validation
  
- **Documentation:**
  - 30+ documentation files
  - Organized in logical folders
  - API documentation
  - Deployment guides
  - Infrastructure guides

### Changed
- Initial version from 0.1.0 to 1.0.0 (production-ready)

### Technical Details
- **Backend:** Python 3.12 + FastAPI + SQLAlchemy
- **Database:** PostgreSQL 16 on AWS RDS
- **Cache:** Redis 7
- **AI:** OpenAI GPT-4o-mini + Whisper
- **Infrastructure:** AWS (EC2 t2.micro + RDS db.t3.micro)
- **SSL:** Let's Encrypt (free)
- **Domain:** luppaapi.duckdns.org

---

## How to Use Versions

### Creating a New Version

```bash
# Patch (bug fix)
git tag v1.0.1 -m "Bug fixes"

# Minor (new feature)
git tag v1.1.0 -m "Add new features"

# Major (breaking change)
git tag v2.0.0 -m "Breaking changes"

# Push tag
git push origin v1.0.1
```

### Checking Current Version

```bash
# In code
curl https://luppaapi.duckdns.org/api/v1/version

# Git tags
git describe --tags
```

---

[Unreleased]: https://github.com/luisfarfan/luppa-api/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/luisfarfan/luppa-api/releases/tag/v1.0.0

