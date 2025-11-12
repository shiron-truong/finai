# Balance - Bloomberg Asia Vietnam 2025

**[English Version](README_EN.md)** | **[Vietnamese Version](README.md)**

**FULLY PACKAGED VERSION: Run anywhere with 1 click!**

Balance is a professional financial news platform, designed in Bloomberg Asia style with a modern black interface, integrated real-time market data, and Superdesk content management system.

## 📦 Distribution

The project is packaged into 2 files:

1. **Balance-Full-2025-Nov11.zip** (~280MB)
   - Code, scripts, configs
   - Docker images will be pulled automatically on first run
   - Crawler scripts to collect data

2. **Balance-Full.ova** (separate download)
   - Virtual machine image for Proxmox
   - Pre-installed everything, run immediately without setup

## 🚀 Quick Start

### Windows
```bash
# Double click file
1_CLICK_START.bat
```

### macOS / Linux
```bash
chmod +x 1_CLICK_START.sh
./1_CLICK_START.sh
```

### Proxmox
```bash
# SSH into Proxmox node
./1_CLICK_START_PROXMOX.sh
# Or manual import:
qm importovf 999 Balance-Full.ovf local-lvm
qm start 999
```

After startup, access:
- **Frontend**: http://localhost:3000
- **Superdesk Admin**: http://localhost:8080

**Default login credentials:**
- Email: `admin@balance.vn`
- Password: `Balance2025!`

## 📁 Project Structure

```
Balance-Full-2025-Nov11/
├── 1_CLICK_START.bat              # Windows launcher
├── 1_CLICK_START.sh               # macOS/Linux launcher
├── 1_CLICK_START_PROXMOX.sh       # Proxmox import script
│
├── balance-superdesk-backend/      # Backend services
│   ├── docker-compose.yml         # Docker Compose config
│   ├── superdesk_config.py        # Superdesk configuration
│   └── scripts/                   # Utility scripts
│       ├── seed_admin.py          # Create admin user
│       ├── import_articles.py     # Import articles to MongoDB
│       └── import_prices.py       # Import stock prices
│
├── balance-frontend/               # Next.js 14 frontend
│   ├── app/                       # App Router pages
│   │   ├── page.tsx               # Homepage (Bloomberg-style)
│   │   ├── layout.tsx             # Root layout
│   │   ├── api/                   # API routes
│   │   │   ├── articles/          # Articles API
│   │   │   ├── markets/           # Market data API
│   │   │   └── auto-login/        # Auto-login endpoint
│   │   └── manifest.ts            # PWA manifest
│   ├── lib/                       # Utilities
│   │   ├── mongo.ts               # MongoDB client
│   │   ├── elasticsearch.ts       # Elasticsearch client
│   │   └── markets.ts             # Market data helpers
│   ├── public/                    # Static assets
│   │   ├── balance-icon.svg       # App icon
│   │   └── sw.js                  # Service Worker
│   └── Dockerfile                 # Frontend container
│
├── tools/                         # Data acquisition tools
│   ├── scrapers/                  # Web scrapers
│   │   ├── cafef_scraper/         # CafeF scraper
│   │   └── vietstock_scraper/     # Vietstock scraper
│   ├── ingestors/                 # Data ingesters
│   │   └── prices_fetcher/        # Stock prices fetcher
│   ├── run_first_time_import.sh   # First-time import script (Unix)
│   └── run_first_time_import.ps1  # First-time import script (Windows)
│
├── data-initial/                  # Initial data storage
│   ├── articles/                  # Scraped articles (JSONL)
│   └── prices/                    # Stock prices (CSV/Parquet)
│
├── proxmox-ova/                   # Proxmox OVA build
│   ├── build/                     # Build automation
│   │   ├── packer.pkr.hcl         # Packer template
│   │   ├── ansible/               # Ansible playbooks
│   │   └── scripts/               # Build scripts
│   └── README.md                  # OVA build instructions
│
├── docs/                          # Documentation
│   └── QA_CHECKLIST.md            # Testing checklist
│
└── README_VIETNAM.pdf             # Quickstart guide (Vietnamese)
```

## 🏗️ System Architecture

### Backend Stack

1. **Superdesk 2.6.2** - Professional CMS
   - Server: Python/Flask
   - Client: AngularJS
   - Port: 5000 (server), 8080 (client)

2. **MongoDB 6.0** - Main database
   - Port: 27017
   - Storage: articles, users, prices, metadata

3. **Redis 7.2** - Cache & session store
   - Port: 6379

4. **Elasticsearch 7.17.23** - Full-text search
   - Port: 9200
   - Index: articles, prices

### Frontend Stack

