# Top Story - News Aggregator MVP

Top Story is a Django web application that collects and displays news articles from multiple sources in one place for daily reading. The app fetches articles automatically using RSS feeds and stores them in a database with key details like title, summary, source, publication date, and link.

## Features

- **Global News Coverage**: News from international sources including BBC, CNN, Reuters, TechCrunch, ESPN
- **Nepali News**: Dedicated coverage from Onlinekhabar, Setopati, Nagarik News, The Himalayan Times, My Republica
- **Categorized Content**: Organized by categories (Technology, Sports, Politics, Entertainment, Business, Health, World, Nepal)
- **Smart Search**: Powerful search functionality to find articles by keywords, topics, or sources
- **Mobile-First Design**: Responsive design optimized for mobile devices with smooth user experience
- **Real-Time Updates**: Automatically updated content to keep you informed with the latest developments
- **Admin Interface**: Django admin for managing news sources, categories, and articles

## Technology Stack

- **Backend**: Django 5.2.6
- **Database**: MySQL
- **Frontend**: HTML5, Tailwind CSS, JavaScript
- **News Parsing**: feedparser, BeautifulSoup4
- **Icons**: Font Awesome

## Installation

### Prerequisites

- Python 3.8+
- MySQL 5.7+
- pip (Python package installer)

### Setup Instructions

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd topstory
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Database Setup**
   - Create a MySQL database named `topstory_db`
   - Update database credentials in `topstory/settings.py` if needed:
     ```python
     DATABASES = {
         'default': {
             'ENGINE': 'django.db.backends.mysql',
             'NAME': 'topstory_db',
             'USER': 'your_username',
             'PASSWORD': 'your_password',
             'HOST': 'localhost',
             'PORT': '3306',
         }
     }
     ```

5. **Run migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

6. **Load initial data**
   ```bash
   python manage.py loaddata newsapp/fixtures/initial_data.json
   ```

7. **Create superuser**
   ```bash
   python manage.py createsuperuser
   ```

8. **Run the development server**
   ```bash
   python manage.py runserver
   ```

9. **Access the application**
   - Main site: http://127.0.0.1:8000/
   - Admin interface: http://127.0.0.1:8000/admin/

## Usage

### Fetching News

To fetch news articles from all configured sources:

```bash
python manage.py fetch_news
```

To fetch from a specific source:

```bash
python manage.py fetch_news --source bbc-news
```

To fetch with verbose output:

```bash
python manage.py fetch_news --verbose
```

### Admin Interface

Access the Django admin interface to:
- Manage news sources and their RSS feeds
- Organize articles by categories
- Monitor article statistics and view counts
- Configure source categories and relationships

### API Endpoints

The application provides several API endpoints:

- `GET /api/latest-articles/` - Get latest articles (supports `limit` and `category` parameters)
- `GET /api/categories/` - Get all categories with article counts
- `POST /api/fetch-news/` - Trigger immediate news fetch (admin only)

## Project Structure

```
topstory/
├── manage.py
├── requirements.txt
├── README.md
├── topstory/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
└── newsapp/
    ├── __init__.py
    ├── admin.py
    ├── models.py
    ├── views.py
    ├── urls.py
    ├── services.py
    ├── management/
    │   └── commands/
    │       └── fetch_news.py
    ├── fixtures/
    │   └── initial_data.json
    └── templates/
        └── newsapp/
            ├── base.html
            ├── home.html
            ├── article_detail.html
            ├── category.html
            ├── search.html
            └── about.html
```

## Configuration

### News Sources

News sources are configured in the Django admin interface. Each source includes:
- Name and description
- Website URL and RSS feed URL
- Language and country
- Fetch interval (in minutes)
- Active status

### Categories

Categories are predefined and include:
- Technology
- Sports
- Politics
- Entertainment
- Business
- Health
- World
- Nepal

### Customization

You can customize the application by:
- Adding new news sources in the admin interface
- Modifying category colors and icons in templates
- Adjusting the mobile-first responsive design
- Adding new API endpoints for specific functionality

## Development

### Adding New News Sources

1. Access the Django admin interface
2. Navigate to "News Sources"
3. Add a new source with:
   - Valid RSS feed URL
   - Appropriate category assignments
   - Fetch interval settings

### Customizing Templates

Templates use Tailwind CSS for styling and follow a mobile-first approach:
- Default styles apply to mobile devices
- Use `md:` and `lg:` prefixes for desktop layouts
- Responsive grid systems and flexible layouts

### Database Models

Key models include:
- `Article`: Individual news articles with metadata
- `Category`: News categories with color coding
- `NewsSource`: RSS feed sources with configuration
- `NewsSourceCategory`: Many-to-many relationships

## Deployment

For production deployment:

1. Set `DEBUG = False` in settings.py
2. Configure proper database credentials
3. Set up static file serving
4. Configure web server (nginx/Apache)
5. Set up SSL certificates
6. Configure automated news fetching (cron jobs or Celery)

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is open source and available under the MIT License.

## Support

For support and questions:
- Check the Django documentation
- Review the code comments
- Create an issue in the repository

## Future Enhancements

Potential future features:
- User accounts and personalized feeds
- Push notifications for breaking news
- Social sharing integration
- Advanced filtering and sorting options
- Multi-language support
- News sentiment analysis
- Automated categorization using AI
