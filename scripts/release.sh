#!/bin/bash
# ============================================================
# Release Script - Automatic Version Bump
# ============================================================
# Usage:
#   ./scripts/release.sh patch   # v1.0.0 → v1.0.1 (bug fixes)
#   ./scripts/release.sh minor   # v1.0.0 → v1.1.0 (new features)
#   ./scripts/release.sh major   # v1.0.0 → v2.0.0 (breaking changes)

set -e

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

# ============================================================
# VALIDATE INPUT
# ============================================================
if [ $# -eq 0 ]; then
    echo -e "${RED}Error: Missing argument${NC}"
    echo "Usage: $0 <patch|minor|major>"
    echo ""
    echo "Examples:"
    echo "  $0 patch   # v1.0.0 → v1.0.1 (bug fixes)"
    echo "  $0 minor   # v1.0.0 → v1.1.0 (new features)"
    echo "  $0 major   # v1.0.0 → v2.0.0 (breaking changes)"
    exit 1
fi

BUMP_TYPE=$1

if [[ ! "$BUMP_TYPE" =~ ^(patch|minor|major)$ ]]; then
    echo -e "${RED}Error: Invalid bump type '$BUMP_TYPE'${NC}"
    echo "Must be: patch, minor, or major"
    exit 1
fi

# ============================================================
# GET CURRENT VERSION
# ============================================================
CURRENT_VERSION=$(grep 'version = ' pyproject.toml | head -1 | sed 's/.*"\(.*\)".*/\1/')

if [ -z "$CURRENT_VERSION" ]; then
    echo -e "${RED}Error: Could not find current version in pyproject.toml${NC}"
    exit 1
fi

echo -e "${YELLOW}Current version: ${NC}v$CURRENT_VERSION"

# Parse version
IFS='.' read -r MAJOR MINOR PATCH <<< "$CURRENT_VERSION"

# ============================================================
# CALCULATE NEW VERSION
# ============================================================
case $BUMP_TYPE in
    patch)
        NEW_VERSION="$MAJOR.$MINOR.$((PATCH + 1))"
        ;;
    minor)
        NEW_VERSION="$MAJOR.$((MINOR + 1)).0"
        ;;
    major)
        NEW_VERSION="$((MAJOR + 1)).0.0"
        ;;
esac

echo -e "${GREEN}New version:     ${NC}v$NEW_VERSION"
echo ""

# ============================================================
# CONFIRM
# ============================================================
read -p "Create release v$NEW_VERSION? (y/n) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Release cancelled."
    exit 0
fi

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Creating Release v$NEW_VERSION${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# ============================================================
# UPDATE VERSION IN FILES
# ============================================================
echo -e "${YELLOW}[1/6] Updating version in files...${NC}"

# Update pyproject.toml
sed -i '' "s/version = \"$CURRENT_VERSION\"/version = \"$NEW_VERSION\"/" pyproject.toml

# Update config.py
sed -i '' "s/api_version: str = \"$CURRENT_VERSION\"/api_version: str = \"$NEW_VERSION\"/" src/myproject.core/config.py

echo -e "${GREEN}✓ Version updated in pyproject.toml and config.py${NC}"
echo ""

# ============================================================
# COMMIT VERSION BUMP
# ============================================================
echo -e "${YELLOW}[2/6] Committing version bump...${NC}"

git add pyproject.toml src/myproject.core/config.py
git commit -m "chore: bump version to $NEW_VERSION"

echo -e "${GREEN}✓ Version bump committed${NC}"
echo ""

# ============================================================
# GENERATE CHANGELOG
# ============================================================
echo -e "${YELLOW}[3/6] Generating changelog...${NC}"

# Get previous tag
PREVIOUS_TAG=$(git describe --tags --abbrev=0 2>/dev/null || echo "")

if [ -z "$PREVIOUS_TAG" ]; then
    echo "First release, getting all commits..."
    COMMITS=$(git log --pretty=format:"- %s (%h)" --no-merges)
else
    echo "Getting commits since $PREVIOUS_TAG..."
    COMMITS=$(git log ${PREVIOUS_TAG}..HEAD --pretty=format:"- %s (%h)" --no-merges)
fi

echo ""
echo "Commits in this release:"
echo "$COMMITS"
echo ""

# ============================================================
# CREATE TAG
# ============================================================
echo -e "${YELLOW}[4/6] Creating git tag...${NC}"

git tag -a "v$NEW_VERSION" -m "Release v$NEW_VERSION

$COMMITS"

echo -e "${GREEN}✓ Tag v$NEW_VERSION created${NC}"
echo ""

# ============================================================
# PUSH
# ============================================================
echo -e "${YELLOW}[5/6] Pushing to GitHub...${NC}"

git push origin main
git push origin "v$NEW_VERSION"

echo -e "${GREEN}✓ Pushed to GitHub${NC}"
echo ""

# ============================================================
# DONE
# ============================================================
echo -e "${YELLOW}[6/6] Waiting for GitHub Actions...${NC}"
echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}✅ Release v$NEW_VERSION Created!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo "Next steps:"
echo "  1. GitHub Actions will create the release"
echo "  2. View at: https://github.com/luisfarfan/myproject.api/releases"
echo "  3. Deploy will trigger automatically"
echo ""
echo "API version endpoint:"
echo "  curl https://myproject.pi.duckdns.org/api/v1/version"
echo ""