- **Next.js 14** (App Router)
- **React 18.3.1**
- **TypeScript**
- **Tailwind CSS** (Bloomberg-style dark theme)
- **SWR** - Data fetching
- **PWA** - Progressive Web App support

### Data Sources

1. **CafeF** (cafef.vn)
   - Financial news
   - Categorized by categories
   - Crawled from 2023-11 to present

2. **Vietstock** (vietstock.vn)
   - Market news
   - Company data
   - Categorized by categories

3. **HOSE Stock Prices**
   - 200 stock tickers
   - 35 days of history
   - VN-Index realtime (updates every 3 seconds)

## ✨ Key Features

### Frontend (Bloomberg-style UI)

- ✅ **Bloomberg Asia Interface**
  - Dark theme (black background)
  - Modern grid layout
  - Sidebar navigation
  - "In Focus" section
  - Video section

- ✅ **Realtime Market Data**
  - VN-Index realtime
  - 200 stock tickers
  - Updates every 3 seconds via SSE

- ✅ **Search & Filter**
  - Full-text search (Elasticsearch)
  - Infinite scroll
  - Filter by category, date, source

- ✅ **Auto-login**
  - Automatic login on first visit
  - Session management

- ✅ **PWA Support**
  - Installable as mobile app
  - Offline support
  - Service Worker

### Backend (Superdesk)

- ✅ **Content Management**
  - Rich text editor
  - Media library
  - Workflow management
  - User roles & permissions

- ✅ **Data Import**
  - Import articles from scrapers
  - Import stock prices
  - Bulk operations

- ✅ **API**
  - RESTful API
  - CORS enabled
  - Elasticsearch integration

## 🔧 Installation & Configuration

### System Requirements

- **Docker** & **Docker Compose** (for ZIP version)
- **Node.js 18+** (only needed for development)
- **8GB RAM** minimum (16GB recommended)
- **20GB** disk space

### First Run

1. **Extract ZIP file**
   ```bash
   unzip Balance-Full-2025-Nov11.zip
   cd Balance-Full-2025-Nov11
   ```

2. **Run 1-click script**
   - Windows: Double click `1_CLICK_START.bat`
   - macOS/Linux: `./1_CLICK_START.sh`

3. **Script will automatically:**
   - Check Docker
   - Pull Docker images (first time)
   - Start containers
   - Seed admin user
   - Run scrapers (if DB is empty)
   - Import data to MongoDB
   - Index to Elasticsearch
   - Open browser

### Environment Configuration

#### Backend (docker-compose.yml)

Important environment variables:

```yaml
CORS_ORIGINS: http://localhost:3000,http://localhost:8080,https://balance.vn
ADMIN_EMAIL: admin@balance.vn
ADMIN_PASSWORD: Balance2025!
```

#### Frontend (.env.local)

Create `balance-frontend/.env.local`:

```env
MONGO_URI=mongodb://localhost:27017/superdesk
MONGO_DB=superdesk
ELASTICSEARCH_URL=http://localhost:9200
SUPERDESK_BASE_URL=http://localhost:5000
BALANCE_ADMIN_EMAIL=admin@balance.vn
BALANCE_ADMIN_PASSWORD=Balance2025!
```

## 📊 Data

### Articles Database

- **12,000+ articles** from CafeF & Vietstock
- **Fields:**
  - `title`, `body_html`, `summary`
  - `published_at`, `source`, `url`
  - `tickers[]`, `categories[]`, `authors[]`
  - `images[]`

### Stock Prices Database

- **1.5M+ records** (200 tickers × 35 days)
- **VN-Index** realtime data
- **Fields:**
  - `ticker`, `date`, `open`, `high`, `low`, `close`
  - `volume`, `market_cap`

### Categories Mapping

Categories are normalized:

- **Markets** - Market news
- **Companies** - Company news
- **Policy** - Policy news
- **Commodities** - Commodities
- **Banking** - Banking
- **Real Estate** - Real estate
- **Technology** - Technology

## 🛠️ Development

### Run Frontend Development Mode

```bash
cd balance-frontend
npm install
npm run dev
```

### Run Backend Services

```bash
cd balance-superdesk-backend
docker-compose up -d
```

### Run Scrapers Manually

```bash
# CafeF scraper
cd tools/scrapers/cafef_scraper
python main.py

# Vietstock scraper
cd tools/scrapers/vietstock_scraper
python main.py

# Prices fetcher
cd tools/ingestors/prices_fetcher
python fetch_prices.py
```

### Import Data Manually

```bash
# Import articles
cd balance-superdesk-backend
docker-compose exec superdesk-server python /opt/balance/scripts/import_articles.py

# Import prices
docker-compose exec superdesk-server python /opt/balance/scripts/import_prices.py
```

