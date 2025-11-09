# Quick Start Guide - Trading Journal

## Get Started in 5 Minutes

### Step 1: Create a Superuser
Open PowerShell in the project directory and run:
```powershell
python manage.py createsuperuser
```

Enter your desired:
- Username
- Email address
- Password (you'll need to type it twice)

### Step 2: Start the Development Server
```powershell
python manage.py runserver
```

You should see:
```
Starting development server at http://127.0.0.1:8000/
```

### Step 3: Access the Admin Interface
1. Open your browser and go to: `http://127.0.0.1:8000/admin/`
2. Login with the superuser credentials you just created
3. You'll see the admin dashboard with all your models

### Step 4: Create Your First Data

#### Create a Trading Account
1. In the admin, click on "Trading Accounts"
2. Click "Add Trading Account"
3. Fill in:
   - User: Select your user
   - Name: "My Demo Account"
   - Account Type: Manual
   - Broker: "Your Broker Name"
   - Initial Balance: 10000
   - Current Balance: 10000
   - Currency: USD
   - Status: Active
4. Click "Save"

#### Create Your First Trade
1. Click on "Trades"
2. Click "Add Trade"
3. Fill in:
   - User: Select your user
   - Account: Select the account you just created
   - Symbol: EURUSD
   - Direction: Long
   - Position Size: 1.0
   - Entry Price: 1.0850
   - Entry Date: (select today's date and time)
   - Status: Closed
   - Exit Price: 1.0900
   - Exit Date: (select today's date and time)
   - Profit/Loss: 50
4. Click "Save"

#### Create an Observation
1. Click on "Observations"
2. Click "Add Observation"
3. Fill in:
   - User: Select your user
   - Trade: (optional) Select your trade
   - Title: "Strong uptrend on EUR/USD"
   - Description: "Market showing bullish momentum"
4. Click "Save"

#### Add an Event to the Observation
1. After saving the observation, you'll see "Observation Events" inline
2. Click "Add another Observation Event"
3. Fill in:
   - Timestamp: (select date and time)
   - Emotional State: Confident
   - Feelings: "Felt good about the setup"
   - Action Taken: "Entered long position at support"
4. Click "Save"

### Step 5: Verify Everything Works

Check the dashboard view (once templates are created):
```
http://127.0.0.1:8000/dashboard/
```

Check your data in admin:
```
http://127.0.0.1:8000/admin/
```

### Common Commands

**Create migrations after model changes:**
```powershell
python manage.py makemigrations
```

**Apply migrations:**
```powershell
python manage.py migrate
```

**Create superuser:**
```powershell
python manage.py createsuperuser
```

**Run development server:**
```powershell
python manage.py runserver
```

**Open Django shell:**
```powershell
python manage.py shell
```

### Testing the Models in Django Shell

```python
# Open shell
python manage.py shell

# Import models
from accounts.models import User
from trading_accounts.models import TradingAccount
from trades.models import Trade
from observations.models import Observation

# Check data
User.objects.all()
TradingAccount.objects.all()
Trade.objects.all()
Observation.objects.all()
```

### Project Structure Quick Reference
```
Trading Journal/
├── accounts/              # User auth & profiles
│   ├── models.py         # User, UserProfile
│   ├── views.py          # login, logout, register, profile
│   └── urls.py           # /accounts/* routes
│
├── trading_accounts/      # Account management
│   ├── models.py         # TradingAccount
│   ├── views.py          # CRUD operations
│   └── urls.py           # /trading-accounts/* routes
│
├── trades/               # Trade tracking
│   ├── models.py         # Trade
│   ├── views.py          # CRUD operations
│   └── urls.py           # /trades/* routes
│
├── observations/         # Market observations
│   ├── models.py         # Observation, ObservationEvent, EventImage
│   ├── views.py          # CRUD operations
│   └── urls.py           # /observations/* routes
│
├── analytics/            # Dashboard & analytics
│   ├── views.py          # dashboard, analytics
│   └── urls.py           # /, /dashboard/, /analytics/
│
└── trading_journal/      # Main project
    ├── settings.py       # Configuration
    └── urls.py           # Main URL routing
```

### What's Working Now
✅ Database models and relationships
✅ Admin interface with full CRUD
✅ User authentication system
✅ Basic views structure
✅ URL routing

### What Needs to be Added
❌ HTML Templates (login, dashboard, forms, etc.)
❌ CSS Styling (dark mode, responsive design)
❌ JavaScript (image paste, charts)
❌ Forms (ModelForms for each model)
❌ MT5 Integration
❌ Advanced Analytics

### Next Development Priority
1. Create base template with dark mode
2. Create authentication templates
3. Create CRUD forms for each model
4. Add Tailwind CSS or Bootstrap
5. Implement dashboard with charts

---
🎉 **You're all set!** Start by creating a superuser and exploring the admin interface.
