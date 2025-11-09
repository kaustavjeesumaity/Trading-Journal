# Trading Journal - Django Application

A comprehensive trading journal web application built with Django to help traders track their performance, analyze their trades, and maintain detailed observations of market conditions and personal trading psychology.

## Features

- **User Management**: Registration, login, and profile management
- **Trading Accounts**: Manage both manual and MT5 trading accounts
- **Trade Management**: Track all your trades with detailed entry/exit information
- **Observations**: Record market observations with multiple events and chart images
- **Dashboard**: Overview of your trading performance
- **Advanced Analytics**: Detailed performance metrics and psychological analysis
- **Dark Mode**: Built-in dark mode support for comfortable viewing

## Tech Stack

- Django 5.1.4
- Django REST Framework
- PostgreSQL (recommended) / SQLite (default)
- Python 3.12+

## Installation

### 1. Clone the repository

```bash
git clone <repository-url>
cd "Trading Journal"
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

**Windows:**
```bash
.\venv\Scripts\activate
```

**Linux/Mac:**
```bash
source venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Run migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Create a superuser

```bash
python manage.py createsuperuser
```

Follow the prompts to create an admin account.

### 7. Run the development server

```bash
python manage.py runserver
```

The application will be available at `http://127.0.0.1:8000/`

## Project Structure

```
Trading Journal/
├── accounts/           # User authentication and profiles
├── trading_accounts/   # Trading account management
├── trades/            # Trade tracking and management
├── observations/      # Market observations and events
├── analytics/         # Dashboard and analytics
├── trading_journal/   # Main project settings
├── static/           # Static files (CSS, JS, images)
├── media/            # User-uploaded files
├── Features/         # Project documentation
├── manage.py         # Django management script
└── requirements.txt  # Python dependencies
```

## Apps Overview

### Accounts
- Custom User model with dark mode preference
- User profiles with additional information
- Authentication views (login, logout, register)

### Trading Accounts
- Support for Manual and MT5 accounts
- Account balance tracking
- MT5 integration capabilities

### Trades
- Comprehensive trade entry system
- Support for LONG/SHORT positions
- Risk management fields (SL/TP)
- Profit/Loss calculations
- Trade filtering and history

### Observations
- Market observation tracking
- Multiple events per observation
- Emotional state tracking
- Image support for chart screenshots
- Link observations to specific trades

### Analytics
- Dashboard with key metrics
- Win/Loss ratios
- Profit/Loss analysis
- Advanced analytics (coming soon)

## Admin Interface

Access the Django admin interface at `http://127.0.0.1:8000/admin/` using your superuser credentials.

The admin interface provides full CRUD operations for:
- Users and Profiles
- Trading Accounts
- Trades
- Observations and Events
- Event Images

## Database Schema

### User (Extended)
- Username, Email, Password
- Dark mode preference
- Timezone settings

### TradingAccount
- Account type (Manual/MT5)
- Broker information
- Balance tracking
- MT5 credentials (encrypted)

### Trade
- Symbol, Direction, Status
- Entry/Exit prices and dates
- Position sizing
- Risk management (SL/TP)
- P/L calculations

### Observation
- Title and description
- Market conditions
- Linked trade (optional)

### ObservationEvent
- Timestamp
- Emotional state
- Feelings and actions
- Technical notes
- Images (clipboard paste support coming soon)

## Development Roadmap

### Phase 1: Core Setup ✅
- [x] Project structure
- [x] Database models
- [x] Admin interface
- [x] Basic views and URLs

### Phase 2: User Interface (In Progress)
- [ ] HTML templates with Tailwind CSS
- [ ] Dark mode implementation
- [ ] Responsive design
- [ ] Forms for all CRUD operations

### Phase 3: MT5 Integration
- [ ] MT5 connection setup
- [ ] Automatic trade import
- [ ] Real-time balance sync

### Phase 4: Advanced Features
- [ ] Chart.js integration for analytics
- [ ] Clipboard image paste for observations
- [ ] Export functionality (CSV, PDF)
- [ ] Advanced filtering and search

### Phase 5: API Development
- [ ] REST API endpoints
- [ ] API documentation
- [ ] Mobile app support

## Configuration

### Database
By default, the project uses SQLite. To use PostgreSQL:

1. Install PostgreSQL
2. Create a database
3. Update `DATABASES` in `settings.py`:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'trading_journal',
        'USER': 'your_username',
        'PASSWORD': 'your_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

### Environment Variables
For production, create a `.env` file with:

```
SECRET_KEY=your-secret-key
DEBUG=False
DATABASE_URL=your-database-url
```

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License.

## Support

For issues, questions, or suggestions, please open an issue on the repository.