## 🐳 Docker Services

### Services Overview

| Service | Image | Port | Description |
|---------|-------|------|-------------|
| `mongo` | mongo:6.0 | 27017 | MongoDB database |
| `redis` | redis:7.2 | 6379 | Redis cache |
| `elasticsearch` | elasticsearch:7.17.23 | 9200 | Elasticsearch |
| `superdesk-server` | superdesk/server:2.6.2 | 5000 | Superdesk API |
| `superdesk-client` | superdesk/client:2.6.2 | 8080 | Superdesk UI |
| `balance-frontend` | build from Dockerfile | 3000 | Next.js frontend |

### Docker Commands

```bash
# Start all services
docker-compose up -d

# Stop all services
docker-compose down

# View logs
docker-compose logs -f

# Restart a service
docker-compose restart superdesk-server

# Execute command in container
docker-compose exec superdesk-server bash
```

## 🔒 Security

### Production Checklist

- [ ] Change default admin password
- [ ] Configure HTTPS
- [ ] Limit CORS origins
- [ ] Enable Elasticsearch security
- [ ] Setup MongoDB authentication
- [ ] Configure firewall rules
- [ ] Setup backup strategy

### Credentials Management

**⚠️ IMPORTANT:** Change default credentials before production deployment:

1. **Superdesk Admin:**
   - Email: `admin@balance.vn` → Change email
   - Password: `Balance2025!` → Change to strong password

2. **MongoDB:**
   - Add authentication
   - Create dedicated user for app

3. **Elasticsearch:**
   - Enable X-Pack security
   - Setup API keys

## 📦 Build OVA Image

To build OVA image for Proxmox:

```bash
cd proxmox-ova/build

# Install dependencies
# - Packer
# - Ansible

# Build OVA
packer build packer.pkr.hcl

# Export OVA
./scripts/export_ova.sh
```

See details in `proxmox-ova/build/README.md`

## 🧪 Testing

See testing checklist in `docs/QA_CHECKLIST.md`

### Quick Test

1. **Frontend:**
   - [ ] Homepage loads
   - [ ] Auto-login works
   - [ ] Articles display
   - [ ] Search works
   - [ ] Market data updates

2. **Backend:**
   - [ ] Superdesk accessible
   - [ ] Login works
   - [ ] Articles import
   - [ ] Prices import

3. **Data:**
   - [ ] Articles count > 0
   - [ ] Prices count > 0
   - [ ] Elasticsearch indexed

## 🐛 Troubleshooting

### Port Already in Use

```bash
# Windows
netstat -ano | findstr :3000
taskkill /PID <PID> /F

# macOS/Linux
lsof -ti:3000 | xargs kill -9
```

### Docker Issues

```bash
# Reset Docker
docker-compose down -v
docker system prune -a

# Rebuild
docker-compose build --no-cache
docker-compose up -d
```

### MongoDB Connection Error

```bash
# Check MongoDB status
docker-compose ps mongo
docker-compose logs mongo

# Restart MongoDB
docker-compose restart mongo
```

### Elasticsearch Not Starting

```bash
# Check memory
docker stats

# Increase memory limit in docker-compose.yml
ES_JAVA_OPTS=-Xms1g -Xmx1g
```

### Scrapers Not Working

- Check internet connection
- Check websites' robots.txt
- Increase delay between requests
- Check logs: `tools/scrapers/*/logs/`

## 📚 References

- [Superdesk Documentation](https://github.com/superdesk/superdesk)
- [Next.js Documentation](https://nextjs.org/docs)
- [Docker Compose](https://docs.docker.com/compose/)
- [Elasticsearch Guide](https://www.elastic.co/guide/)

## 📄 License

Proprietary - Bloomberg Asia Vietnam 2025

## 👥 Support

- **Email:** support@balance.vn
- **Documentation:** See `README_VIETNAM.pdf` or `README.md` (Vietnamese)
- **Issues:** Check `docs/QA_CHECKLIST.md`

## 🎯 Roadmap

### Version 1.0 (Current)
- ✅ Basic Bloomberg-style UI
- ✅ Superdesk integration
- ✅ Article scraping (CafeF, Vietstock)
- ✅ Stock prices data
- ✅ Realtime market updates
- ✅ Search & filter

### Version 1.1 (Planned)
- [ ] Advanced charts
- [ ] User authentication
- [ ] Comments system
- [ ] Newsletter
- [ ] Mobile app

### Version 2.0 (Future)
- [ ] AI-powered recommendations
- [ ] Sentiment analysis
- [ ] Trading signals
- [ ] Portfolio tracking

---

**Balance - Bloomberg Asia Vietnam 2025**  
*Professional Financial News Platform*

