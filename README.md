# ByteAllEnergy Admin - Team Management Backend

A Django REST API backend for team management with categories, member profiles, and metadata. Built with modern Django practices and scalable architecture.

## Features

- **Team Categories**: Organize team members by categories
- **Team Members**: Complete profiles with photos, expertise, and contact info
- **Team Metadata**: Statistics and achievements
- **Django Admin**: Enhanced admin interface with ImageKit integration
- **REST API**: Full CRUD operations with filtering and search
- **API Documentation**: Auto-generated OpenAPI/Swagger docs
- **Docker Support**: Containerized development and production

## Tech Stack

- **Backend**: Django 5.0+, Python 3.11+
- **Database**: PostgreSQL
- **API**: Django REST Framework
- **Image Processing**: ImageKit with Pillow
- **Documentation**: drf-spectacular
- **Containerization**: Docker & Docker Compose

## Quick Start

### Using Docker (Recommended)

1. **Clone and setup**:
   ```bash
   git clone <repository-url>
   cd admin.byteallenergy.com
   cp .env.example .env
   ```

2. **Start services**:
   ```bash
   docker-compose up -d
   ```

3. **Run migrations**:
   ```bash
   docker-compose exec web python manage.py migrate
   ```

4. **Create superuser**:
   ```bash
   docker-compose exec web python manage.py createsuperuser
   ```

5. **Access the application**:
   - API: http://localhost:8000/api/docs/
   - Admin: http://localhost:8000/admin/

### Local Development

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Setup database**:
   ```bash
   # Install PostgreSQL and create database
   createdb byteallenergy_admin
   ```

3. **Configure environment**:
   ```bash
   cp .env.example .env
   # Edit .env with your database settings
   ```

4. **Run migrations**:
   ```bash
   python manage.py migrate
   ```

5. **Create superuser**:
   ```bash
   python manage.py createsuperuser
   ```

6. **Start development server**:
   ```bash
   python manage.py runserver
   ```

## API Endpoints

### Team Categories
- `GET /api/v1/team/categories/` - List categories
- `POST /api/v1/team/categories/` - Create category
- `GET /api/v1/team/categories/{id}/` - Get category
- `PUT /api/v1/team/categories/{id}/` - Update category
- `DELETE /api/v1/team/categories/{id}/` - Delete category
- `GET /api/v1/team/categories/{id}/members/` - Get category members

### Team Members
- `GET /api/v1/team/members/` - List members (filterable)
- `POST /api/v1/team/members/` - Create member
- `GET /api/v1/team/members/{id}/` - Get member
- `PUT /api/v1/team/members/{id}/` - Update member
- `DELETE /api/v1/team/members/{id}/` - Delete member
- `GET /api/v1/team/members/leaders/` - Get team leaders
- `GET /api/v1/team/members/by_category/` - Get members by category
- `GET /api/v1/team/members/search/` - Advanced search

### Team Metadata
- `GET /api/v1/team/metadata/` - List metadata
- `POST /api/v1/team/metadata/` - Create metadata
- `GET /api/v1/team/metadata/{id}/` - Get metadata
- `PUT /api/v1/team/metadata/{id}/` - Update metadata
- `DELETE /api/v1/team/metadata/{id}/` - Delete metadata
- `GET /api/v1/team/metadata/statistics/` - Get team statistics

### Documentation
- `GET /api/schema/` - OpenAPI schema
- `GET /api/docs/` - Swagger UI

## API Usage Examples

### Get all team members
```bash
curl -X GET "http://localhost:8000/api/v1/team/members/"
```

### Filter members by category
```bash
curl -X GET "http://localhost:8000/api/v1/team/members/?category=1"
```

### Search members
```bash
curl -X GET "http://localhost:8000/api/v1/team/members/search/?q=developer"
```

### Create a team member
```bash
curl -X POST "http://localhost:8000/api/v1/team/members/" \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "John Doe",
    "position": "Senior Developer",
    "email": "john@example.com",
    "category": 1,
    "is_leader": false,
    "expertise_tags": ["Python", "Django", "React"]
  }'
```

## Models

### TeamCategory
- `name`: Category name (unique)
- `description`: Category description
- `created_at`, `updated_at`: Timestamps

### TeamMember
- `photo`: Profile photo with automatic thumbnails
- `full_name`: Member's full name
- `position`: Job position
- `description`: Bio/description
- `expertise_tags`: JSON array of skills
- `is_leader`: Leadership flag
- `email`: Contact email
- `linkedin_url`: LinkedIn profile
- `category`: Foreign key to TeamCategory
- `order`: Manual sorting order

### TeamMetadata
- `number`: Numeric value
- `title`: Metadata title
- `order`: Display order
- `created_at`, `updated_at`: Timestamps

## Development

### Project Structure
```
admin.byteallenergy.com/
├── config/                 # Django settings
│   ├── settings/          # Environment-specific settings
│   └── urls.py           # Main URL configuration
├── apps/
│   └── team/             # Team management app
│       ├── models.py     # Data models
│       ├── serializers.py # API serializers
│       ├── views.py      # API views
│       ├── admin.py     # Django admin
│       ├── services.py  # Business logic
│       └── urls.py      # App URLs
├── docker-compose.yml    # Docker services
├── Dockerfile           # Container configuration
└── requirements.txt     # Python dependencies
```

### Adding New Features

1. **Create new models** in `apps/team/models.py`
2. **Add serializers** in `apps/team/serializers.py`
3. **Create views** in `apps/team/views.py`
4. **Update admin** in `apps/team/admin.py`
5. **Add URLs** in `apps/team/urls.py`
6. **Run migrations**: `python manage.py makemigrations && python manage.py migrate`

### Code Quality

- **Type hints**: All functions include type annotations
- **Docstrings**: Comprehensive documentation
- **Error handling**: Proper exception handling
- **Security**: Environment variables for sensitive data
- **Performance**: Database optimizations with select_related/prefetch_related

## Production Deployment

### Environment Variables
```bash
SECRET_KEY=your-production-secret-key
DEBUG=False
DB_NAME=byteallenergy_admin_prod
DB_USER=your_db_user
DB_PASSWORD=your_db_password
DB_HOST=your_db_host
DB_PORT=5432
```

### Docker Production
```bash
# Build production image
docker build -t byteallenergy-admin .

# Run with production settings
docker run -d \
  --env-file .env \
  -p 8000:8000 \
  byteallenergy-admin
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is proprietary software for ByteAllEnergy.
